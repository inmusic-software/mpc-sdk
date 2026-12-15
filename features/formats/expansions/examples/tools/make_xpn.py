#!/usr/bin/env python3
"""Validate an MPC expansion folder and package it as a .xpn file.

Usage:
    python3 make_xpn.py <expansion-folder> [output.xpn]
    python3 make_xpn.py --check <expansion-folder>
    python3 make_xpn.py --strict ...          (warnings count as errors)

A .xpn is a plain zip archive whose root contains Expansion.xml (not a
wrapping folder). The folder is always checked first; the .xpn is not written
if there is any error (or, with --strict, any warning).

Errors are problems that stop the pack installing or showing correctly, or
that would ship junk: an invalid manifest, artwork whose real format does not
match its extension, OS metadata (.DS_Store, Thumbs.db, desktop.ini,
__MACOSX, ._* files), other dot-files such as MPC's own cache files, and
editor backups. Remove those files rather than relying on the packager to
skip them; the folder itself is what standalone users copy.

Warnings are legal but risky or untidy: placeholder files, non-square
artwork, upper-case or unrecognised content extensions, programs with a
default name, and so on.

Notes are advice that never fails, even with --strict: a folder name that
differs from <identifier>, a <priority> below 50, and an .xpm program without
a demo sequence. Packs that follow MPC's own conventions often do these on
purpose.

Exit status: 0 on success, 1 if any error (or, with --strict, any warning)
was found, 2 for bad usage. Standard library only. The checks follow
../../docs/.
"""

import argparse
import os
import re
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile

XML_NAME = "Expansion.xml"
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg")
FAT_ILLEGAL = set('\\/:*?"<>|')
IDENTIFIER_CHARS = re.compile(r"^[A-Za-z0-9._-]+$")

# docs/content-types.md: extensions MPC desktop sorts into categories.
CONTENT_EXTENSIONS = {
    ".xtd": "Programs", ".xty": "Programs", ".xpm": "Programs", ".pgm": "Programs",
    ".wav": "Samples", ".flac": "Samples", ".aiff": "Samples", ".aif": "Samples",
    ".snd": "Samples", ".s1s": "Samples", ".mp3": "Samples", ".s3s": "Samples",
    ".mpcpattern": "Patterns",
    ".xpl": "Presets", ".fxp": "Presets", ".xfx": "Presets",
    ".sxq": "Sequences", ".mid": "Sequences", ".midi": "Sequences",
    ".xpj": "Projects",
    ".progression": "(indexed, not shown)",
}
# docs/content-types.md#previews: tried in lower case, then upper case.
PREVIEW_AUDIO = ("wav", "snd", "aifc", "aiff", "aif", "cda", "mp3", "s1s", "s3s", "flac", "ogg")
PREVIEWS_FOLDER = "[Previews]"
PROJECT_DATA = "_[projectdata]"
DEFAULT_PROGRAM_NAME = re.compile(r"^(Program|Plugin|Midi) \d{3}$")
MAX_FILES_PER_FOLDER = 300  # MPC's packaging tool warns above this

# Junk that must not ship. Matched case-insensitively.
OS_JUNK_FILES = {"thumbs.db", "ehthumbs.db", "desktop.ini", ".ds_store"}
OS_JUNK_DIRS = {"__macosx", ".spotlight-v100", ".trashes", ".fseventsd", "$recycle.bin"}
MPC_CACHE_FILES = {".cache-mpc3.json", ".tagscache-mpc3.json", ".index-mpc3.json", ".tags-mpc3.json"}
BACKUP_PATTERN = re.compile(r"(~$|^#.*#$|\.(bak|swp|swo|tmp|orig|old)$)", re.IGNORECASE)
PLACEHOLDER_NAME = "placeholder.txt"


def text_of(root, tag):
    element = root.find(tag)
    return None if element is None else "".join(element.itertext())


def is_valid_identifier(identifier):
    return (
        identifier.count(".") > 1
        and not identifier.startswith(".")
        and not identifier.endswith(".")
        and ".." not in identifier
    )


def fat_problem(name):
    """Return why a single path component is not legal on FAT/exFAT, or None."""
    bad = sorted(c for c in set(name) if c in FAT_ILLEGAL or ord(c) < 32)
    if bad:
        return "contains " + " ".join(repr(c) for c in bad)
    if name != name.rstrip(". "):
        return "ends with a dot or space"
    return None


# ---------------------------------------------------------------------------
# Artwork

def image_info(path):
    """Return (format, width, height) from the file's own bytes. format is
    'png', 'jpeg', another short name, or None if unrecognised; width/height
    are None when they cannot be read."""
    with open(path, "rb") as f:
        head = f.read(32)
        if head.startswith(b"\x89PNG\r\n\x1a\n"):
            if len(head) >= 24 and head[12:16] == b"IHDR":
                width, height = struct.unpack(">II", head[16:24])
                return "png", width, height
            return "png", None, None
        if head.startswith(b"\xff\xd8\xff"):
            f.seek(2)
            return ("jpeg",) + jpeg_size(f)
    for magic, name in ((b"GIF8", "gif"), (b"BM", "bmp"), (b"II*\x00", "tiff"), (b"MM\x00*", "tiff")):
        if head.startswith(magic):
            return name, None, None
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "webp", None, None
    if head[4:12] in (b"ftypheic", b"ftypheix", b"ftypmif1", b"ftypavif"):
        return "heic/avif", None, None
    return None, None, None


def jpeg_size(f):
    """Walk JPEG markers (file positioned after SOI) to the first SOFn segment."""
    while True:
        byte = f.read(1)
        while byte and byte != b"\xff":
            byte = f.read(1)
        while byte == b"\xff":
            byte = f.read(1)
        if not byte:
            return None, None
        marker = byte[0]
        if marker in (0x01, *range(0xD0, 0xD8)):
            continue  # standalone markers, no length
        if marker in (0xD9, 0xDA):
            return None, None  # end of image / start of scan before any SOF
        raw = f.read(2)
        if len(raw) < 2:
            return None, None
        length = struct.unpack(">H", raw)[0]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            data = f.read(5)
            if len(data) < 5:
                return None, None
            height, width = struct.unpack(">HH", data[1:5])
            return width, height
        f.seek(length - 2, os.SEEK_CUR)


def exact_case_exists(folder, relative):
    """True if every component of relative exists with exactly that case."""
    current = folder
    for part in relative.replace("\\", "/").split("/"):
        if part in ("", "."):
            continue
        try:
            entries = os.listdir(current)
        except OSError:
            return False
        if part not in entries:
            return False
        current = os.path.join(current, part)
    return True


def check_artwork(folder, image, errors, warnings):
    if image != image.strip():
        errors.append("<img> has leading or trailing whitespace (values are not trimmed)")
        return
    extension = os.path.splitext(image)[1].lower()
    if extension not in IMAGE_EXTENSIONS:
        errors.append("<img> must name a .png, .jpg or .jpeg file")
    path = os.path.join(folder, image)
    if not os.path.isfile(path):
        errors.append(f"<img> file '{image}' does not exist in the folder")
        return
    if not exact_case_exists(folder, image):
        errors.append(f"<img> '{image}' differs in upper/lower case from the file on disk; "
                      "it must match exactly (case-sensitive inside a .xpn)")
    if "/" in image or "\\" in image:
        warnings.append(f"<img> '{image}' is in a sub-folder; keep the image at the top level")
    if extension not in IMAGE_EXTENSIONS:
        return

    kind, width, height = image_info(path)
    expected = "png" if extension == ".png" else "jpeg"
    if kind is None:
        errors.append(f"artwork '{image}' is neither PNG nor JPEG data; it will not load")
        return
    if kind != expected:
        errors.append(f"artwork '{image}' contains {kind.upper()} data but has a '{extension}' "
                      f"extension; MPC chooses the decoder by extension only, so it will not load. "
                      f"Convert it or rename it to {'.png' if kind == 'png' else '.jpg'}"
                      f"{' (and update <img>)' if kind in ('png', 'jpeg') else ''}")
        return
    if width is None or height is None:
        warnings.append(f"could not read the dimensions of '{image}'; check it opens in an image viewer")
        return
    if width != height:
        warnings.append(f"artwork is {width} x {height}, not square; standalone resamples it to "
                        "200 x 200, so it will be distorted")
    print(f"artwork: {image}, {kind.upper()} {width} x {height}")


# ---------------------------------------------------------------------------
# Manifest

def check_manifest(folder, errors, warnings, notes):
    """Returns (root, image) or (None, None) when the manifest is unusable."""
    xml_path = os.path.join(folder, XML_NAME)
    if not os.path.isfile(xml_path) or not exact_case_exists(folder, XML_NAME):
        errors.append(f"{XML_NAME} not found at the top level of {folder} (the name is case-sensitive)")
        return None, None
    try:
        root = ET.parse(xml_path).getroot()
    except ET.ParseError as error:
        errors.append(f"{XML_NAME} is not well-formed XML: {error}")
        return None, None
    if root.tag != "expansion":
        errors.append(f"root element must be <expansion>, found <{root.tag}>")
        return None, None

    identifier = text_of(root, "identifier") or ""
    if not is_valid_identifier(identifier):
        errors.append(
            f"<identifier> '{identifier}' is invalid: needs at least two dots, "
            "no leading/trailing dot, no '..'"
        )
    if identifier != identifier.strip():
        errors.append("<identifier> has leading or trailing whitespace (values are not trimmed)")
    if any(c in identifier for c in '/\\:*?"<>|'):
        errors.append("<identifier> is used as a folder name; remove / \\ : * ? \" < > |")
    elif identifier.strip() and not IDENTIFIER_CHARS.match(identifier.strip()):
        warnings.append("<identifier> should only use A-Z a-z 0-9 . - _ (it becomes a folder name)")
    if text_of(root, "directory"):
        errors.append("<directory> must not be present in a packaged expansion")
    if root.find("id") is not None:
        warnings.append("<id> is reserved for plugin-type entries; remove it")

    for tag in ("title", "manufacturer", "version", "type", "priority", "img", "separator",
                "showTypes"):
        value = text_of(root, tag)
        if value and value != value.strip():
            warnings.append(f"<{tag}> has leading or trailing whitespace; values are used exactly "
                            "as written")

    title = text_of(root, "title") or ""
    if not title.strip():
        warnings.append("<title> is empty")
    else:
        problem = fat_problem(title)
        if problem:
            warnings.append(f"<title> {problem}; it becomes the folder name when the expansion "
                            "is exported to a drive, so keep it legal on FAT/exFAT")
    manufacturer = text_of(root, "manufacturer") or ""
    if not manufacturer.strip():
        warnings.append("<manufacturer> is empty")
    elif manufacturer == "Akai Professional":
        warnings.append("<manufacturer> must not be 'Akai Professional' (it changes the default "
                        "priority and sorts the pack among Akai's own)")

    version = (text_of(root, "version") or "").strip()
    parts = version.split(".")
    if not version or not all(p.isdigit() for p in parts) or len(parts) > 4:
        warnings.append("<version> should be up to four dot-separated integers, e.g. 1.0.0.0")
    elif all(int(p) == 0 for p in parts):
        warnings.append("<version> is 0.0.0.0; upgrades can never be detected")

    kind = (text_of(root, "type") or "").strip().lower()
    if kind in ("vst", "internal"):
        errors.append(f"<type> '{kind}' is reserved; use 'drum'")
    elif kind not in ("", "drum"):
        warnings.append(f"<type> '{kind}' is not recognised (treated as 'drum'); write 'drum'")

    priority = text_of(root, "priority")
    if priority is not None:
        if not re.fullmatch(r"-?\d+", priority.strip()):
            warnings.append(f"<priority> '{priority}' is not an integer; it reads as 0 and sorts "
                            "above the factory content. Omit it or use 50")
        elif int(priority) < 50:
            notes.append(f"<priority> {priority.strip()} sorts this pack above other third-party "
                         "packs (factory content uses 2); omit it or use 50 unless you mean to")

    separator = text_of(root, "separator") or ""
    if len(separator) > 1:
        warnings.append("<separator> should be a single character")

    image = text_of(root, "img") or ""
    if not image:
        warnings.append("<img> is empty; the expansion will have no artwork")
        image = None
    else:
        check_artwork(folder, image, errors, warnings)

    folder_name = os.path.basename(os.path.normpath(folder))
    if identifier and folder_name != identifier:
        notes.append(f"folder name '{folder_name}' differs from <identifier> '{identifier}'; "
                     "naming the folder after the identifier avoids duplicate installs")
    return root, image


# ---------------------------------------------------------------------------
# Folder contents

def junk_reason(name, is_dir):
    lower = name.lower()
    if is_dir and lower in OS_JUNK_DIRS:
        return "operating-system metadata folder"
    if lower in OS_JUNK_FILES:
        return "operating-system metadata file"
    if name.startswith("._"):
        return "macOS AppleDouble file (left by copying to a FAT drive or zipping on macOS)"
    if lower in MPC_CACHE_FILES:
        return "MPC cache/index file; MPC regenerates it and a stale copy hides new content"
    if name.startswith("."):
        return "hidden dot-" + ("folder" if is_dir else "file")
    if not is_dir and BACKUP_PATTERN.search(name):
        return "editor or backup file"
    return None


def walk(folder):
    """Yield (relative_dir_parts, dirnames, filenames) for every directory,
    including hidden ones, without following symlinks."""
    for current, directories, files in os.walk(folder):
        directories.sort()
        relative = os.path.relpath(current, folder)
        parts = [] if relative == "." else relative.split(os.sep)
        yield parts, directories, sorted(files)


def check_contents(folder, image, separator, errors, warnings, notes):
    image_rel = image.replace("\\", "/").lower() if image else None
    programs = {"new": [], "legacy": []}
    total_bytes = 0
    file_count = 0
    for parts, directories, files in walk(folder):
        here = "/".join(parts)
        in_project_data = any(PROJECT_DATA in p.lower() for p in parts)
        in_previews = bool(parts) and parts[-1] == PREVIEWS_FOLDER

        for d in list(directories):
            reason = junk_reason(d, True)
            if reason:
                errors.append(f"remove '{os.path.join(here, d) if here else d}/': {reason}")
                directories.remove(d)  # do not descend into junk
            elif d.lower() == PREVIEWS_FOLDER.lower() and d != PREVIEWS_FOLDER:
                warnings.append(f"'{os.path.join(here, d)}' must be named exactly '{PREVIEWS_FOLDER}'")
            else:
                problem = fat_problem(d)
                if problem:
                    warnings.append(f"folder name '{os.path.join(here, d)}' {problem} "
                                    "(not legal on FAT/exFAT drives)")

        if len(files) > MAX_FILES_PER_FOLDER:
            warnings.append(f"'{here or '.'}' holds {len(files)} files; MPC's packaging tool "
                            f"warns above {MAX_FILES_PER_FOLDER} per folder")

        siblings = set(files)
        for name in files:
            relative = f"{here}/{name}" if here else name
            path = os.path.join(folder, *parts, name)
            reason = junk_reason(name, False)
            if reason:
                errors.append(f"remove '{relative}': {reason}")
                continue
            if os.path.islink(path):
                warnings.append(f"'{relative}' is a symbolic link; the packaged copy will be the "
                                "target's contents")
            file_count += 1
            try:
                total_bytes += os.path.getsize(path)
            except OSError:
                pass
            if relative == XML_NAME or relative.lower() == image_rel:
                continue
            if name.lower() == PLACEHOLDER_NAME:
                warnings.append(f"'{relative}' is a placeholder from the SDK skeleton; delete it "
                                "before shipping")
                continue
            problem = fat_problem(name)
            if problem:
                warnings.append(f"file name '{relative}' {problem} (not legal on FAT/exFAT drives)")
            if in_project_data:
                continue  # a project's private files: any type, not indexed

            stem, extension = os.path.splitext(name)
            if in_previews:
                base, audio = os.path.splitext(name)
                audio = audio[1:]
                if audio.lower() not in PREVIEW_AUDIO or audio not in (audio.lower(), audio.upper()):
                    warnings.append(f"'{relative}' does not end in a preview audio extension "
                                    f"({', '.join(PREVIEW_AUDIO)})")
                elif not os.path.isfile(os.path.join(folder, *parts[:-1], base)):
                    warnings.append(f"preview '{relative}' has no matching file "
                                    f"'{base}' in the folder above")
                continue

            if extension != extension.lower():
                warnings.append(f"'{relative}': use a lower-case extension "
                                f"('{extension}' -> '{extension.lower()}')")
            category = CONTENT_EXTENSIONS.get(extension.lower())
            if category is None:
                warnings.append(f"'{relative}': '{extension or '(no extension)'}' is not a "
                                "recognised content type; MPC desktop will not list it")
                continue
            if category == "Programs":
                programs["new" if extension.lower() in (".xtd", ".xty") else "legacy"].append(relative)
                if DEFAULT_PROGRAM_NAME.match(stem):
                    warnings.append(f"'{relative}' still has a default program name; rename or "
                                    "remove it")
                if extension.lower() == ".xpm" and not any(
                        s.lower() == (stem + ".sxq").lower() for s in siblings):
                    notes.append(f"'{relative}' has no demo sequence '{stem}.sxq' beside it "
                                 "(MPC's packaging tool warns about this)")
            if separator and len(separator) == 1 and (
                    f" {separator}" in stem or f"{separator} " in stem):
                warnings.append(f"'{relative}': spaces around the separator '{separator}' break "
                                "grouping and tags on desktop")

    if programs["new"] and programs["legacy"]:
        warnings.append(f"the pack has {len(programs['new'])} .xtd/.xty and "
                        f"{len(programs['legacy'])} .xpm/.pgm programs; MPC desktop then lists only "
                        ".xtd/.xty, so the .xpm/.pgm files are hidden there")
    if total_bytes >= 0xFFFFFFFF or file_count >= 0xFFFF:
        warnings.append("the package needs zip64 (over 4 GB or 65535 files); MPC's support for "
                        "zip64 is unconfirmed")


def check(folder):
    """Return (errors, warnings, notes) for an expansion folder."""
    errors, warnings, notes = [], [], []
    root, image = check_manifest(folder, errors, warnings, notes)
    if root is None:
        return errors, warnings, notes
    separator = text_of(root, "separator") or ""
    check_contents(folder, image, separator, errors, warnings, notes)
    return errors, warnings, notes


# ---------------------------------------------------------------------------
# Packaging

def files_to_pack(folder):
    """Every file to put in the archive. check() has already refused junk; the
    hidden-file filter is kept as a second line of defence."""
    for current, directories, files in os.walk(folder):
        directories[:] = sorted(d for d in directories if junk_reason(d, True) is None)
        for name in sorted(files):
            if junk_reason(name, False) is not None:
                continue
            path = os.path.join(current, name)
            yield path, os.path.relpath(path, folder).replace(os.sep, "/")


def build_parser():
    parser = argparse.ArgumentParser(
        prog="make_xpn.py",
        description=__doc__.split("\n\n", 1)[0],
        epilog=__doc__.split("\n\n", 2)[2],
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("folder", help="the expansion folder (contains Expansion.xml)")
    parser.add_argument("output", nargs="?",
                        help="the .xpn to write (default: <folder>.xpn beside the folder)")
    parser.add_argument("--check", action="store_true",
                        help="only check the folder; do not write a .xpn")
    parser.add_argument("--strict", action="store_true",
                        help="treat warnings as errors: exit 1 and refuse to package if there "
                             "are any (recommended before shipping)")
    return parser


def main(argv):
    args = build_parser().parse_args(argv)
    folder = os.path.abspath(args.folder)
    if not os.path.isdir(folder):
        print(f"error: {args.folder} is not a folder")
        return 2
    if args.check and args.output:
        print("error: --check takes only the folder")
        return 2

    errors, warnings, notes = check(folder)
    for note in notes:
        print(f"note: {note}")
    for warning in warnings:
        print(f"warning: {warning}")
    for error in errors:
        print(f"error: {error}")
    failed = bool(errors) or (args.strict and bool(warnings))
    if failed:
        reason = f"{len(errors)} error(s), {len(warnings)} warning(s)"
        if args.strict and warnings:
            reason += " (--strict: warnings count as errors)"
        print(f"FAILED: {reason}" + ("" if args.check else "; no .xpn written"))
        return 1
    if args.check:
        print(f"ok ({len(warnings)} warning(s))" if warnings else "ok")
        return 0

    output = os.path.abspath(args.output or folder.rstrip("/\\") + ".xpn")
    if not output.endswith(".xpn"):
        print("error: output name must end in lower-case .xpn")
        return 1
    if os.path.commonpath([folder, output]) == folder:
        print("error: write the .xpn outside the expansion folder")
        return 1

    count = 0
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path, name in files_to_pack(folder):
            archive.write(path, name)
            count += 1
    with zipfile.ZipFile(output) as archive:
        if XML_NAME not in archive.namelist():
            print(f"error: {XML_NAME} is not at the root of {output}")
            return 1
    print(f"wrote {output} ({count} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
