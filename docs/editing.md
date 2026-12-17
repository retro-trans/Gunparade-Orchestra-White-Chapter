# Editing White Chapter

Use PowerShell from the repository root. Put exactly one clean Japanese ISO there. Check its size and SHA-256 against the [supported disc](../README.md#apply).

## Extract once

```powershell
Get-FileHash *.iso -Algorithm SHA256
py -3.11 -m pip install -r requirements.txt
New-Item -ItemType Directory -Force work/output | Out-Null
py -3.11 tools/gpo.py --write
py -3.11 tools/strings.py --write
```

The extractor writes the executable, overlays and archive members to local storage under `work/source/`. The string index is `work/source/rows.json`. Search by ID to see the source and context.

## Edit and review

For example, find `11022:002c41` in [bios.en.json](../work/translation/en/bios.en.json). Compare it with the matching local row. Edit only the English value, retaining control codes and IDs. Check the [glossary](../work/glossary/) for names and terms. Review accuracy, read the dialogue aloud for voice and clarity, then proofread spelling, punctuation and line breaks.

For a local working file, use an array of objects with `id`, `jp`, `en` and `status`. Set `status` to `proofread` after all three passes. Preview the export with `py -3.11 tools/strip_jp.py work/translation/en/bios.json` before adding `--write`. Only the English export belongs in Git. The 0.8.0 build reads both top-level English files and the scripts subdirectory. Duplicate IDs stop the build.

## Build and check

```powershell
py -3.11 tools/strip_jp.py
py -3.11 tools/build.py
py -3.11 tools/build.py --write
py -3.11 tools/build.py --verify
py -3.11 tools/check_biographies.py
py -3.11 tools/check_kerning.py
```

Review the dry run before writing. The builder makes a copy in local staging and verifies patched members before replacing the versioned test image in `work/output/`. Verification recomputes expected changes from the project files. The spacing check includes the approved biography wording and line lengths. Recheck the screen before changing these expectations.

The release commands omit controller instrumentation. Add `--debug` to each build command only for local emulator work. Version 0.8.0 also stores kerning data and code after the terminators of fixed-size texture name fields. PCSX2 preserved these bytes during the tested scenes. A loader that reuses the padding could affect rendering or texture lookup. Physical hardware remains untested.

