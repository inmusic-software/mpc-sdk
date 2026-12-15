# `Expansion.xml`

The manifest at the top level of an expansion folder (and at the root of a `.xpn` archive).

```xml
<?xml version="1.0" encoding="UTF-8"?>
<expansion version="2.0.0.0">
  <identifier>com.example.mypack</identifier>
  <title>My Pack</title>
  <manufacturer>Example Audio</manufacturer>
  <version>1.0.0.0</version>
  <type>drum</type>
  <priority>50</priority>
  <img>Expansion.png</img>
  <description>Forty kits and two hundred one-shots.</description>
  <separator>-</separator>
</expansion>
```

- File name: `Expansion.xml`, UTF-8.
- Root element: `<expansion>`. Any other root, or XML that is not well formed, makes the manifest invalid.
- Each field is a direct child element of the root, holding plain text. Order does not matter. Unknown
  elements and attributes are ignored. If an element appears more than once, the first is used.
- Element text is used **exactly as written, without trimming**. Keep each value on one line with no
  leading or trailing spaces; `<identifier> com.x.y </identifier>` is a different identifier from
  `com.x.y`.

## Root attributes

| Attribute | Type | Notes |
| --- | --- | --- |
| `version` | version string | Version of the manifest format. Files written by MPC's own tools use `2.0.0.0`. It is read but not checked; no behaviour depends on it. Write `2.0.0.0`. |
| `buildVersion` | string | Written by MPC's packaging tool (the MPC build that made the file). Ignored on read; omit it. |

## Fields

| Element | Type | Default if absent | Used for |
| --- | --- | --- | --- |
| `<identifier>` | reverse-DNS string | empty | Unique key of the expansion. Required for `.xpn`. Rules below. |
| `<title>` | string | empty | Display name; secondary sort key; folder name when exported to a drive. |
| `<manufacturer>` | string | empty | Shown next to the title. `Akai Professional` has a side effect, see `<priority>`. |
| `<version>` | `a.b.c.d` | `0.0.0.0` | Shown in the import dialog; decides whether a `.xpn` is an upgrade. |
| `<type>` | `drum` | `drum` | Always `drum` (or omit). See below. |
| `<priority>` | integer | `50` | Sort position in expansion lists; lower is earlier. |
| `<img>` | relative path | empty (no artwork) | Cover image file, relative to the expansion folder. See [artwork.md](artwork.md). |
| `<description>` | string | empty | Free text shown in the `.xpn` import dialog and the desktop expansion manager. |
| `<separator>` | string (one character) | empty | File-name separator for grouping and tags. See [file-naming-and-tags.md](file-naming-and-tags.md). |
| `<showTypes>` | string | empty (show everything) | Only the exact value `projects` has an effect: the expansion then shows only its project files. |
| `<directory>` | string | empty | Reserved for factory content. **Must be absent or empty**; a `.xpn` containing it is rejected. |
| `<id>` | 4 characters | none | Reserved for plugin-type entries. Omit. |
| `<local>` | empty element | - | Written by MPC's packaging tool; ignored on read. Optional. |

### `<identifier>`

A reverse-DNS style name that is unique to the expansion, for example `com.example.mypack` or
`personal.yourname.kitname`.

Validity rule, exactly:

- contains at least **two** `.` characters,
- does not start or end with `.`,
- does not contain `..`.

Nothing else is checked - not the character set, not the length. In practice:

- Because the identifier becomes a **folder name** when a `.xpn` is installed, restrict it to
  `A-Z a-z 0-9 . - _`.
- Comparison is exact and case-sensitive.
- If `<identifier>` is empty, MPC uses the string `<title> // <manufacturer>` as the expansion's key instead.

Where validity is enforced:

| Situation | Invalid or missing identifier |
| --- | --- |
| `.xpn` file | the file is rejected as "invalid" and cannot be installed |
| Expansion folder already in an expansions location | still loaded (the folder only has to exist) |

The identifier is what MPC stores when the user disables an expansion, what the tag index refers to, and
what decides whether a `.xpn` is "already installed". Never change it between
versions of the same pack, and never reuse it for a different pack. MPC does not reject two expansions with
the same identifier (for example, copies on two drives). Both are loaded, but a standalone MPC shows only
one, and which copy it opens is not defined. Disabling it disables both. If the drive holding the copy in
use is removed, the other copy takes its place.

### `<version>`

Up to four unsigned integers separated by dots: `major.minor.revision.build`. Missing trailing parts are `0`
(`1.2` is `1.2.0.0`). Text that does not start with a number parses as `0.0.0.0`.

Versions compare numerically part by part. `0.0.0.0` means "no version": it is not displayed, and a pack
with that version can never be offered as an upgrade.

### `<type>`

| Value (case-insensitive) | Meaning |
| --- | --- |
| `drum`, absent, or any unrecognised text | A content expansion: a folder of files. Use this, regardless of what the content is. |
| `vst`, `internal` | Reserved: an entry describing a built-in plugin's patches. Not shown in the content browsers and not usable by third parties. |

### `<priority>`

Expansion lists are sorted by ascending priority, then by title using natural ordering (so `Pack 2` sorts
before `Pack 10`).

| Value | Who uses it |
| --- | --- |
| `2` | MPC factory libraries |
| `10` | Akai Professional expansions with no explicit priority |
| `50` | everything else with no explicit priority - the default for third-party packs |

- If `<priority>` is absent and `<manufacturer>` is exactly `Akai Professional`, the default is `10`.
  Do not use that manufacturer string.
- The text is read as an integer; non-numeric text reads as `0`, which sorts above the factory content.
- Recommended: omit the element or write `50`, so user packs sort alphabetically together.

## Error handling summary

| Problem | Result |
| --- | --- |
| File missing | Folder is listed with invented metadata (see [folder-layout.md](folder-layout.md#folders-without-expansionxml)) |
| Not well-formed XML, or root is not `<expansion>` | Expansion is skipped; no message |
| `<img>` missing, wrong, or undecodable | Expansion is listed without artwork |
| Invalid `<identifier>` in an installed folder | Loaded anyway |
| Invalid `<identifier>`, or non-empty `<directory>`, in a `.xpn` | "This expansion pack file is invalid." |
| Unknown elements | Ignored |
