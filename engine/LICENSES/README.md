# Licences in this package

| File | Covers | Licence |
|---|---|---|
| `BASALT-MIT.txt` | the engine binary (`bin\basalt.exe`), the Python server (`serve\`), `tools\`, documented in `ATTRIBUTION.md` | MIT, (c) 2026 Jesus Gulfo |
| `BASALT-THIRD-PARTY.txt` | the engine's third-party notices (upstream text, unchanged) | various permissive; FFmpeg is loaded at run time and not shipped |
| `APACHE-2.0.txt` | the model weights inside the pack, its quantisation (Unsloth) and Qwen4's MTP head and vision tower | Apache License 2.0 |
| `THIS-PACKAGE-MIT.txt` | the launcher, guard, router configuration, expert placement profiles, OpenCode config and documentation written for this package | MIT, (c) 2026 the package authors |

Different files, different holders: nothing here relicenses someone else's work. The licence of a file is the one
listed above; when in doubt, the file's own header wins.

The pack (`*.basalt`) contains Apache-2.0 weights converted into the Basalt pack format, plus sections generated from
those same weights. Converting a work does not change its licence: the pack is distributed under Apache-2.0, with the
notices in `ATTRIBUTION.md`.

## Redistribution notes

* The engine binary is redistributed unmodified except for the two grammar patches named in `ATTRIBUTION.md`, both
  under the same MIT licence with the original notice kept.
* The Python server tree is redistributed with our configuration; the original MIT notice is kept.
* No NVIDIA, Microsoft, Python or driver binary is redistributed. `DEPENDENCIES.md` names the official installers.
* No model weights are in this archive: they are a separate download under Apache-2.0.
