# Decisions made while working unattended
(date, what, why, how to reverse)
- 2026-12-26 **Text taken from the Complete Pack** (tools/reuse.py -> text/story/reused.txt); own lines are in the other files of text/story and win. Reverse: write a line with the same file and position there.
- 2026-12-26 **Rank and form of address follow this game** where it differs from the pack: Ijuin is Major, Haskade Lieutenant. Reverse: text/story.
- 2026-12-26 **Sexual remarks about very young characters toned down** (e.g. S01_EVN 3503 "This girl looks even better than I expected!"). Reverse: the line in text/story.
- 2026-12-26 **Short names in lists** (Sqdn., Super Fighter, LR Missile ...): longer ones leave letters behind on the screen. Reverse: text/names.tsv, limits in tools/tables.py.
- 2026-12-26 **Credit under the title logo**, in the gap between the figures. Move or remove: BOXES in tools/labels.py, text/pictures.tsv.
- 2026-12-26 **Script memory back to the original 16 KB**: enough. Reverse: PATCHES in tools/exe.py (0x7539 b80040 -> b80080) and BUFFER in tools/build.py.
- 2026-12-26 **Left in the original**: the logo's Japanese letters, "PLUTE" on the Pluto map, the staff's birthday bonus (OMAKE.COM).
- 2026-12-26 **Three stray speaker names removed** (S01_C05 5704 and 5817, S03_C10 4897): the original has them as dialogue in front of the sentence, although the name plate already shows them. Reverse: write the name instead of "-" in text/story.
- 2026-12-26 **Eight texts shortened to two lines**, because boxes with a name plate show only two at once. Reverse: text/story.
- 2026-12-26 **The three older drafts on disks 1 and 2 are replaced by our newest version**, so that floppies and hard disk show the same story. Reverse: the filter in tools/disks.py.
- 2026-12-26 **Patches turn .fdd into .hdm**, as for Remember Me. Reverse: work/release/patches.py.
