# Gunparade Orchestra White Chapter — translation project

An English fan translation of *Gunparade Orchestra: Shiro no Shou – Aomori Penguin Densetsu* for PlayStation 2. The project targets the original Japanese disc **SCPS-15104**. Other editions have not been verified.

## Contribute

Join the [Retro Trans Discord](https://discord.gg/nZBZfTDfCP) for proofreading and playtesting. You can also [report an issue](https://github.com/retro-trans/Gunparade-Orchestra-White-Chapter/issues). Include the build number, character, in-game date, and steps to reach the scene. A screenshot helps with clipped text and spacing problems.

## Play it

**No patch has been published yet.** Version 0.1.85 is a local test build. Its English text covers story scenes, character biographies, menus and battle interfaces. Some text and graphics still need review.

### Apply

There is no downloadable patch to apply yet. Contributors can [build a test image](docs/editing.md) from their own unmodified Japanese ISO. Start each build from the clean disc image. Save compatibility has not been established.

| Source | Size in bytes | SHA-256 |
| --- | ---: | --- |
| Japanese PS2 SCPS-15104 | 2,468,544,512 | `20799c6442b488670798abe882c4250a17dcd51f8cfb94c98848ecfa74a6a096` |

## Check the translation

After extraction, run `py -3.11 tools/strip_jp.py` to check exported entries against the source IDs and formatting rules. After building, run `py -3.11 tools/check_biographies.py` to check the installed biography text and scene commands. For visual review, compare line breaks, names and dialogue with the same scene on your original disc.

## Translate it

Follow the [editing guide](docs/editing.md) to extract local text, edit English entries, rebuild and verify the ISO. Check accuracy first, then character voice and clarity, then proofread the final wording. Keep Japanese dialogue and extracted data local.

## What is here

| Path | Purpose |
| --- | --- |
| [English exports](work/translation/en/) | Translated strings keyed by source ID |
| [Graphics labels](work/translation/en/graphics/) | English text for graphical interfaces |
| [Glossary](work/glossary/) | Character names, items and terminology |
| [UI notes](work/ui/) | Label mappings, layout coordinates and timing data |
| [Tools](tools/) | Extraction, variable-width font, build and validation utilities |
| [Changelog](CHANGELOG.md) | Local build history |

## Using these tools

Use 64-bit Python 3.11 on Windows with assertions enabled. Install the [Python dependencies](requirements.txt) with `py -3.11 -m pip install -r requirements.txt`. The [editing guide](docs/editing.md) covers the build commands. Emulator automation and historical comparison checks may require local captures, tools or build reports that are excluded from Git.

## Do not sell this

Please keep this fan project free. Players must supply their own copy of the game. Do not redistribute the game or a patched ISO.

## Credits

- **pow** — project lead
- **OpenAI Codex** assisted with translation, editing, font spacing, tooling and test automation.
- The variable-width renderer uses the original game's bitmap glyphs. PCSX2 was used for emulator testing and xdelta3 for local rollback patches.

## Status

The [0.1.85 build](CHANGELOG.md) applied 152,712 translation entries. Another 136 entries use display aliases so the game retains its original lookup keys. Entry counts include UI labels and repeated lines. They are not a measure of story completion.

The biography checks cover 644 English lines. Selected screens have been tested in PCSX2, including the revised letter spacing in the Initial Cast panel. Full playthrough testing and original PS2 hardware testing remain outstanding. A separate human proofreading total is unavailable.
