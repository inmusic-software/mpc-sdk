# Pattern file examples

All files pass the validator. Run from the repository root:

```sh
python3 features/formats/patterns/skills/create-mpc-pattern-file/validate_mpcpattern.py \
    --strict features/formats/patterns/examples/*.mpcpattern
```

| File | What it shows |
| --- | --- |
| [basic-beat.mpcpattern](basic-beat.mpcpattern) | One bar of 4/4 in the [compact form](../docs/file-format.md#compact-form): kick (note 36) on every beat, snare (38) on beats 2 and 4, closed hat (42) on eighth notes with alternating velocity. The note numbers follow General MIDI; load it onto a drum track whose pads use those notes. |
| [melody-expanded.mpcpattern](melody-expanded.mpcpattern) | Four notes in the [expanded form](../docs/file-format.md#expanded-form) that current MPC writes, including every per-note field. The third note has `probability` 50; the last note is held to the end of the bar. |

Both are hand-written for this SDK (not copied from MPC factory content).
