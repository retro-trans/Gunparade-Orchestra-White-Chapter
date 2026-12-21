# White Chapter changelog

## 0.8.6 - Group activity freeze fix

Restored the internal end marker used when group activities check for more participants. The English replacement caused an endless loop during R1 group commands. Added a build check for the marker and all five references.

## 0.8.5 - Supporting cast and promotion announcements

Translated the 43 supporting actor labels, including Turner. Promotion and four award announcements now resolve the full English name before the dialogue starts drawing.

## 0.8.4 (local test ISO)

Translated the five War Update color bands, enemy names on battle and record screens, and terrain labels on the tactical map. Added checks for both squad rosters and the three Type 95 AA Custom variants in restock notices.

## 0.8.3 (local test ISO)

Fixed padded skill results, character names in English lines and pay ranks before arrows. Unit Setup can now use the 126 requisition aliases, including Type 97 Assault Rifle. Shortened six shared ammunition names to keep all eight within eight characters and shortened Impact to Imp. to leave room for its value.

## 0.8.2 - Relationship scores, activity totals and menu fixes

Fixed a v0.8.1 renderer exit that skipped string cleanup and corrupted relationship score positions and result totals. Added English names to both save list formatters, separated rank from event counts and translated the Home entry on Map List. Saved data and stat calculations are unchanged.

## 0.8.1 - English menu and name fixes

Added render-time English labels for shop and equipment lists, Unit Setup names, character name substitutions and stat changes. Covers 489 items, 69 full character names, 132 distinct shorter forms and 80 stat labels. Retains the original lookup keys and includes an installed-code regression test. Includes full and v0.8.0 upgrade patches.

## 0.8.0 — first English patch

The full patch targets the original Japanese PS2 disc SCPS-15104. It includes story and biography text, menus, battle interfaces, translated graphics, proportional fonts and optical spacing in large text boxes. The release build omits the local controller debug hook. No earlier public patch or DLC is required.

### Local test history

Local English test builds for SCPS-15104. Versions through 0.1.17 date to 2026-12-15. Each patch uses the original Japanese disc. Use the newest image for testing. Earlier patches are retained for regression checks.

## 0.1.85 (local debug ISO)

The 24-pixel text box renderer now adjusts English letter pairs using the original glyph contours. The font artwork, 18-pixel text and separate animated dialogue path are unchanged. Added tools/check_kerning.py. Verified the three biography lines in the Initial Cast panel on muted PCSX2.

## Biography spacing preview (0.1.84)

Added an optical spacing preview and a magnified comparison of grandmother using the installed 24-pixel bitmap. No ISO change.

## 0.1.84 (local debug ISO)

The earlier build updated the ASCII single and double quotation glyphs in both bitmap sizes while retaining their advances. Added tools/compare_bio_font.py to compare a 933 by 587 biography capture with the installed ASCII_24.TM2 font. The alternative spacing is a simulation only.

## 0.1.83 (local debug ISO, 2026-12-17)

Corrected the spacing in Alphonte Music, Inc. and replaced reversed quotation marks in the opening theme and DynaFont credits. Added tools/preview_credits.py and tools/check_credit_frames.py for muted PCSX2 credit checks.

## 0.1.82 (local debug ISO, 2026-12-17)

Added the inferred reading Katsu Nakajima to Voice Recording. The surname spelling varies across sources. See docs/credit-readings.json for the evidence. Fifteen entries covering fourteen distinct names remain in Japanese.

## 0.1.81 (local debug ISO, 2026-12-17)

Verified all 136 preserved cast identifiers against the installed English display tables. Added tools/preview_extra_names.py and tools/check_cast_evidence.py. The picker gallery in work/ui/cast-evidence.png shows all 72 distinct labels. The name audit did not change the ISO.

Translated both shopping street barrier headings across 11 lighting and storefront variants. Added checks for the angled lettering, contrast, opacity and boundaries.

## 0.1.80 (local debug ISO, 2026-12-17)

Extended the PCSX2 story preview to all 15 sequences. Added screen-only capture and a visual comparison report at work/ui/story-80/review.html. Matched 207 captions in 151 frames. The preview and review tools leave the built ISO unchanged.

Translated 207 picture captions across 15 story sequences, including the five animal tales. Added tools/story_cards.py and tools/check_story_cards.py. The renderer retains the original palettes and mixed raw and compressed TUFF block boundaries. Added a PCSX2-only preview for three short sequences.

## 0.1.79 (local debug ISO, 2026-12-17)

Translated the War Log chapter card and subtitle. Retained the bilingual series logo. Rebalanced crowded history screens within ten visible rows and spelled out both percentages because the renderer swallowed the symbol and space. Added tools/check_opening.py to verify the installed art and four affected pages.

## 0.1.78 (local debug ISO, 2026-12-17)

Standardized Kumamoto Fortress in the opening narration to match the glossary and four dialogue references. Added tools/check_name_order.py.

## 0.1.77 (local debug ISO, 2026-12-17)

Fixed a repeated word in two invitations to play King's Game again. Added tools/check_repeated_words.py to flag repeated English words in dialogue and UI exports.

## Title graphics verification on 0.1.76

Added check_title_pixels.py for the five title sheets. Compared packed pixel data against four cold-boot snapshots and inspected frame 2650 from the two matching film copies. No ISO changes.

## Cold boot on 0.1.76

Verified a fresh Sara War Log through the first classroom briefing. The installed daytime chart and full archive index matched both classroom snapshots.

## Classroom replay on 0.1.76

Verified the daytime background and interactive timetable in PCSX2 using two disposable state copies. No disc changes.

## 0.1.76 (local debug ISO, 2026-12-17)

Added the English heading TIMETABLE on four classroom wall charts. The full interactive schedule is unchanged. Screened 110 school background variants.

## Alternate backgrounds after 0.1.75

Extended offline decoding to the 768 by 512 ending screen and the 60 stored tiles of 2B14A. Indexed 23 alternate scene records and rechecked 41 prior RGB hashes.

## Event graphics extraction after 0.1.75

Added read-only decoding for four 640 by 448 UFF backgrounds. Expanded the event review index to 41 color assets and verified the preview pixels. No disc changes.

## Event background review after 0.1.75

Screened 23 event and residential backgrounds. Recorded three uncertain sign regions without changing the disc.

## Voice credit research after 0.1.75

Recorded Aoi Studio evidence for 182 and an alternate reading for 185. Both remain pending. No ISO changes.

## Numeric QA after 0.1.75

Completed the numeric comparison pass on the current English exports. Recorded the final 145 quantity checks. The report keeps 30 runtime slot differences visible. No disc changes.

## 0.1.75 (local debug ISO, 2026-12-17)

Seven bowling exchanges now include a score of exactly 100 in the speaker’s estimate. Kept the solo ending distinct. Reviewed dialogue, narrative fields, sound-test labels and tutorial quantities.

## 0.1.74 (local debug ISO, 2026-12-17)

Clarified the 1.25 multiplier in two outing conversations. Checked 165 additional numeric candidates, including prices, journal attributions and repeated lines.

## Script QA after 0.1.73

Checked 133 additional numeric candidates in TV listings, opening hours, end-of-day instructions, dates and durations. No ISO changes.

Recorded 276 single-number equivalents and ten tutorial rows covering the 3 AM cutoff. No game data changed.

Reviewed 32 numeric differences. Added --pending to check_script_numbers.py and recorded context hashes in docs/number-review.json.

Separate runtime placeholders from quantities in the numeric checker. Compare placeholder letters and normalize grouped prices and selected Japanese ten-thousand units.

Added tools/check_script_numbers.py to flag numeric differences across English exports. No ISO changes.

## 0.1.73 (local debug ISO, 2026-12-17)

Installed four free-mode navigation log corrections for Hotateya and Cemetery. Added tools/check_free_log.py and verified all 93 fields. Reversing the 87 changed bytes in memory reproduced the previous ISO hash. Verified the 0.1.72 recovery patch.

## Free-mode log edits after 0.1.72

Corrected three references to Hotateya and changed graves to Cemetery. Exported all 93 free-log rows. The four changes fit their original slots in a local overlay preview. No ISO changes yet.

## 0.1.72 (local debug ISO, 2026-12-17)

Checked 12 item and two repair help entries in a disposable state. Added tools/extra_help_preview.py and tools/check_extra_help.py. All 70 status help descriptions now have a capture, including 20 preview-only cases. No ISO changes.

Verified three normal trait panels and wraparound. Previewed six Special descriptions in disposable copies with tools/trait_preview.py. No disc changes.

Verified all 17 unearned medal help panels in muted PCSX2. Added tools/check_medal_panels.py and work/ui/medals-0.1.72.json. No disc changes.

Verified all 20 Skills help panels in muted PCSX2. Added tools/check_skill_panels.py and work/ui/skills-0.1.72.json. No disc changes.

Verified all ten main status help bodies and cursor wraparound in muted PCSX2. Indexed five tabs and eleven help captures. Added tools/check_main_status.py. Kept the original rank heading and value format. No ISO changes.

Installed five FIRE HOSE labels. Verified 11259 archive members and all 812 UI regions. Only backgrounds 571, 575, 579, 583 and 587 differ from the previous disc. Verified reconstruction of 0.1.71. Recorded the school walk and inventory screens in work/ui/hall-route-0.1.72.json.

## Hall label preview after 0.1.71

Reviewed 22 additional school views and prepared FIRE HOSE for five lighting variants. Added tools/hall_cabinet.py and tools/check_hall_cabinet.py. No ISO changes.

## 0.1.71 (local debug ISO, 2026-12-17)

Installed the Hotateya poster and four provisional menu fragments. Verified the installed asset and reconstruction of 0.1.70 from its patch. Added tools/compare_members.py and compared 2,468,544,512 bytes against 0.1.70. Only member 1197 changed.

## Diner interior preview after 0.1.70

Prepared four readable menu fragments and the Hotateya wall poster in member 1197. Added tools/diner_interior.py and tools/check_diner_interior.py. The preview fits the existing 385024-byte allocation. No ISO changes.

## 0.1.70 (local debug ISO, 2026-12-17)

Installed 15 chair symbols on the indoor burger shop pennants. Checked all five backgrounds against the compiled lettering and confirmed that all other ISO bytes match 0.1.69. Verified recovery of the previous ISO. Added a review of 11 town backgrounds.

## Indoor pennant preview after 0.1.69

Prepared 15 seating symbols on five burger shop backgrounds. Added tools/burger_pennants.py and tools/check_burger_pennants.py. Compression and pixel checks passed in preview mode. No ISO changes.

## 0.1.69 (local debug ISO, 2026-12-17)

Translated 11 upstairs seating signs and five open storefront signs. Checked the installed lettering and verified that the ISO matches 0.1.68 outside those 11 backgrounds. Verified recovery of 0.1.68 from the local patch. The shuttered lower signs and indoor pennants remain unchanged.

## 0.1.68 (local debug ISO, 2026-12-17)

Installed 12 Hotateya signs across six outdoor backgrounds. Verified all six members against the generated lettering, including unchanged opacity, palette and frame edges. The ISO matches 0.1.67 byte for byte everywhere else. Verified reconstruction of the previous ISO from its patch. Live street views still need testing.

## Hotateya preview after 0.1.67

Prepared English lettering for 12 exterior diner signs in six lighting variants. Added tools/hotateya.py and tools/check_hotateya.py. All six compressed backgrounds fit and decode correctly. The installed ISO is unchanged.

## 0.1.67 (local debug ISO, 2026-12-17)

Added tools/check_item_variants.py to catch source spellings missed by exact comparisons. Reviewed 12 candidates. The two possible i421 matches still need confirmation. No disc changes.

Reviewed Kunashiri, Seijaku and Shishin. Expanded the installed battle menu check from 18 to 24 labels. Six item names remain flagged. No disc changes.

Verified both ways to decline Sora’s lunch invitation in muted PCSX2. Recorded the dialogue pages and relationship changes in work/ui/sora-refusals-0.1.67.json.

Translated the cafeteria counters and tray return across four backgrounds. Verified 14 sign placements, preserving palette bytes, pixel opacity, depth layers and original block allocations. Confirmed the close and wide daytime views in PCSX2. The previous recovery patch decoded to the exact 0.1.66 ISO.

## 0.1.66 (local debug ISO, 2026-12-17)

Verified the accepted lunch invitation and Ramen results. Added a read-only GPO-BUFF background decoder and staged English labels for 14 cafeteria sign placements across four backgrounds. The ISO still shows the original signs.

Added tools/check_state_table.py to flag incompatible archive indexes in older PCSX2 states. Verified a fresh War Log through lunch and previewed Ueda's exact 40-character answer in both cursor positions. No ISO changes.

Revised 114 answers in 35 members, including five final edits for Hazuki, the sock event, Mibuya, Noel and Taniguchi. Kept Ueda's complete six-animal list. Verified all 11259 archive members, the 0.1.65 recovery patch and 12 disposable menu previews. Retained patches for 0.1.56 through 0.1.65.

Revised 33 more answers in 20 members. Fixed the reply to Aya's hidden charms joke and Haruka's warning about her expression. The choice scan now has 15 strings over 20 characters, six of them event answers.

Shortened another 68 event answers across 22 scripts. The working scan now finds 48 static strings over 20 characters, including 19 in event choices. Verified the changes against the installed scripts in memory.

Shortened eight answers missed by the pixel width check. Added a separate 20-character check to tools/choice_widths.py after testing the Ueda menu in disposable states. Working results now go to work/ui/choice-widths-working.json.

## 0.1.65 (local debug ISO, 2026-12-17)

Shortened Ueda's first choice to “What's before -o?” so the name clue remains visible when the second response is selected. Updated the character menu check for 0.1.65 onward.

Verified both cursor positions and all 27 SELECT map labels in game. Added tools/check_ueda_map.py and tools/choice_widths.py. Compared the new disc with 0.1.64 and verified all 11259 archive members. Retained patches for 0.1.55 through 0.1.64.

## 0.1.64 (local debug ISO, 2026-12-17)

Checked both attendance modes, all three individual Physics effort choices and four combined result pages. Indexed 16 captures in work/ui/sara-classes-0.1.64.json.

Confirmed the revised advice in game. Matched 14 dialogue pages to the English export and checked the Simulator Room map and SELECT prompt.

Clarified Sora's first homeroom advice at 10157:002989. “Between battles” covers all days without combat, including school days. The 0.1.63 capture check now covers 27 pages and retains the earlier wording for comparison.

Verified 11,259 archive members. The only changes are the compressed homeroom member and its length entry. Verified the previous xdelta and retained versions 0.1.54 through 0.1.63 as patches.

## 0.1.63 (local debug ISO, 2026-12-17)

Checked four navigation and scene labels, plus 17 pages of Sara's first homeroom. Added tools/check_sara_homeroom.py and a capture index. No disc changes.

Verified Sora Kojima's introduction and all six first-impression responses in Sara's War Log. Recorded the relationship changes and screenshot paths in work/ui/sora-impressions-0.1.63.json.

Added tools/check_staff_roll.py to compare the complete installed roll with the English export and original formatting. It checks that entries 97 and 103 are updated together. Recorded a pronunciation lead for 185 without changing the disc.

Settled the English pun for i235 in the glossary. Nine item labels remain provisional. Rechecked 834 translated rows, 489 original keys and 801 inventory messages with tools/check_item_text.py.

Checked both introduction choices in Sara Ishida's War Log opening. Confirmed the unselected refusal fits. Indexed 13 emulator captures in work/ui/commission-0.1.63.json. No disc changes from this check.

Added Kenichi Moriguchi to voice text support using paired Japanese and romanized credits. The roll now has 303 translated entries, two preserved copyright lines and 16 pending entries. Verified that only this line changed from 0.1.62 and that the previous xdelta reconstructs the previous ISO.

Added tools/check_preserved_dialogue.py to check the content, counts and order of 460 preserved rows in 22 files. The report contains IDs and categories only. No executable, overlay or movie changes.

## Model names after 0.1.62 (2026-12-17)

Resolved nine glossary flags for Eiko, Koen and Koki. Linked each entry to the corresponding rows of both battle menus and added disc checks for all 18 labels. Ten item labels remain under review. The installed English wording was already consistent with the source, so the ISO is unchanged.

## Later roster checks after 0.1.62 (2026-12-17)

Extended the cast preview and screenshot checker to the 47 remaining character IDs in TITLEMESS. Verified 117 biography lines, six blank descriptions and the repeated character entries across all three lists. No disc changes.

## Additional cast text after 0.1.62 (2026-12-17)

Added a disposable cast preview and expanded the screenshot checks to cover the six extra White Chapter names, eight biography lines and two intentionally empty panels. Verified the text in muted PCSX2. No disc changes.

## Initial cast check after 0.1.62 (2026-12-17)

Cold-booted the English disc in muted PCSX2 and cycled through the initial War Log roster. All 16 names and biographies matched the English exports in memory. Added tools/check_initial_cast.py and work/ui/initial-cast.json with screenshot paths and bounds for all 35 biography lines. No disc changes.

## 0.1.62 (local debug ISO, 2026-12-17)

Added Masanori Takano in rendering programming and Akitaka Ito in merchandising. See docs/review.md for cross-references and the provisional identity match for Ito. The roll now has 302 translated entries, two preserved entries and 17 unresolved entries. Verified that only these two lines changed from 0.1.61. Both copies of the opening movie match the version tested in muted PCSX2. The 0.1.61 patch reconstructed the previous ISO exactly.

## 0.1.61 (local debug ISO, 2026-12-17)

Matched the opening title and subtitle backgrounds to the source white. The new decoded-frame test compares both fills against the adjacent background across the 80-frame hold and 112-frame fade. All four samples match at Y=233 during the hold. During the fade the largest sampled difference is two luma levels. Verified the previous patch by reconstructing 0.1.60.

## 0.1.60 (local debug ISO, 2026-12-17)

Translated the chapter title and subtitle in both copies of the opening movie. Kept the stylized Japanese series logo as on the title screen. The English card holds for 80 frames and fades over 112. The original title animation leads into the card. Both installed copies pass the 2,805-frame decode check. Preserved audio bytes, video packet positions, timestamps and file sizes. Physical PS2 movie playback needs testing because the replacement uses different MPEG quantization and padding.

Added tools/movie_title.py and work/ui/movie-title.json. Building now requires ffmpeg, ffprobe and Windows Arial Bold. The executable, overlays and archive contents are unchanged from 0.1.59. Verified that the 0.1.59 patch reproduces its ISO.

## Embedded graphics review after 0.1.59 (2026-12-17)

Added tools/check_embedded.py and work/ui/embedded-textures.json. Scanning 7,090 archive members found 382 embedded TIM2 textures across eight files. Verified all 367 standalone matches against the English disc and checked the 15 pack-only textures. No disc changes.

## 0.1.59 (local debug ISO, 2026-12-17)

Translated the Yavanet shopping logo and lower badge slogan. The upper arc reads “ANYTHING YOU NEED” and the lower arc now reads “WE HAVE IT”. Added picture-specific checks for the four-image TIM2 file. The first and fourth images and all palettes remain byte-identical. The texture fits the original three compressed blocks. Check the curved lettering in the live shopping screen.

Compared with 0.1.58, only member 11193 changed. The previous patch reconstructed its ISO exactly. No executable, overlay or script changes.

## Cast display audit after 0.1.58 (2026-12-17)

Updated check_display.py to read the installed cast member and verify both the extended alias table and the item insertion code. All 136 preserved keys have English aliases. The CPU test passed and the earlier cast state contains Sara Ishida. Added docs/display-aliases.json. No disc changes.

## Glossary review after 0.1.58 (2026-12-17)

Confirmed Okaze from the kana, leaving 19 item labels under review. Added a check for all 834 applied rows matching inventory names, including 17 contextual variants and four Wednesday labels. No disc changes.

## 0.1.58 (local debug ISO, 2026-12-17)

Reviewed 160 campus lines and revised 28. Two detective results now distinguish a one-sided belief from apparent mutual dating. Revised 24 Sock Hunter lines and two boxed lunch results. Disc comparison confirmed only these three dialogue files changed and the executable stayed identical.

Added tools/check_briefcase.py for the working translation (--preview) and built disc. It checks 118 rows, six detective paths, 484 name pairs and 44 sock substitutions. These events still need live testing. Verified the 0.1.57 patch by reconstructing the previous ISO.

## 0.1.57 (local debug ISO, 2026-12-17)

Added English item names to the common dialogue substitution routine. It compares complete inventory keys, uses the existing English label decoder and preserves the original character-name path on a miss. All 489 items passed against seven captured inventories. Muted PCSX2 tests displayed Special Chocolate and Milk in controlled substitutions and Yokoyama in the normal scene. No test input is in the ISO. Natural gift, rumor and trade events and physical console behavior still need testing.

Verified all 11,259 archive members and reconstructed 0.1.56 from its patch. Reversing the new routine and its call site restored the prior executable exactly. No archive member changed.

## 0.1.56 (local debug ISO, 2026-12-17)

Fixed nine chocolate, cookie and painting result captions by separating English display names from Japanese inventory keys. Revised twelve lines across the campus, photography, painting and detective events. Reviewed the remaining three publication titles and retained their English spellings and original item keys. Twenty item labels remain flagged.

Compared the two ISOs. Only four dialogue members and the compiled player event bank changed. Reversing the three crafting edits restored each previous program byte for byte. Verified reconstruction of 0.1.55 from its patch. The new captions still need live gameplay and hardware testing.

## 0.1.55 (local debug ISO, 2026-12-17)

Revised eleven inventory messages and the title Monthly Gag Manga King. Reviewed six flagged glossary entries. Updated route checks for the translated log messages, rumor categories and training order choices. Verified all 801 item messages and 489 item labels on disc. A muted cold boot confirmed all item and trait records in memory. Fixed the inventory checker to follow the ordered record tables across both observed allocator flags. Verified reconstruction of 0.1.54 from its patch.

## 0.1.54 (local debug ISO, 2026-12-16)

Revised eleven guest biography lines, including Masayoshi Ono's civilian status, Hiroshi Ishizuka's family history, Eris Yamamoto's recruitment, Eitaro Nagano's posting and Takeharu Shima's draft exemption. Added tools/check_biographies.py to compare all 644 translated D-04 lines and the surrounding commands with the disc. Verified that the 0.1.53 patch reconstructs the previous ISO. Separated historical draft flags from current script review status in the coverage report. Run script_pass.py --write before coverage_report.py --write to refresh the local review lists.

## 0.1.53 (local debug ISO, 2026-12-16)

Fixed six English display references in compiled events. The diner and burger shop now use the translated speaker labels when a shift ends. Both versions of CS_023_001 use Haruka Yoshida in two additional places. Added a compiled dialogue audit and verified that undoing these edits restores both 0.1.52 banks byte for byte. Verified reconstruction of the previous ISO from its patch.

## 0.1.52 (local debug ISO, 2026-12-16)

Added Atsushi Katou and provisional Yasushi Fukuya readings. The staff roll now has 300 English entries and 19 pending entries. Capitalized the D-05 folder title to avoid reversed quotation marks. Verified the English timetable through the classroom Examine command. Added a scan of 1,142 dialogue and subtitle files and verified reconstruction of 0.1.51.

## 0.1.51 (local debug ISO, 2026-12-16)

Translated the six title information captions, the allied budget gauge and 44 labels on the alternate TEXP1 battle display. Synchronized both packed gauge copies.

Added an unvoiced page after the D-05 folder close-up. Verified the rest of D-05 matches 0.1.50 exactly. Verified 87 standalone sheets, 810 regions, 58 packed duplicates and 52 hangar regions. The previous delta reproduced 0.1.50 exactly.

## 0.1.50 (local debug ISO, 2026-12-16)

Translated 52 regions across six nested HANGER.BIN textures. Updated 56 packed copies of battle, briefing and result sheets. Verified the copies against their standalone English counterparts on disc. Two packs redistribute one internal sector each while keeping the original file positions and lengths. Hardware testing remains open. Verified reconstruction of 0.1.49 from its delta.

## 0.1.49 (local debug ISO, 2026-12-16)

Restored tutorial map destinations, previews and markers. Installed 45 battle status, order and enemy labels in PARTS2.TM2. Verified 85 standalone sheets and 803 regions, 27 map destinations, 136 lookup keys and 12,941 substitutions. The 0.1.48 delta reconstructed the previous ISO exactly. Extended the classroom replay tool to check and apply all five map edits.

## 0.1.48 (local debug ISO, 2026-12-16)

Translated 44 timetable labels and nine mission summary captions. Verified 11,259 archive members, 758 regions on 84 sheets, 12,941 substitutions and 136 alias keys. Added provisional readings for Kazumi Kusafuka and Yuko Kitai based on matching credits in other games. The staff review now has 298 English entries and 21 unresolved entries. Verified reconstruction of 0.1.47 and kept ten prior patches.

## 0.1.47 (local debug ISO, 2026-12-16)

Included eight mood icons and 17 equipment captions. Verified all 11,259 archive members, 82 UI sheets, 705 regions, 136 alias keys and 12,941 script substitutions. The previous delta reproduced 0.1.46 exactly. Retained ten previous patches. The four changed sheets need in-game inspection.

## Equipment panels (prepared for 0.1.47, 2026-12-16)

Translated three equipment captions and seven class labels in both enabled and disabled states. Verified 81 sheets and 697 regions in the preview. The three equipment sheets are pending a new build.

## 0.1.46 (local debug ISO, 2026-12-16)

Translated both character labels on the Relationships screen and eight battle summary cells. Verified 78 sheets, 680 regions and all 11,259 archive members. Tested 69 character labels and four fallbacks against the installed and resident code. Followed Ami to the classroom. Retained ten earlier patches after reconstructing 0.1.45 and matching its SHA-256. The display changes reuse translated string padding and require hardware testing.

## Battle summary labels (prepared for 0.1.46, 2026-12-16)

Translated eight RSLFONT1 cells using the original blue palette. The preview now covers 680 regions across 78 sheets. These eight cells are pending a new build.

## 0.1.45 (local debug ISO, 2026-12-16)

Included the training banners and four introduction choice edits. Verified all 11,259 members and 77 translated UI sheets. Confirmed the refusal fits while unselected in Ko's introduction and leads to Sora's greeting. Reconstructed 0.1.44 from its patch and matched its SHA-256 before retiring the older ISO. Retained ten earlier patches.

## Training banners and introduction choice (prepared for 0.1.45, 2026-12-16)

Translated all three training outcomes on TR_RS.TM2. Shortened the second introduction option in four scripts to "No, I know them." so it fits before selection. These changes follow the 0.1.44 build.

## 0.1.44 (local debug ISO, 2026-12-16)

Verified all 11,259 archive members and the complete disc. Confirmed the new cast and trait spacing in muted PCSX2. Followed Ami's route to the superior officer, introduction objective and Sora Kojima's greeting. Reconstructed 0.1.43 from its delta and confirmed its SHA-256 before retiring the older ISO. Retained ten deltas.

Tested 0.1.43 through Sara's opening biography in muted PCSX2. Split the cast texture into eleven independently sampled labels and cleared the unused gutters. Reduced the trait label width from 46 to 40 pixels. Both sheets fit the original archive allocation. These fixes await a new build.

## 0.1.43 (local debug ISO, 2026-12-16)

Integrated the reviewed script exports and graphics into the default build. The disc applies 152,704 rows and preserves 136 original keys with English display aliases. All 67,097 previously staged rows are accounted for. Kept 23 staff credits in Japanese pending reliable readings.

Added tools/check_integrated.py to read back the display tables and check substitution counts by archive member. The previous ISO was reconstructed from its xdelta and matched by SHA-256 before retirement. Retained ten prior xdelta files.

Hardware testing is outstanding. Test the title and profile hooks, font texture margins, dialogue waits, expanded event programs and loading of TESTMSG.DBX and CS130TXT.BIN. Both files redistribute compressed blocks inside their existing disc extents.

## Staff roll and dialogue checks (offline, 2026-12-16)

Corrected the E-Game programming credit to Hiroshi Iwai. The staff roll has 296 English entries, two preserved entries and 23 pending readings. The script audit now compares numbered and angle-bracket substitutions across the installed and staged text. The packing preview applied 152,704 entries and deferred 136 lookup keys. The test ISO remains at 0.1.42.

## Title, unit and report graphics (offline, 2026-12-16)

Translated the fiction notice, three chapter headings and subtitles, hospital cards, results panel, briefing and status labels, date markers and two unit detail layouts. Preserved the central logo artwork and the result scores. The staged graphics index now covers 76 sheets and 655 regions, including 645 with text. No new image or release.

## Command, mission and bulletin graphics (offline, 2026-12-16)

Added 167 English label regions on 18 more indexed textures. The preview covers 448 regions on 53 sheets, including three command states, map locations, mission cards, bulletin headings, votes, the story key and the five outcome banners. Kept the previous image unchanged.

## Menu and graphic translation (offline, 2026-12-16)

Added five image and popup selectors missed by the initial extraction. Added 25 graphic labels for results, priorities and relationships to the staged preview. Verified 35 texture sheets and 281 regions. Added a separate check for Japanese remaining outside extracted rows in line-oriented files. No ISO change.

## Additional cast names (offline, 2026-12-16)

Added 49 English display names covering the remaining 69 cast and executable references. Preserved the lookup strings and result labels. The staged item decoder now indexes groups of 32 items. Tested all 489 labels and both out-of-range cases. No change to the existing disc image.

## Initial Cast display (offline, 2026-12-16)

Added four display-only calls to the staged preview for the White Chapter cast list and selected name. Added Auto to the English alias table and checked all 136 deferred lookup entries. The 0.1.42 image and its default build path still use the earlier display code.

## Archive fitting and dialogue timing (offline, 2026-12-16)

Resolved the 11 initial packing failures in the English preview. Edited battle dialogue, removed comment bodies in eight members and redistributed whole sectors inside two multi-block files. Added checks for staged dialogue pauses. The original archive offsets, sector allocations and ISO remain unchanged.

## Combined script preview (offline, 2026-12-16)

Added a dry run for staged English exports. Reused the address table and battle field checks, checked menu fields, restored seven dialogue waits and expanded comment trimming for translated reaction sections. Kept 24 tentative staff readings outside the game. No ISO change.

## Staff reading follow-up (offline, 2026-12-16)

Added provisional readings to four credit entries. Checked the spelling of both Suzuki credits against each other. No new image.

## Inventory and biography review (offline, 2026-12-16)

Added the Items heading and routed its item list through the English inventory table. Reused eight requisition aliases for the supply list. Checked 21 scene parameters, ten font fragments and 13 formatting entries. Added a provisional English line for Satomi's damaged biography and CPU tests for the new menu calls. No new disc image.

## Activity prompts, order history and class changes (offline, 2026-12-16)

Added 21 English entries, including pet care, telepathy, food orders, class names and skills. Connected two order history paths to the requisition display names. Checked 30 internal keys and controls, two food keys, three fallback records and three numeric fields. No new image.

## Requisition list and help text (offline, 2026-12-16)

Prepared 126 English list names and 16 help lines. Added a display lookup at the list constructor, kept Japanese comparisons intact and verified the rebuilt tables offline. Recorded hardware and selection checks in docs/review.md. No new image.

## Free-mode location and event review (offline, 2026-12-16)

Translated the location fallback as Unknown. Added English references for 47 internal names and formatting tokens. Checked the three route keys in the overlay startup code. No new image.

## Staff roll and binary review (offline, 2026-12-16)

Added provisional readings for 16 staff entries and indexed their sources. Verified three name delimiters and 32 numeric fields, including one previously counted as a probable address. No new image.

## Save names and actor index (offline, 2026-12-16)

Translated the memory card title and 21 animal names. Added checks for title encoding, the line break, indexed animal names and 43 actor lookup keys. Kept 24 personal name readings provisional. No new image.

## Relationship panel and character events (offline, 2026-12-16)

Translated twelve relationship, scene and AI menu entries. Verified 130 internal entries and checked the relationship heading with 462 ordered pairs of names. No new image.

## War status and battle reports (offline, 2026-12-16)

Translated 40 executable entries for war status, results, grades, allied units and test labels. Four previously preserved comparisons now follow the English status names. Verified 74 lookup keys and 37 non-text records. No new image.

## Character history and inventory events (offline, 2026-12-16)

Translated four ages, twenty history entries and four activity labels. Added checks for 147 lookup keys covering inventory, item locations, scene conditions, medals and hospital stays. No new image.

## Parameter viewer and class names (offline, 2026-12-16)

Translated nine class names, twelve speech styles and two headings in the parameter viewer. Documented 114 internal lookup keys. No new image.

## Guide map and free mode events (offline, 2026-12-16)

Translated the guide map suffix and two value signs. Added English references for 136 free mode keys and identified 12 apparent strings as address data. No new image.

## Status traits and grades (offline, 2026-12-16)

Translated six trait names and six letter grades. Preserved 36 lookup keys and separated the displayed Spirit Hand name from its internal key. No new image.

## Hangar messages and unit categories (offline, 2026-12-16)

Translated 23 entries, revised three related prompts and preserved nine stat keys. Added checks for dock names, status messages and the nine short unit labels. No new image.

## Unit setup and staff credits (offline, 2026-12-16)

Translated 69 labels and five staff entries. Added checks for shared mission names, location pointers and fixed menu fields. Three staff readings are provisional. No new image.

## Profile labels and comparison keys (offline, 2026-12-16)

Translated 12 profile entries. Verified both uses of each class label and preserved 34 stat and experience keys. Recorded 117 comparison and lesson keys in the executable. No new image.

## Hangar fields and data lookups (offline, 2026-12-16)

Translated 45 status and hangar entries, including panel headings, pilot and wearer fields, movement types, ratings, units and blank values. Verified 141 executable lookups, 23 model selectors and 16 terrain identifiers. No new image.

## Result screen (offline, 2026-12-16)

Translated 42 result-screen entries covering roster status, outcomes, difficulty, mission names and numerical summaries. Repacked the mission names into their original 176 bytes. Verified 16 class-name pointers. Added reversible table checks and recorded both font widths in work/ui/result-screen.json. No new disc image.

## Confirmation buttons (offline, 2026-12-16)

Translated four Yes/No pairs and one OK label in the executable and free-mode overlay. Confirmed one numeric array and two label pointers are data. Preserved their bytes.

## Appearance menus and recovery messages (offline, 2026-12-16)

Translated 18 weather, time and clothing choices, two debug commands and two recovery message separators. Added checks for 27 internal comparison and stat keys. Validated 3,552 non-text matches in the executable range table and its records, including 600 previously pending candidates. No new image.

## Tutorial speaker and event lookups (offline, 2026-12-16)

Added a display variable for 41 tutorial speaker calls. Recorded 77 reference entries for actor, location, inventory and event logic. Added a provisional English reading for staff credit 45. No image was built.

## Class summaries and item messages (offline, 2026-12-16)

Changed the class list separator to a comma and space. Added English substitutions for 13 items and eight stat references in charm, curse and bouquet messages. Documented 107 internal keys, including outing tickets and NPC training stats. Verified an in-memory rebuild of CSPCAQA.BIN. The final compressed block starts one sector earlier. No new disc image.

Added 18 weather, time and outfit terms to the overlay glossary. These are draft display labels only.

## Software rewards and conversation topics (offline, 2026-12-16)

Added ten software reward names and reused Virtual Pet for the eleventh branch. Kept the inventory IDs separate from the English acquisition message. Checked twenty topic substitutions and recorded 63 internal table entries. No new image.

## Collection menus and karaoke (offline, 2026-12-16)

Translated 22 inventory names in both sock collection menus and restored the missing karaoke title ending. Added a selection mapping for inventory removal and collection flags. Recorded 23 cast keys, 34 background keys and three reaction values. Verified 27 non-text command table entries. No new image.

## Battle fallback and compiled parameters (offline, 2026-12-16)

Added nine battle overlay labels and recorded English equivalents for 145 compiled keys. Preserved the faction lookup while translating the empty-name fallback. Added checks for 676 parameter uses including 29 result-window arguments. No new image.

## Battle status labels (offline, 2026-12-16)

Added 32 battle overlay translations covering unit roles, classes, locations, distance, status values, Scipio and a diagnostic. Verified 18 original character lookups and 19 number, spacing and format entries. Identified 140 numeric records and two class pointers. No new image.

## Free-roam activities and system messages (offline, 2026-12-16)

Added 20 free-roam status strings and six system messages. Recorded English equivalents for 18 mission selection keys and added a check against the original lookup table. No new image.

## Staff roll readings (offline, 2026-12-16)

Added 12 staff credit lines for nine people and recorded sources in docs/credit-readings.json. Fifty staff lines remain open. No new image.

## Compiled dialogue speakers (offline, 2026-12-16)

Added 21 English speaker labels to 70 dialogue calls in CSNPAQA and CSPCAQA. Preserved shared voice and portrait identifiers. Recorded 221 comparison keys, two player lookups and 15 bytecode references in the script audit. No new image.

## Penguin skills and event results (offline, 2026-12-16)

Translated Marksmanship and Speech in level-up messages and verified the other two skill substitutions. Added Max Stamina, Max Energy and three skill XP labels to the result window. Preserved ten event parameter keys and two skill lookups. No new image.

## Event and tutorial speakers (offline, 2026-12-16)

Added 107 English labels across tutorial, event and civilian scripts. The scene builder inserts 19 of these translations into 26 dialogue calls while preserving cast assignments. Added checks for 68 cast references, 12 parameter aliases and three skill keys. No new image.

## Debug menu selections (offline, 2026-12-16)

Integrated 90 English debug choices and three character group labels into the script queue. Added selection tables to keep the original operation keys and supplied missing separators before the first option in three parameter menus. The rebuilt debug script fits both original archive blocks. No new image.

## Training comparisons and result labels (offline, 2026-12-16)

Translated the last five unmatched skill comparisons. All 1,800 within-menu comparisons preserve the original outcomes. Added Morale and Cash to the display-only result routine, documented 129 shared parameter keys and added a processor-level loop test. No new image.

## Scene titles and dialogue inserts (offline, 2026-12-16)

Translated 16 entries used at 18 display sites, including training confirmations, destination names and end-of-day headings. Added English reference labels for 472 action keys and a script tree check for their 1,729 uses. No new disc image.

## Box lunch selections (offline, 2026-12-16)

Translated five choices in each of four lunch menus. English meal names drive the menu comparisons and the original item keys drive inventory removal. Both combined banks fit their existing archive allocations. No disc changes.

## Training orders (offline, 2026-12-16)

Translated all 18 skills and nine stats in the training order menu. The script now saves the original skill key by option number and reads the saved order for both cap checks. Verified the combined bank against its original 13 compressed blocks. No disc image change.

## Shared diagnostic labels (offline, 2026-12-16)

Added 17 English print copies for 11 shared literals while preserving lookup keys. Added English reference labels for 856 internal literals in three compiled banks. Tested 1,869 combined entries in memory. No disc changes.

## Social choices (offline, 2026-12-16)

Translated 24 karaoke, walk-home and conversation strings in bank 10178. Split the karaoke heading from its background identifier. Rebuilt the bank in memory with all 212 available translations. No new image.

## Compiled conditions (offline, 2026-12-16)

Added guarded support for the 152 GpoScript condition sections in bank 10181. Translated three printed messages and added 358 English references for unchanged condition keys. Verified 27 section table offsets across four banks. No new disc image.

## Compiled script messages (offline, 2026-12-16)

Translated 69 messages used at 85 print sites across three compiled script banks. Added checks for every caller and verified the rebuilt token streams. No disc changes.

## Free-roam motion menu (offline, 2026-12-16)

Translated 68 motion previews and 31 related controls, menu labels and diagnostics. Added fixed-slot support for all 99 entries. The playable image remains unchanged.

## Free-roam messages (offline, 2026-12-16)

Translated 93 messages covering scene requests, menu transitions, travel restrictions, navigation diagnostics and score formatting. Added their fixed offsets to the free-roam overlay builder. No disc image change.

## Save records and platoon results (offline, 2026-12-16)

Translated 62 entries covering save records, event ranks, platoon changes and system diagnostics. Added width checks for populated counters and every pairing of the nine unit labels. No new image.

## Equipment help (offline, 2026-12-16)

Added 89 equipment descriptions, development requirements and maintenance readouts. Corrected search log condition 11 to Tanker or Scout. The original menu separately says Pilot or Scout.

## Scene and script diagnostics (offline, 2026-12-16)

Added 89 English strings covering portrait direction, scene playback, audio cues, AQUA parser errors and requisition diagnostics. Extended the executable round-trip check to include scene-log.en.json. No disc changes.

## Search and system logs (offline, 2026-12-16)

Added 50 English messages for search milestones, cause registration, missing resources, save/load diagnostics and variable tracing. Left standalone lookup keys unchanged. No new disc image.

## Character readouts (offline, 2026-12-16)

Translated 70 executable strings covering character attributes, speech styles, relationship ratings, attendance and three-day records. The audit now lists probable address table entries separately. The playable image remains at 0.1.42.

## Battle narration and command labels (offline, 2026-12-16)

Translated 65 battle narration fragments, 28 battle setup labels, three commander name entries and two adjustment headings. Extended the battle overlay builder and verifier to preserve the narration pointer table and name markers. Recorded 382 cast and action references, including 175 internal keys. No ISO changes.

## System events and script conditions (offline, 2026-12-16)

Translated 170 executable and overlay strings covering save and load, awards, inventory, daily reports, classes, hangar menus and postwar outcomes. Extended the free-mode overlay builder and verifier for 55 fixed notices, including the earlier 15. Added English references for 514 script values. No disc changes.

## Compiled event menus and table references (offline, 2026-12-16)

Translated 82 literals across seven event programs, covering 103 text uses. Separated visible menu titles from backdrop and cause references and preserved ten cafeteria movement calls. Added 524 English reference entries for event and data fields. No disc changes.

## Chapter profiles and system notices (offline, 2026-12-16)

Translated 60 cast descriptions, 66 deferred display names and 30 system notices. Added English references for 460 locator fields across the other two chapters. Preserved 119 comparisons and 22 location and item assignments. Added a local pending ID index for subsequent audits. No disc changes.

## Scene references and reunion names (offline, 2026-12-16)

Translated the 37 given names passed to the reunion dialogue and the SC4_7V ending title. Added English references for 1,435 cause, locator and schedule fields. Verified 5,141 scene arguments and retained 37 character lookup keys. No disc changes.

## Editor names and event speakers (offline, 2026-12-16)

Romanized all 100 editor presets in the family, given and two reading columns. Translated 27 speaker labels. Checked 378 cast references against the display aliases and preserved 63 player references in dialogue and stat windows. No disc changes.

## Look text, debug controls and script references (offline, 2026-12-16)

Translated eight Look thoughts, five background labels, one test-window name and 35 debug menu strings. Verified all 20 time choices against their minute values. Preserved 2,771 internal references, including movement targets, item and skill lists, expression assignments and cafeteria plate keys. No disc changes.

## Relationship notices and additional choices (offline, 2026-12-16)

Translated 44 relationship and stat message entries plus 89 menu, branch and display entries. Covered CS901 and CS903, Penguin, Setoguchi, the betrayal scene and battle test controls. Added checks for matched switch labels, section relocation, reversible edits and long names. No disc changes.

## Debug menus and diagnostics (offline, 2026-12-16)

Translated 633 DBG menu and help strings and 2,260 diagnostic messages across 85 scripts. Added five line breaks to item help. Kept 90 potential selection keys separate in an English reference file and excluded four relationship indices from direct print edits. Added reversible script checks. No disc changes.

## Event choices (offline, 2026-12-16)

Translated 293 direct options and 11 conditional labels across 149 menus. Checked both answer slots, quote boundaries and reversible edits together with the 199 prompts. No ISO changes.

## Character keys and event prompts (offline, 2026-12-16)

Translated 199 event prompts, titles and notices. Added an English display glossary for four name forms per character across 69 characters. Preserved 1,509 CHR fields and 6,845 AQA index references separately from translations. No ISO changes.

## Battle display labels (offline, 2026-12-16)

Translated 620 fields in BSTR7–14 and added 36 Genju terms. Checked all 310 pairs for width ordering, shared source text and matching Early FOX labels. All 985 extracted BSTR fields have English entries. No ISO changes.

## Battle roster and map labels (offline, 2026-12-16)

Added 365 English fields from 14 BSTR tables covering roster forms, missions, terrain, locations, distances, status, commands, buildings, roles and unit types. Added offline table checks. No ISO changes.

## Scene titles and menus (offline, 2026-12-16)

Recovered 33 omitted debug labels with hyphenated selectors. Added 123 English fields including the recovered labels and preserved four display symbols. Checked original field names, menu widths and reversible edits. No ISO changes.

## Battle alerts and hangar menus (offline, 2026-12-16)

Added 33 battle messages and 40 animal list and hangar fields. Preserved 20 separators, units and signs. Verified 14,263 battle fields and added menu width and reversible edit checks. No ISO changes.

## Deployment and mission briefings (offline, 2026-12-16)

Translated 105 SMSGDB1 fields across 43 messages. Extended battle validation to 14,230 fields including deployment times, equipment and enemy location substitutions. No ISO changes.

## Battle dialogue, C72 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC72. Verified 14,125 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C71 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC71. Verified 14,001 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C70 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC70. Verified 13,877 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Yasumitsu Wakamiya, C69 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC69. Verified 13,753 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Takeharu Shima, C68 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC68. Verified 13,629 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C67 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC67. Verified 13,505 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C66 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC66. Verified 13,381 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C65 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC65. Verified 13,257 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C64 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC64. Verified 13,133 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Eris Yamamoto, C63 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC63. Verified 13,009 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Hiroshi Ishizuka, C62 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC62. Verified 12,885 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Satomi Kozeki, C61 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC61. Verified 12,761 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C60 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC60. Verified 12,637 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C59 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC59. Verified 12,513 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Yukari Tagami, C58 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC58. Verified 12,389 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C57 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC57. Verified 12,265 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Toshiro Suzuki, C56 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC56. Verified 12,141 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Tomomi Tsujino, C55 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC55. Verified 12,017 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Hirokazu Takeda, C54 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC54. Verified 11,893 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Mizuho Kurano, C53 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC53. Verified 11,769 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Junichi Tajima, C52 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC52. Verified 11,645 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Seiji Sakuma, C51 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC51. Verified 11,521 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Mai Shibamura, C50 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC50. Verified 11,397 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C49 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC49. Verified 11,273 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C48 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC48. Verified 11,149 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Tadataka Zengyo, C47 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC47. Verified 11,025 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Nami Komi, C46 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC46. Verified 10,901 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Kaen Yuki, C45 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC45. Verified 10,777 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C44 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC44. Verified 10,653 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C43 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC43. Verified 10,529 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C42 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC42. Verified 10,405 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C41 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC41. Verified 10,281 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C40 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC40. Verified 10,157 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Yukiko Araki, C39 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC39. Verified 10,033 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C38 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC38. Verified 9,909 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C37 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC37. Verified 9,785 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C36 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC36. Verified 9,661 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle dialogue, C35 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC35. Verified 9,537 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Ryuzoji, C34 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC34. Verified 9,413 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Miki Kinjo, C33 (offline, 2026-12-16)

Added 124 reviewed fields to complete BMSGC33. Verified 9,289 battle fields for reversible edits, controls and sample widths. No ISO changes.

## Battle character C32 and shared lines (offline, 2026-12-16)

Added all 131 C32 fields and seven matching entries in each of C33–72, for 411 new fields. Extended the battle verifier to check complete and partially translated character files without TESTMSG counterparts. No ISO changes.

## Battle characters C26–C31 (offline, 2026-12-16)

Added 1,572 reviewed English fields from BMSGC26–31 and the final six TESTMSG sections. All 4,375 TESTMSG fields are now covered. Verified speaker and message alignment, substitutions and reversible edits across 8,754 battle fields. No ISO changes.

## Battle characters C23–C25 (offline, 2026-12-16)

Added 786 reviewed English fields from BMSGC23–25 and TESTMSG. Verified message and speaker alignment, name expansion and reversible edits for all 7,182 queued battle fields. No ISO changes.

## Battle characters C21–C22 (offline, 2026-12-16)

Added 524 reviewed English fields across BMSGC21–22 and TESTMSG. Checked original record structure and speaker assignments, variant replies and long names. No ISO changes.

## Battle characters C17–C20 (offline, 2026-12-16)

Added 1,048 reviewed English fields across BMSGC17–20 and TESTMSG. Recovered an omitted sentence in the existing TESTMSG 2587 row and preserved its internal tab. Checked the extracted text against 14,125 Japanese-bearing battle fields and verified 5,872 translated battle fields offline. No ISO changes.

## Battle characters C13–C16 (offline, 2026-12-16)

Added 1,048 reviewed English fields across BMSGC13–16 and the matching TESTMSG records. Kept injury and survival reports distinct and checked all 4,824 battle fields against the original record structure. No ISO changes.

## Battle characters C06–C12 (offline, 2026-12-16)

Added 1,839 reviewed fields from seven character banks and their TESTMSG counterparts. Checked the additional C10 test utterance. Added full-name previews for the Honor Target and traitor substitutions. No ISO changes.

## Battle characters C01–C05 (offline, 2026-12-16)

Queued 1,320 additional English fields for the five character banks and their TESTMSG counterparts. Grouped repeated text fields by message number and checked speaker assignments and source-specific line breaks. Added the 46-character check after sample substitutions. Revised two lines for long names. No ISO changes.

## Battle story scenes and first character bank (offline, 2026-12-16)

Added 513 reviewed English fields across BMSGDB1, BMSGC00 and TESTMSG. Checked message numbers, speakers, tag order, separate test-bank wording, sample substitutions and reversible edits for all 617 queued battle fields. No ISO changes.

## Staff roll and battle reports (offline, 2026-12-16)

Added 257 staff credits and 104 battle reports to the English queue. Kept the two original copyright notices intact. Added a pending candidate inventory by file and kind, credit reading references and checks for cast names, line order, control codes, percentages and exact source recovery. No disc build.

## Terminal screens, story scenes and guest profiles (offline, 2026-12-16)

Reviewed and exported 107 battle, startup, results and story rows plus 420 guest biography rows. Preserved 451 command and label rows. Added rendering and checks for native name lookups, terminal prompts and long story text. The offline queue now holds 45,250 reviewed rows. Of 324 dialogue candidates, 321 are in the credits. No new test image.

## Takeuchi and Torao (offline, 2026-12-16)

Translated and reviewed 183 lines in GT_TAKE_003–025 and 421 in GT_TORAO_003–027. Verified Takeuchi's song against Nozomi's duet and the shared wording of Torao's two battle speeches. The offline queue contains 44,723 reviewed lines with 1,302 dialogue candidates pending. Test image remains 0.1.42.

## Setoguchi, Sora and Sock Hunter (offline, 2026-12-16)

Translated and reviewed 221 lines in GT_SETO_003–022, 350 in GT_SORA_003–025 and 128 in GT_SOX_001. Added a comparison of Sora's shared dialogue and three preview pauses. The offline queue contains 44,119 reviewed lines with 1,906 dialogue candidates pending. Test image remains 0.1.42.

## Classroom invitations, Ryoma and Sato (offline, 2026-12-16)

Reused 125 matching CS114 lines in GT_RENKOU_000. Translated 242 lines in GT_RYOMA_003–024 and 253 in GT_SATO_003–020. Preserved two production notes in GT_SATO_004. Added checks for both classroom speaker lists, the shared CS114 text and the two identical Ryoma scenes. The offline queue now contains 43,420 reviewed lines with 2,605 dialogue candidates pending. Test image remains 0.1.42.

## Nozomi and the Hard-Boiled Penguin (offline, 2026-12-16)

Reviewed 268 lines in GT_NOZOMI_003–031 and 226 in GT_PEN_003–013. Added checks for song consistency and the training results. The queue holds 42,800 reviewed lines with 3,227 dialogue candidates pending. Test image remains 0.1.42.

## Momoka Kudo and Noel Sugawara (offline, 2026-12-16)

Translated and reviewed 261 lines in GT_MOMO_003–020 and 324 in GT_NOEL_003–025. Verified three production notes before Noel's scene 007 and preserved them unchanged. The offline queue contains 42,306 reviewed lines, with 3,721 dialogue candidates remaining. Test image remains 0.1.42.

## Mio Mibuya and townspeople (offline, 2026-12-16)

Translated and reviewed 218 lines in GT_MIBUYA_003–023 and 136 in GT_MOB. Added validation for both name substitutions in GT_MOB. The offline queue now contains 41,721 reviewed lines, with 4,309 dialogue lines pending. Test image remains 0.1.42.

## Ko Kojima and Maho Suzuki (offline, 2026-12-16)

Translated and reviewed 248 lines in GT_KOU_003–026 and 304 in GT_MAHO_003–027. Added both exports to script validation. The offline queue holds 41,367 reviewed rows, with 4,663 dialogue rows pending. Build 0.1.42 remains unchanged.

## Hazuki, guest arrivals and Iwasaki (offline, 2026-12-16)

Reviewed 235 lines from GT_HAZU_003–022, 10 from GT_HIDE and 283 from GT_IWA_003–023. Added coverage and leading slash checks. The offline queue holds 40,815 reviewed rows, with 5,215 dialogue rows pending. Build 0.1.42 remains unchanged.

## Saika Murata and Haruka Yoshida (offline, 2026-12-16)

Reviewed 277 lines from GT_AYA_003–023 and 297 from GT_HARUKA_003–029. Added both exports to coverage and branch checks. The offline queue holds 40,287 reviewed rows, with 5,743 dialogue rows pending. Build 0.1.42 remains unchanged.

## Arisa and Atsushi (offline, 2026-12-16)

Reviewed 265 lines from GT_ARISA_003–024 and 191 from GT_ATUSI_003–022. Extended branch and coverage checks for both exports. Previewed one additional pause. The offline queue holds 39,713 reviewed rows, with 6,317 dialogue rows pending. Build 0.1.42 remains unchanged.

## Gameplay tips and Ami Yokoyama (offline, 2026-12-16)

Reviewed 234 lines across 77 numbered GH_066 entries and 164 lines in GT_AMI_003–023. Added validation for numbered branches and the Look button token. The offline queue holds 39,257 reviewed rows, with 6,773 dialogue rows pending. Build 0.1.42 is unchanged.

## Friendship, attraction and trust (offline, 2026-12-16)

Reviewed and exported 683 lines from GH_051–058 and extended script validation. The offline queue holds 38,859 reviewed rows, with 7,171 dialogue rows pending. Build 0.1.42 remains unchanged.

## Silver Sword through Wounded Lion (offline, 2026-12-16)

Completed the medal conversations with 489 reviewed lines in GH_046–050. Extended coverage and formatting checks. The offline queue holds 38,176 reviewed rows, with 7,854 dialogue rows pending. Build 0.1.42 remains unchanged.

## Commendations and unit awards (offline, 2026-12-16)

Translated and reviewed 522 lines in GH_040–045. Extended validation and previewed one additional pause in GH_042. The offline queue holds 37,687 reviewed rows, with 8,343 dialogue rows pending. Build 0.1.42 remains unchanged.

## First six medal conversations (offline, 2026-12-16)

Translated and reviewed 484 lines from GH_034–039, using the existing English medal labels. Extended validation for the new export. The offline queue holds 37,165 reviewed rows, with 8,865 dialogue rows pending. Build 0.1.42 remains unchanged.

## Friendship, jealousy, health and courage (offline, 2026-12-16)

Translated and reviewed 481 lines from GH_027–033 and extended script validation to cover them. The offline queue holds 36,681 reviewed rows, with 9,349 dialogue rows pending. Build 0.1.42 is unchanged.

## Rejection, discipline, morale and investigations (offline, 2026-12-16)

Reviewed and exported 578 lines across GH_018–026. Added checks for misplaced silent replies and narration markers. The offline queue now contains 36,200 reviewed rows, with 9,830 dialogue rows pending. The latest playable build remains 0.1.42.

## Promotions, holidays and hospital discharge (offline, 2026-12-16)

Translated and reviewed 553 lines in GH_011–017. Added exact coverage checks and verified reversible script edits. The offline queue now holds 35,622 reviewed rows, with 10,408 dialogue rows pending. The latest playable image remains 0.1.42.

## Conversations about the war (offline, 2026-12-16)

- Added 414 war situation lines in GH_006 through GH_010 and 756 repeated placeholder rows across GH_001 through GH_063. The offline queue has 35,069 entries, with 10,961 dialogue candidates remaining.
- Verified all 63 plain text files by rebuilding and undoing their edits. CS901 and CS903 remain pending. No disc changes.

## Break-in, surveillance and bereavement (offline, 2026-12-16)

- Reviewed 664 reaction rows and 35 location fields. Checked all 34 location substitutions and corrected two lines for character count. The queue holds 33,899 entries with 12,131 pending dialogue rows.
- Added two preview pauses for CS156 and CS304. No new ISO.

## Asking for directions (offline, 2026-12-16)

- Reviewed 311 remaining CS156 entries and validated relocation with 91 existing replies. The queue holds 33,200 entries. 12,795 dialogue rows remain. No ISO changes.

## Walking home and restaurant scenes (offline, 2026-12-16)

- Completed the 742 remaining dialogue rows in CS131 through CS135 plus 14 menu fields. The offline English queue now holds 32,889 entries. There are 13,106 pending dialogue rows.
- Checked both conversation roles, the invitation suffix, all five cuisines and the combined files with existing translations. No new waits or disc changes.

## Television dialogue, menus and four serials (offline, 2026-12-16)

- Reviewed all 3,510 CS130 dialogue rows and 12 compiled menu fields. This brings the offline English queue to 32,133 entries, with 13,848 dialogue rows pending.
- Added a television glossary and checks for 18 episodes, 435 pages, six channel choices, the title suffix and both special prompts. Kept 24 calls to sections absent from CS130 unchanged for investigation.
- No disc changes. The latest playable build remains 0.1.42.

## Gossip, mediation, romance and Sunday plans (offline, 2026-12-16)

- Added 2,017 reviewed dialogue rows and six venue substitutions. All remaining dialogue through CS082 is now accounted for. The English queue has 28,611 entries and 17,358 dialogue rows remain.
- Corrected two partner tokens in CS079 after checking program 46. Kept the broken literal in CS075 out of the displayed line. Added a proposed pause for Scipio's Sunday invitation and checked the 19,592-line preview. No ISO or release changes.

## Social reactions, training, jealousy and item messages (offline, 2026-12-16)

- Reviewed 2,689 more dialogue-table entries and 37 compiled labels. Two additional cookie-making records are speaker headers and stay unchanged. The offline queue reached 26,588 entries, with 19,375 dialogue rows pending.
- Preserved the original jealousy flag while translating both displays that share it. Added checks for the rumor source, topic substitutions, training choices, item effects and the two jealousy menus. Checked 17,575 dialogue lines on 9,402 preview pages. The last test image remains 0.1.42.

## Crushes, complaints, pranks, praise and training (2026-12-16)

- Reviewed another 2,056 dialogue rows across CS002, CS007, CS009, CS012 and CS013. The offline queue contains 23,862 entries, with 22,066 dialogue rows pending.
- Checked 22 substitutions against five compiled event programs and added all five scenes to the three-line page preview. No new waits required for these scenes. No new test image or release.

## War Log command, suspicion and endings (2026-12-16)

- Reviewed 2,706 dialogue rows and 33 choice strings in six offline exports. The queue has 21,806 reviewed entries. The first of 24,122 remaining dialogue rows is in CS002.
- Checked relocated text, choice order, item names and timed objectives. Added 12 proposed waits to the three-line preview. Recorded two original reward discrepancies for later testing. The 0.1.42 image is unchanged.

## Lovers' quarrel and page review (2026-12-16)

- Reviewed 442 CS011 dialogue rows and repaired a missing partner-name marker after checking the event program. The offline queue now has 19,067 entries with 26,828 dialogue rows pending.
- Added 104 proposed page breaks for 103 long blocks. The offline preview checks all 10,131 rows in five script exports, including name expansion at the proposed breaks. No emulator run, new ISO or release.

## Reputation and Little God events (2026-12-16)

- Added 2,054 dialogue rows, 12 menu strings and 18 display aliases. The reviewed queue reached 18,625 entries with 27,270 dialogue rows pending.
- Standardized the Washtub Demon joke against the tested script and added [War Log terms](work/glossary/war-log.json). Fixed two stale speaker fields in the SC2 variant and modeled four speaker assignments and a duplicate event label offline.
- Matched the second divine punishment outcome to the Max Stamina change. Retained a disputed cash and Energy message for testing. No new ISO or release.

## War Log recovery and showdown (2026-12-16)

- Reviewed 2,732 more dialogue rows and 18 menu strings. The queue reached 16,541 reviewed entries with 29,324 dialogue rows pending.
- Traced the classroom speech calls and corrected the two names in each of six previously flagged animal lines. Fixed three other stale name references. Restricted those corrections to the original bytes at the nine documented IDs.
- Made the English training result match the event data for Max Stamina, Athletics and Morale. Checked all six menus, the three destinations and four reward tables offline. No ISO or release change.

## Classroom challenge script pass (2026-12-16)

- Added 2,451 reviewed classroom dialogue rows across 19 files and a three-string choice menu. Checked the separate challenges, rematches, location clues and false leads against their scene branches.
- Verified the parallel passages and expanded place and name fields offline. Six animal lines still use unassigned name codes from the original scene files. Recorded their IDs for integration review.
- The English queue now contains 13,791 entries. Another 32,056 dialogue rows remain. No change to the 0.1.42 disc image.

## War Log script pass (2026-12-16)

- Added 2,452 English dialogue rows in 48 story files, five sets of choices and 11 objective substitutions. This brings the offline queue to 11,337 entries, with 34,507 dialogue rows still pending.
- Verified all 58 edited members with a reversible offline rewrite. Tested separate English display labels for four destinations without changing their movement keys. The tested ISO remains 0.1.42.

## Script pass after 0.1.42 (2026-12-16)

- Added 3,840 reviewed dialogue rows for the love triangle, flirting, awkward conversations, sarcasm, apologies, insults and startled replies. Added 12 menu strings and 40 topic labels.
- Translated 4,967 forms of address. Preserved 75 standalone player fields, one developer note, one blank and two dashes. Added the [address glossary](work/glossary/address.json).
- Added an [offline check](tools/script_pass.py) and a [progress report](docs/script-progress.json) for reviewed English waiting for integration. The 8,859 entries are separate from the 85,673 entries in the last tested ISO. No new disc image or release.

## 0.1.42 (2026-12-16)

- Added 1,106 entries for rumors, talking animals, group help and commendations and three display labels. The local build applies 85,673 entries and defers 70 keys. The remaining 99,635 candidates have machine suggestions only, including 40,799 dialogue rows.
- Corrected four gift references, added 42 wraps and 19 waits and tested 59 item positions against 979 possible labels. Verified 84,696 text and script rows in 521 members and audited all 11,259 archive members.
- Cold-booted in muted PCSX2, matched both opening members in memory and added nine previews for 236 indexed screenshots. Random item language and the group-help trigger need normal-play checks. Hardware is untested.
- Decoded the xdelta and matched the full ISO hash. Kept the current ISO and patches 0.1.33 through 0.1.42. No release was published.
- ISO SHA-256 `799d1ab36cbb0d383589917d3250480554547c29a8273f8a67cc0244716a9cf0`
- xdelta SHA-256 `68bce9ed2ca4cd0977033b03fd643bbde407e61a394cf0a660bee13222a3d561`

## 0.1.41 (2026-12-16)

- Added 1,247 entries for work, encouragement, health, crushes, preferences and personal opinions. Added 42 answer strings. The local build applies 84,564 entries and defers 70 keys. The remaining 100,744 candidates have machine suggestions only, including 41,905 dialogue rows.
- Verified all nine friendship ratings, 32 preferences and the second-person answer. Verified 83,587 text and script rows in 519 members and audited all 11,259 archive members.
- Cold-booted in muted PCSX2, matched both opening members in memory and added seven previews for 227 indexed screenshots. The previews supply names and do not run the full relationship or condition calculations. Normal play and hardware checks remain.
- Decoded the xdelta and matched the full ISO hash. Kept the current ISO and patches 0.1.32 through 0.1.41. No release was published.
- ISO SHA-256 `9df5646cbb6f16ee2b5d89c86490bdae8fa1bcfc9f3d2d5996ab8ef960efbd7a`
- xdelta SHA-256 `ffbf345979e43949e63d57dfb2de5861464e80bec3e0cb4725799c11f90e33a5`

## 0.1.40 (2026-12-16)

- Added 1,603 entries for fights, wagers, refusals and results. The local build applies 83,275 entries and defers 70 keys. The remaining 102,033 candidates have machine suggestions only, including 43,152 dialogue rows.
- Added 13 line wraps and two page breaks. Verified both challenge programs and all 116 item positions against the limits of 978 Japanese and English labels. Verified 82,298 text and script rows in 519 members and audited all 11,259 archive members.
- Cold-booted in muted PCSX2, matched both opening members in memory and added seven previews for 220 indexed screenshots. Four animal names, two counteroffers and the breakup text need normal-play checks. Hardware is untested.
- Decoded the xdelta and matched the full ISO hash. Kept the current ISO and patches 0.1.31 through 0.1.40. No release was published.
- ISO SHA-256 `4ed71d4b2ff3aba09244d4c4259d8a2efaa5670cb66923a2355592ab4c1ad224`
- xdelta SHA-256 `fe210f3c7b76237a4412baec398abcc204b0b6aaa057947820c88c993ed0baba`

## 0.1.39 (2026-12-16)

- Added 1,250 lines of dialogue across five scripts and four classroom menu labels. The local build applies 81,672 entries and defers 70 keys. The remaining 103,636 candidates have machine suggestions only, including 44,755 dialogue rows.
- Added five lunch aliases to the existing display table without changing inventory keys. Tested all 489 item labels, 42 profile and speaker aliases and the lunch substitutions in a MIPS emulator. Verified 80,695 text and script rows in 517 members and audited all 11,259 archive members.
- Cold-booted in muted PCSX2, matched both opening members in memory and added seven layout previews for 213 indexed screenshots. The classroom greeting and maintenance name need normal-play checks. Hardware is untested.
- Decoded the xdelta and matched the full ISO hash. Kept the current ISO and patches 0.1.30 through 0.1.39. No release was published.
- ISO SHA-256 `48532349d8fa70b9bf1fac49e0ebb38263ae04cf142e213df0824f4d92651ffb`
- xdelta SHA-256 `8535f756b64e7f6f74e20b0e340a9e9a0591e7e71980d9fff1d1dd0e5a6635df`

## 0.1.38 (2026-12-16)

- Added 787 dialogue entries for gifts, trades and item requests and seven menu labels. The local build applies 80,418 entries and defers 70 keys. The remaining 104,890 candidates have machine suggestions only, including 46,005 dialogue rows.
- Restored one gift marker, wrapped 17 entries and added six page breaks. Checked 241 item positions against the length and width limits of 978 Japanese and English labels. Verified 79,441 text and script rows in 514 members and audited all 11,259 archive members.
- Cold-booted in muted PCSX2. Verified the opening members in memory and added six previews for 206 indexed screenshots. Actual inventory transfers, normal conversation timing and PS2 hardware remain untested.
- Decoded the xdelta and matched the full ISO hash. Kept the current ISO and patches 0.1.29 through 0.1.38. No release was published.
- ISO SHA-256 `4c7ebe1ba933d855a41bf30fc94239feebf1f340c548ebe49051f63603a63fc9`
- xdelta SHA-256 `efc03bc499a5592d6caf00c3b839125dba7cb848e7248017bd9825835936e49c`

## 0.1.37 (2026-12-16)

- Added 3,671 dialogue entries for partner activities and debt repayments and 58 compiled menu entries. The local build applies 79,624 entries and defers 70 keys. The remaining 105,684 candidates have machine suggestions only, including 46,792 dialogue rows.
- Preserved all 247 internal stat and skill lookups in the two partner menus. The skill result may still display a Japanese key. Check the animal name in CS084 and both directions of repayment in normal play.
- Verified 78,647 text and script rows in 514 members and audited all 11,259 archive members. Cold-booted in muted PCSX2, matched two opening members in memory and added eight layout previews for 200 indexed screenshots. Hardware remains untested.
- Decoded the xdelta and matched the full ISO hash. Kept the current ISO and patches 0.1.28 through 0.1.37. No release was published.
- ISO SHA-256 `205a165fba771d37c02394e69eaf86061756bc3c18e64102474db42ecfc982d1`
- xdelta SHA-256 `a7ae7aa3b272fed82b83907a3112b1793ff1a1a6182495aa96c54e3c5ab150c1`

## 0.1.36 (2026-12-16)

- Added 1,950 dialogue entries across 12 scripts, 38 compiled entries and 12 glossary categories. The local build now applies 75,895 entries and defers 70 keys. The remaining 109,413 candidates have machine suggestions only, including 50,463 dialogue rows.
- Repaired three original substitution markers in CS069 and CS107. Checked both loan paths, 660 category substitutions and 27 training choices. Skill and stat selection keys remain Japanese. Verified 74,918 text and script rows in 513 members and audited all 11,259 archive members.
- Cold-booted in muted PCSX2. Added three preview cases and eight reference images for 192 indexed screenshots. The normal routes, balance changes and hardware remain untested.
- Decoded the xdelta and matched the full ISO hash. Kept the current ISO and patches 0.1.27 through 0.1.36. No release was published.
- ISO SHA-256 `b8d971c82ce8954d0796a724a117c2fa20cdf246373eb9581e8284f21df5fed0`
- xdelta SHA-256 `41fe015127f63d1d4ba42089c58addf0fd320e8f915149204bfba18fb1558178`

## 0.1.35 (2026-12-16)

- Added 2,465 dialogue entries in CS005, CS039, CS056 and CS070 and two destination phrases. Added Wakamiya to the guest glossary. The build applies 73,907 entries and defers 70 keys. 111,401 candidates have only machine suggestions, including 52,413 dialogue rows.
- Preserved the roof and gym lookup keys. Added actor and location checks. Four source lines still have unresolved name assignments. Verified 72,930 text and script entries in 511 members and audited all 11,259 archive members.
- Cold-booted in muted PCSX2. Added three dialogue previews and six screenshots for 184 indexed references. The event routes and original hardware remain untested.
- Verified a full decode against the ISO. Retained the current ISO and patches 0.1.26 through 0.1.35. No release was published.
- ISO SHA-256 `d9f9caf883a7f13701657aacd89c28768f194da75d6d8cbfca95591dceaf2b11`
- xdelta SHA-256 `6dba09fa1bd891a6d7e9faf1eabe5ecdb2b2550075ce911f05bc161229161180`

## 0.1.34 (2026-12-16)

- Added 3,166 dialogue entries covering CS042, CS043, CS044 and CS100 plus 201 compiled entries. The local build applies 71,440 entries and holds back 70 keys. 113,868 candidates have only machine suggestions, including 54,878 classified as dialogue.
- Restored the missing topic marker in Araki's small talk. Checked 1,140 topic substitutions, 742 meeting-date combinations and both sets of party choices. Retained the scheduling and backdrop keys. Verified 70,463 text and script rows in 509 members and audited all 11,259 archive entries.
- Cold-booted in muted PCSX2. Added three preview cases and seven reference images for 178 indexed screenshots. The previews test layout. Normal play, imported names and physical PS2 checks remain open.
- Verified the xdelta by decoding it and comparing the full ISO hash. Kept the current ISO and patches 0.1.25 through 0.1.34. No release was published.
- ISO SHA-256 `3c8518b08f03dff5a00f80499f73c4b118928f8026b230b2878e32138807ed0b`
- xdelta SHA-256 `1a06e4a57c28b1ae170416d93f7b51a35e441cea376aed0183d1ec44b4a3c6e0`

## 0.1.33 (2026-12-16)

- Added 4,289 English entries covering the 12 date venues, farewells, missed appointments and two compiled display strings. The build applies 68,073 entries and leaves 70 keys unchanged. Of the 117,235 candidates with machine suggestions only, 58,044 are classified as dialogue.
- Preserved the Japanese scheduling key and checked 513 destination substitutions. Updated the glossary and checked 67,096 text and script rows in 508 members. The full audit checked 11,259 archive entries.
- Cold-booted War Log in muted PCSX2. Added three disposable preview cases and seven reference screenshots for an index of 171. Date events in normal play, imported names and physical PS2 compatibility still need testing.
- Decoded the xdelta and verified the ISO hash. Kept the current ISO and patches 0.1.24 through 0.1.33. No release was published.
- ISO SHA-256 `145acee16f886cb40b05f9abc92a8a7c48a23848daa60415cdf7ccdcebc085fc`
- xdelta SHA-256 `8440d8a939259b1715d9121fea7926dd3fd1e9c22e9c6d3a1b53ca9ce710903a`

## 0.1.32 (2026-12-16)

- Added 4,748 entries covering all extracted dialogue in CS045 and CS117, plus 46 compiled entries for choices and messages. The build applies 63,784 entries and holds back 70 keys. Of the 121,524 candidates with machine suggestions only, 62,331 are classified as dialogue.
- Extended the glossary and destination width checks. Verified 24 venue substitutions, kept 22 Japanese background lookups intact and checked 62,807 text and script rows across 506 members. The full audit checked 11,259 archive entries.
- Cold-booted War Log in muted PCSX2. Added two disposable test cases and four reference screenshots for an index of 164. The date conversations, ordinary play through the outing events and physical PS2 tests remain open.
- Decoded the xdelta and verified the ISO hash. Kept the current ISO and patches 0.1.23 through 0.1.32. No release was published.
- ISO SHA-256 `489f6d8f195257c7ee0e3e9d8230a083f003c312036d076a22fedf42fd4430ed`
- xdelta SHA-256 `0c1e9829349fe14607657ef62ce1e804cd9d588086f55ce133d4143b3f75078e`

## 0.1.31 (2026-12-16)

- Added 11,645 dialogue entries for bowling, karaoke and party games and 78 menu entries. All 13,031 extracted dialogue entries in CS136TXT through CS141TXT now have English text. The build applies 58,990 entries and defers 70 keys. Another 126,318 candidates have machine suggestions only.
- Added outing terms, protected the karaoke background and place keys, and verified the compiled genre and numbered player choices. Checked 58,013 text and script rows in 504 members and audited all 11,259 archive entries. Kept the existing disc allocations.
- Cold-booted War Log in muted PCSX2. Added two dialogue preview cases and five reference screenshots, bringing the index to 160. Live venue events and physical PS2 behavior remain unverified.
- Decoded the patch and matched the ISO. Kept the latest ISO and patches 0.1.22 through 0.1.31 locally. No release was published.
- ISO SHA-256 `05df69b4b4fe15809fe676829bdbf3728ac65df78b178475a235c46e5ac87557`
- xdelta SHA-256 `ae8e3c54ce56fce9d912c29a022d8edc8e4c6377e9e373cfa0fc052329e2d29e`

## 0.1.30 (2026-12-16)

- Added 6,127 dialogue rows in 69 sections and the Superior Officer nameplate at three references. The local build applies 47,267 entries including 504 display aliases. It holds 70 keys back. Another 138,041 extracted candidates have machine suggestions only.
- Kept original archive allocations and cast keys. Verified 46,290 text and script rows in 504 members and audited all 11,259 archive entries. Tested 42 profile and speaker names and 489 item labels with the CPU checks.
- Verified the opening and officer portrait from a cold boot in muted PCSX2. Extended the dialogue preview tool and checked nine rows in test states. Indexed five more screenshots for a total of 155. The actual response triggers and physical PS2 remain untested.
- Verified the decoded patch against the ISO. Kept the latest image and patches 0.1.21 through 0.1.30. No release was published.
- ISO SHA-256 `7b10484e414e423cecea6681f487616cdaabe1f392e48e2b51af2e91b213091e`
- xdelta SHA-256 `df66ed6cc4fd967185359db808b9bde0ea96dae4c3090b1d28a28d4eee60973a`

## 0.1.29 (2026-12-16)

- Added 8,141 reaction rows in 69 sections across 40 files, including repeated replies and character-specific alternatives. The build now applies 41,137 entries and holds 70 keys back. The remaining 144,171 candidates include game data and duplicate text.
- Kept the existing disc allocations. Removed 4,829 actor annotations while retaining their comment markers, line endings and actor IDs. Restored them in the validator and checked all 40,163 translated script and data rows in 486 members. Audited all 11,259 archive members.
- Booted War Log in muted PCSX2. Previewed seven lines on four pages in two isolated states. Corrected a preview capacity error and the War Log tour screenshot IDs. Indexed five screens for 150 total. See [review](docs/review.md) and [test instructions](docs/debug_tools.md). Physical hardware and the full dialogue routes remain untested.
- Verified the decoded image. ISO SHA-256 `f314bf13acbf56d8c1afbf6e213a3ecc23ec66c5a4537f226e2597cd45ea1053`. Patch SHA-256 `02e294fcbf494d324c92b235cfc58fbb78bcca9e176a2e1c8cb00dfc984e4c6d`.

## 0.1.28 (2026-12-16)

- Translated 58 more Objective headings and checked all 80 in the rebuilt scripts. Added short names in dialogue and full names in menu prompts for 22 cast members. Preserved the script variables. Applied 32,996 entries and deferred 70.
- Tested the tour, Arisa’s introduction, First Impression answers and inventory on a fresh War Log in muted PCSX2. Added a saved-state check for both versions of the menu text. Indexed four screens for 145 total.
- Audited 11,259 archive members and checked 32,022 rows in 446 members. Two new EE calls reuse the existing display area. Temporary string growth and hardware behavior still require testing. See [technical notes](docs/translation.md).
- Verified the xdelta by decoding it. ISO SHA-256 `c14ebfabc6d4043a6c2a64ea767b0b9effaddc2405c51ce79a479c5d6de5afc5`. Patch SHA-256 `bed1cd979603f81a826ceed51ffde00ab446b6fd1e858d443c7e39565ccd57f7`.

## 0.1.27 (2026-12-16)

- Added English display text for all 489 inventory titles in Status plus 12 profile fields. Reused 22 character names for speakers and profiles, expanded the rank glossary to seven entries and kept the original lookup strings. The build applies 32,938 entries including 501 display aliases. The 70 title keys remain deferred.
- Added MIPS source, instruction checks, offline menu validation and a disposable inventory preview. Verified all 11,259 archive members and 31,964 script and data rows. Indexed seven new screens for 141 total.
- Cold-booted Ami’s War Log in muted PCSX2. Checked Sora and Maho’s dialogue, the profile, both starting items and all 489 resident records. A separate test state verified the widest label and a two-line description. The First Impression name, title selection and some objective headings remain in Japanese.
- Reused 6,640 blank bytes below the built-in glyphs. Physical PS2 compatibility is unconfirmed. See [build details](docs/translation.md) and [review](docs/review.md) for risks and the 29 provisional item names.
- Verified the decoded image against the ISO. ISO SHA-256 `d4b0dec2b6ec995794e7102d72acfb9bc6c9abd1373abd1e23dc2cc91f4bb480`. Patch SHA-256 `49f41296374be1cee555b80aca291b318a7324d878d745c7ffb2d19cf801b0f9`.

## 0.1.26 (2026-12-16)

- Translated 672 trait labels, 489 inventory descriptions and 312 use messages. Updated 22 EE trait comparisons and 22 item prerequisites in sync. The build applies 32,437 entries and defers 70. Added the Total Defeated label for 256 regions on 31 sheets.
- Added 35 glossary terms, 489 proposed item names with widths and 29 review flags, and an offline checker for parsed inventory and trait records. The underlying item names remain in Japanese.
- Verified 11,259 archive members, 31,964 text and data rows across 391 members and a full xdelta decode. Played Ami’s War Log through Ueda’s introduction in muted PCSX2. Verified the loaded records twice. Indexed four more screenshots for 134 total.
- Reused the original disc allocations. Six instruction operands change inside the EE trait checks and two decoded files grow. Physical PS2 compatibility and live tests for all trait effects remain open. See [review](docs/review.md) and [build details](docs/translation.md).
- ISO SHA-256 `944c6332012a19ff5ff40a4d5371a96830fa710870ae455561f93416c2b360cc`. Patch SHA-256 `8963ccc18b2685c108c336b3ed562d20f9ede46dc1b255281d625e587b11796b`.

## 0.1.25 (2026-12-16)

- Added 224 reviewed status, daily report and hangar fields and 33 glossary terms. Applied 30,920 entries with 70 deferred. The separate UI font renderer typesets 255 regions on 30 TIM2 sheets, including duplicate legends, the clock, weekday, HUD and status tabs.
- Verified 11,259 archive members, 30,469 script and data fields in 389 members and all 30 changed label sheets. Checked unchanged palettes, headers and pixels outside the label rectangles. Removed the bodies of 28 commented examples from the two help files in the build.
- Cold booted Ami's route in muted PCSX2. Checked nine help panels, all five status tabs, field HUD and prompts. Verified 71 loaded help pairs. Added 18 indexed screens for 130 total. Dynamic names, inventory text, trait values, medal count and other Japanese remain. Live hangar, daily report, battle and hardware tests remain open.
- Verified xdelta decode against ISO SHA-256 `14c790fb978fd3cf2404e9759644d808917ffbdc984c7a984288902556030fa8`. Patch SHA-256 `4dc6b2e9229fb81a2a08bfe6b24108afe1518bdad310990602ce1de3e4c8c2b9`. Kept only the current ISO and patches 0.1.16 through 0.1.25. No release.

## 0.1.24 (2026-12-16)

- Indexed 742 sprite elements and nine text fields for Daily Reports and Status in a separate layout tool. The two screens share 20 texture files. This analysis does not change the disc.
- Added 1,646 combat guide rows, 56 program labels, 125 battle labels and the Map Guide heading. Added 24 glossary entries. The build applies 30,696 reviewed entries and defers 70 keys.
- Checked all 11,259 archive members, 30,245 text and script rows, 122 guide calls, fixed battle slots and surrounding bytes. Removed 137 developer comment bodies in the built guide to fit the original allocation.
- Booted Ami's route in muted PCSX2. Tested the hangar, simulator console, radar lesson and Options. Verified the complete combat guide in memory. Added 16 screen references for 112 total. Mission UI and physical hardware remain untested. Japanese names, HUD and other content remain.
- Verified xdelta decode against ISO SHA-256 `c29e60ceb074c34465718a7a92fa847115aff0076ecfdb2b2732b6710a883a88`. Patch SHA-256 `a1e1f976e7c58359de2e4163168cc9dd2e0d0ecd3a40265cf82699729930e338`. Retained only the newest ISO and patches 0.1.15 through 0.1.24. No release.

## 0.1.23 (2026-12-16)

- Added 1,284 school rows, 1,121 training rows and 92 menu labels. The build applies 28,868 entries and defers 70 keys. Added 16 guest records and guide terms. School roster lists show given names using the game's existing data field.
- Checked all 11,259 archive members, 28,543 text and script rows and 81 guide targets. Kept the existing file allocations. The school text drops 152 comment bodies only. Both decoded guides matched emulator memory.
- Added a left-stick test for separate PCSX2 states. Booted to Ami's route and tested the Meeting Room TV, roster lists and sample training lessons. Added 22 annotated screen references for 96 total. Names, HUD text and other Japanese remain. No physical hardware test.
- Verified the full patch decode against ISO SHA-256 `798f3c46cde6010ba68e97df423197088522734f97f1615cd345db3d0c1f5f83`. Patch SHA-256 `baa25f6be970f76c21b2d9d2767330e3d2cbe75f8d6373815d8aafb6f57b2881`. Kept the latest ISO and patches 0.1.14 through 0.1.23. No release.

## 0.1.22 (2026-12-16)

- Fixed seven overlong lines in character journals. Added a check for the 46-character limit across 190 lines. Only GT_ENDDING.TXT changed from 0.1.21. Applied entries remain at 26,371.
- Verified all 11,259 archive members and 26,046 text and script rows. A new game reached Ami's biography. PCSX2 displayed all seven corrected passages, an eleven-line page and three ordinary narration boxes via a separate preview image. Added 13 annotated screen references for 74 total. The ending unlocks and real hardware remain untested.
- Verified a full xdelta decode against ISO SHA-256 `91b9809684d77e7c5dc60e2abd4f8a176adb038a3cfb61e1d031ebe35f5186e4`. Patch SHA-256 `f43c636ecc858703022370dbcb69a4d8a531e9bfcacf24fb740d519caea45344`. Kept the newest ISO and patches 0.1.13 through 0.1.22. No release.

## 0.1.21 (2026-12-16)

- Added 2,228 entries across group invitations, Noguchi's events, character endings and the associated prompts. The build applies 26,371 entries, with 70 keys withheld and 158,937 candidates still at the machine draft stage. Added glossary entries for Mai Shibamura and Tadataka Zengyo.
- Verified 11,259 members, including the 387 rebuilt members, and compared 26,046 text and script rows in 381 members. Verified the three compiled invitations, the outing destinations and 25 ending menus. The executable CRC remains 59F318B8.
- A new game reached the first briefing. A separate diagnostic image exposed mid-word breaks in two journal pages. Use the next build for ending tests. Added two screen references for 61 total. No physical console test or release.
- Verified a full xdelta decode against ISO SHA-256 `5dc13a22a71444242ef3596ca305942f8fef528328302235d37b79bd18b183ed`. Patch SHA-256 `96c48965ec702d1f59f5b60413dbd0468edb6ab0648b1d8f9a9e635616e47062`. Retained patches 0.1.12 through 0.1.21.

## 0.1.20 (2026-12-16)

- Added 299 lines from Sara's events, 22 related menu entries and 66 shop texts. The build applies 24,143 entries. The coverage report records 70 deferred keys and 161,165 machine-only candidates.
- Verified 11,259 members, 23,818 text and script rows in 351 members, 52 shop references and the original sector allocations of all 357 changed members. Added tools/shops.py and tools/replay_shops.py. Game CRC 59F318B8.
- Checked the shop tables after a cold boot and replayed Ueda's lunch from a separate adapted state. Cancel and confirm worked and the curry gave +35 to both stats. Added five screen references for 59 total. Sara's events, other shops, existing saves and real hardware remain untested in this build.
- Verified a full xdelta decode against ISO SHA-256 `6394638a82b5b8cf94505bfe990c2843fbb788a04ec2321e3cae76c224a99df8`. Patch SHA-256 `8bb94318954d285a506c384ac3d36dab9d7b2b029d6105e9eb8a3e9b23db0342`. Kept only the newest ISO and the ten patches from 0.1.11 through 0.1.20. No release.

## 0.1.19 (2026-12-16)

- Tested Ami's invitation to Ueda through ordering curry and receiving the lunch results in PCSX2. Added eight screenshots for 54 verified references. The direct order screens, speaker names and several HUD labels are still Japanese.
- Added --built to tools/locate_line.py to match relocated English dialogue against emulator memory, distinguishing shared text from complete file matches.
- Added 3,967 reviewed entries for everyday conversation, group and individual lunches, dinner invitations, the restaurant and meal menus. The test ISO applies 23,756 entries. The builder still defers 70 name and automatic selection keys.
- Verified all 11,259 archive members, 23,497 script and text entries in 324 members and both compiled meal programs. The 330 modified members retain their disc allocations. The built copy omits 1,008 actor annotations to fit the two lunch files. The checker restores them for byte comparisons. Real PS2 memory limits and compatibility with existing saves remain untested.
- Verified the decoded patch against ISO SHA-256 `1a6888b271afb5ec0560492ed850e800e73c3e874cc3a2bc5fbf0bd3af3eeee2`. Xdelta SHA-256 `f3ec97b3e605a6211ef6bb409817e82232ab2aa233bb4ae069b761da4f0352e9`. Retained one image and ten patches starting at 0.1.10. No public release.

## 0.1.18 (2026-12-16)

- Added 1,670 reviewed entries, including 485 command labels, the Commands heading, 22 characters' introductions and comments, five choice menus, and conversation variants. Expanded the glossary and added a runtime command checker. The build applies 19,789 entries and defers 70 keys.
- Verified all 11,259 archive members, 19,530 text and script entries in 314 members, and 46 indexed screenshots. All 320 modified members fit the original allocations. Decoded script growth, special commands and older saves need further tests on hardware.
- In muted PCSX2, verified all 480 regular commands in memory, nine quests and 126 locations. Tested declining an individual lunch invitation and choosing Chat and lessons. The group invitation, cafeteria ordering screen and a separate variant of Mr. Kojima's conversation remain Japanese.
- The patch tool now stages output until decode verification succeeds. ISO SHA-256 `d3631657c5cfe62a987914b98ee66707e555376be344d9ad6def0ca68ec012e9`. Xdelta SHA-256 `637362e016f247387645ec0a0db6cabd04da92daed7301ea308cb59ebdae45e8`. Retained one image and ten patches starting at 0.1.9. No public release.

## 0.1.17

- Added 1,731 reviewed entries for everyday conversations. These cover two chat scripts, 20 topics and their menus, training compliments, thoughts of home, spontaneous actions and pickup prompts. Added Shimashima and the topic list to the glossary. The build applies 18,119 entries and defers 70 name and automatic selection keys.
- Checked four topic lists and their runtime substitutions, all 138,151 tokens and 41,315 references in the conversation bank, and the pickup prompt using a 15-glyph item name. All 254 modified members fit their existing disc allocations. Decoded script growth and topic history in older saves still need hardware testing.
- A muted cold boot in PCSX2 reached Ami's first lunch and Momoka's introduction. Tested the weather topic through Momoka's reply and relationship changes. Verified the mission message, nine titles, 18 conditions, 27 hint IDs and 126 locations. The character-specific introduction, outer command list, name labels and HUD still contain Japanese. Verified 11,259 members, 17,861 text and script entries in 248 members and 41 indexed screenshots.
- The decoded patch matches ISO SHA-256 `9e3c9c8ae87bad02f84e8cd71e5a3f4b5b062c3fa46f888f6f8901877d281f81`. The xdelta SHA-256 is `0db754b7cac5141fa9178da896ebf4b7da2d6267b5316b64d2cc0441a5992489`. Kept one image and ten patches beginning at 0.1.8. No public release.

## 0.1.16

- Added 1,886 reviewed entries in the Myth introductions, choices, memories, revelations and endings. The build applies 16,388 entries and holds back 70 name and automatic selection keys. Added nine guest records, nine Myth terms and five names from memories.
- Avoid 0.1.15 for Myth runs. The endings use quest titles as jump labels. Kept the native labels, inserted 11 English aliases and encoded internal spaces as the blank glyph 0x60. In muted PCSX2 an isolated jump with ordinary spaces opened the wrong passage. The corrected jump reached the Genju ending. Natural quest resolution and old saves still need testing.
- A cold boot reached Ami's introduction. Verified all nine titles, 18 condition strings, 27 hint IDs, the mission completion message and 126 location labels in memory. Verified 11,259 archive members, 16,130 text and script entries in 239 members and 36 indexed screenshots. All 245 modified members fit their original allocations. Check expanded names, decoded buffers and script parsing on hardware.
- The decoded patch matches ISO SHA-256 `e0576083b16516fc437c86d6b809f54bb677b2967bd331c746dadecf9a203818`. The xdelta SHA-256 is `c9519bca4ce797a829598d39c3af13d37d750ad294b99c75374e384099989ce5`. Kept one image and ten patches beginning at 0.1.7. No public release.

## 0.1.15

- Added 4,154 reviewed entries for Christmas Eve, New Year's Day, Valentine's Day, four Myth introductions to informants, 14 information routes, 21 hint files, nine mission titles and the completion message. Added 23 glossary entries. The build applies 14,502 entries and defers 70 name and selection keys.
- Added holiday display names, destination phrases and gift choices. Checked the original movement, character and item keys, mission conditions, time limits and expanded widths. All 197 modified archive members fit in place. The new holiday script variables and loops, imported names, old saves and decoded memory usage still need testing on hardware.
- Added a read-only quest checker. Started Ami's War Log in muted PCSX2 and reached the morning greeting. Confirmed 126 location labels, nine quest records, 18 condition strings, 27 hint IDs and the completion message in memory. The holidays and Myth branches still need playtesting. Japanese remains in the HUD, button legends, speaker labels and many scripts.
- Verified 11,259 archive members, 14,244 text and script entries in 191 members and 36 indexed screenshots. The decoded patch matches ISO SHA-256 `34a8979d9fc2cb202edfd38f6719177e2250bc2ecd228624d2c78068a38fce5f`. Kept one image and ten patches beginning at 0.1.6. No public release.

## 0.1.14

- Applied 1,789 new English entries. These cover campus interactions, TV schedules, the classroom puzzle, Sock Hunter, activity menus, both exam days, exam results and three winter events. Added four guest records and ten terms to the glossary.
- Separated visible lunch and destination choices from item and movement keys. Added checks for the classroom puzzle, exam subjects, grading tables and expanded text widths. The 138 changed archive members fit their original sector allocations. Decoded memory use and long dynamic strings still need hardware testing.
- Started Ami's War Log in muted PCSX2. Confirmed the Homeroom and Map headings, the four-period class route, results, lunch hint and 126 parsed location labels. Indexed two additional captures. The exams and seasonal branches still need live checks. The HUD, speaker tags and button legends still show Japanese.
- Verified 10,348 applied entries, 11,259 archive members and 36 screenshots. Decoding the patch reproduced ISO SHA-256 `123c8d2f1596deda9257f09aa31ba18199f7e1aba6f77fca97a65958ad0c79a4`. Kept one image and ten patches beginning at 0.1.5. No public release.

## 0.1.13

- Fixed spacing in 84 background labels and 72 sign texts by reserving the grave accent as a blank cell in both English fonts. Ordinary spaces remain in the reviewed files. The game reads each encoded label as one field. A literal grave accent would now display as a space.
- Added a read-only check for the parsed location records. Compared two cold boots in muted PCSX2. All 126 translated background labels matched in both new checkpoints. Confirmed the calendar, Main Entrance, 1F Hall, four-period class results and all 27 map destinations. Indexed six screenshots. The map heading, homeroom title, clock, stat HUD, speaker names and button prompts still have Japanese text.
- Verified 8,559 applied entries, all 11,259 archive members, 34 indexed screenshots and reconstructed ISO SHA-256 `5a09ddf933e2238af2443f599f51c5526cb708f64b14dad29721fec21eb7b67a`. Retained one ISO and ten patches starting at 0.1.4. Physical PS2, individual signs, training and daily reports still need testing.

## 0.1.12

- Added 1,598 reviewed entries for 8,559 applied. Finished the alternate introduction dialogue and six related choices. Added 644 school activity lines, 476 compiled menu entries and 306 location, sign, calendar and end-of-day labels. Expanded the glossary and added 1,080 assembled training confirmation checks.
- Preserved 37 additional internal references with separate copies of the original game keys. Repacked the map and daily menus in their existing overlay storage. Calendar calls use the game's ASCII numbers. Kept all 13 blocks for the compiled bank.
- Cold-booted in muted PCSX2 through the date, Ami's introduction, the school walk and morning greeting. Found that the DBX reader discarded words before spaces in English location labels. Use the subsequent build for testing.
- Verified all 11,259 members and reconstructed ISO SHA-256 `a820641bc54fd4c464dc94e5789c748acd9abaf5ad4ce748ca29bf1c9e61e303`.

## 0.1.11

- Added ten English labels to the parameter result window. The build now applies 6,961 entries. Reused 352 bytes of existing formatting code and verified that the ten internal stat keys stayed intact. Other screens and the free-roam HUD can still display the Japanese names.
- Added a local comparison tool for the 0.1.10 attendance menu. Compared all four result pages after Through Period 4 in muted PCSX2. All ten changes and final values matched. Indexed the four captures in work/ui/screens.json. The code loaded from a cold boot matched the tested routine.
- Also checked Study hard from a checkpoint made in the new cold-boot run. Both result pages used the English labels and advanced to the break menu. Indexed a fifth result screenshot.
- Verified all 11,259 archive members and reconstructed ISO SHA-256 `c2edc7480e6cba5850b66c3eda99c5768a8dc5b4e18bfc9addaead2b6d3acbef`. Retained only this ISO and ten patches starting at 0.1.2.
- The meeting still needs an in-game check. Other parameter windows, unfamiliar stat names, imported names and physical PS2 behavior remain unverified.

## 0.1.10

- Added 3,529 Planning Meeting entries, 32 classroom lines and 28 compiled literals. Corrected the dates of the Kyushu attacks in both lesson versions. The image applies 6,951 entries and leaves 70 identifiers in place.
- Preserved the three meeting block allocations by clearing speaker annotations inside 1,184 developer comments. Checked the marker, line endings and speaker ID at each site. The 78 dummy lines are unchanged. The meeting still needs a live playtest.
- Relocated the classroom program, preserving eight internal references to Japanese skill and event keys as inline values. Checked all 138,151 tokens. Added timetable measurements and a glossary for school subjects.
- Cold-booted Ami's route in muted PCSX2 and tested both attendance choices through the first break or lunch. Indexed eight screenshots. Stat labels, names and HUD art still need work. No physical PS2 test yet.
- Verified all 11,259 archive members. Reconstructed ISO SHA-256 `c63065362d26888a7a8c24d4f9003bd2b3a45b4673e4b5b095f7cda7a3d8d895`. Retained the latest ISO and ten patches starting with 0.1.1.

## 0.1.9

- Added 1,347 entries across seven members. These cover 668 homeroom rows, 312 recap rows, 170 training hints, 106 greetings and 91 menu strings and comparisons. The local build applies 3,362 English entries. The 70 held identifiers remain unchanged.
- Protected the SELECT icon and musical note. Added checks for four recap menus, the repeated lesson text and intact translated files in saved RAM.
- Cold-booted Ami's route in muted PCSX2. Checked the classroom greeting, three-line lesson, name substitution and SELECT icon, then reached the first physics lesson and its results. Physics and its class menus remain Japanese.
- Verified 11,259 archive members and decoded the xdelta against the original disc. Reconstructed SHA-256 `a573e6f2fabab306e8a17f559828d9a65e37cfcdfe7623304fb7f435d9b5a68c`.
- Decoded 270 compiled programs in four banks and tested relocation in memory. The next class draft and compiled changes are outside this image. See [format notes](docs/compiled.md).

## 0.1.8

- Added the Relationships title, 27 opinions and 45 pair descriptions for a total of 2,015 inserted English entries. Kept the free overlay at 802,560 bytes, including the rebuilt 960-byte text pool inside its original 1,048-byte allocation.
- Verified all 108 pointers, all text, and every byte outside the changed ranges. Reached the panel and the following school walk from a cold boot in PCSX2. Names, blue graphic labels, the calendar and the first homeroom scene still need translation.
- Added the guest glossary, six indexed screenshots across 0.1.7 and 0.1.8, and an offline tool to identify the source of repeated lines. Recognize CS dialogue containers without an underscore before TXT.
- Verified reconstructed ISO SHA-256 `03a0110a168a3c6859cb9afc835f56c9bbd63ea34ac352573ef04142951855f7`.

## 0.1.7

- Added 477 entries for the first assignment, alternate introductions, trust and friendship choices, a story about suspected treason, and the recurring cast and Influence explanations. The local build now inserts 1,942 English entries. Seventy identifier changes remain deferred.
- Rebuilt offset tables in both text and event containers. The builder checks the original quote boundaries for event choices, keeps scene labels and parameter names intact, and estimates space for names at runtime.
- Added a minimum-size compressor for overflow cases. Members 10480 and 10629 fit their original sectors at 5,924 and 7,777 bytes including headers.
- Added an independent comparison of translated rows and all surrounding bytes in 45 script members. Kept the physical disc layout and original executable size.
- Verified the cold boot through Ami's biography, assignment and first impression. Reconstructed ISO SHA-256 `7b91df06f2d03a57ac45a17862d9f9b090ed31f195ffb77a04a7e9f712dac624`.

## 0.1.6

- Added all 799 extracted tutorial rows from days two through eight, 215 character biography rows and 26 alternate opening lines. Total inserted reached 1,465.
- Corrected the animated dialogue cursor for the 18- and 24-pixel fonts and kept original percent glyphs in tutorial text. Added the Cross button to the formatting checks.
- Verified the new spacing on Sara's biography. A copied 0.1.5 state had stale file lengths and exited to the browser after the biography. Updated the offline replay tool to match the entire cached disc table before replacing it. Replayed the same transition successfully.
- Added local xdelta creation and byte verification. Reconstructed ISO SHA-256 `fae815422289369344dea2480cd6f6cab4221da77c42cbe961c56d33fa54a22a`.

## 0.1.5

- Added a 46-character limit alongside the 452-pixel caption measure after seeing “was” split in D01-K3. Only member 11076 changed from 0.1.4.
- Added timed capture by input poll, version labeling for earlier builds and a fresh-file check for repeated snapshots. Moved the shared EE addresses to one module.
- Verified the corrected K3 caption and added layout regression checks. Tested a third cast layout after a fresh boot and checked profile restoration.
- Documented the review status, keyboard-free controller, screen measurements and archive audit. Confirmed the latest patch reconstructs the ISO with SHA-256 `e443a8334361aad6ae45a75e175e290dea04b778a5798c37003f4a1242f990e0`.

## 0.1.4

- Added word-aware layout for timed captions. Fixed the mid-word break in “our world” and checked the result in PCSX2.
- Tested the title, story, initial cast, profile preview, new-game confirmation, December 1 and opening. Verified all 11,259 decoded members.
- Added a local review queue with context and glossary matches, export validation and a per-file coverage audit.

## 0.1.3

- Added 35 timed captions from four SUFF sequences and 37 introductory entries from D-04 and D-06. Total inserted rose to 425.
- Implemented multi-block compression, UFF pool relocation and pointer checks. The game could still wrap within words.

## 0.1.2

- Restored 70 name and automatic-selection keys after a new-game lookup failure. Completed the 203 extracted TU_001 dialogue rows. Total inserted reached 353.
- Confirmed new-game setup reaches December 1 again. Added a guarded cast-panel preview for short samples.

## 0.1.1

- Corrected destination advances, the separate space path and the secondary width return. Added 149 TITLEMESS entries for a total of 300.
- **Known broken build.** Changing identifiers used by the selection code caused a lookup failure after confirming a new game.

## 0.1.0

- Indexed the original ISO, implemented GPOPACK1 decompression and rebuilding, CP932 text extraction, a local draft workflow and an initial glossary.
- Added variable-width ASCII glyphs for the 18- and 24-pixel sheets and the optional debug input hook. Implemented local PCSX2 control, snapshots and savestate inspection.
- Inserted 71 program entries and the first 80 tutorial rows. The destination cursor still used fixed advances in some paths.

## Repository setup (0.1.85)

Added the English project README, editing guide and dependency list. No game image or patch published.
