# Progress

## 2026-12-25 Feasibility study
- Finished: see NOTES.md and milestone 0 in PLAN.md.
- Next: milestone 1.

## 2026-12-26 Complete English version
- Everything translated: 4,939 of 4,939 scene texts, lists, menus, buttons, encyclopedia, cries, installer and error messages. work/en runs; tools/disks.py makes three disk images, everything fits.
- Seen running (DOSBox-X): opening, title, music room, gallery, all chapters, strategy screen, battle map, duel, refit, squad and pilot pages, save and load in battle, the three short scenarios to "Scenario Clear", two complete campaigns
  (endings Hiromi and Doris) and, by a direct jump, all four endings. Sound of the opening compared with the Japanese (loudness curve 98 % alike).

## 2026-12-26 Release 1.0 (user: go-ahead, name, version, README wording)
- Disk images tested. Found and fixed: played from floppies, the first scene was still Japanese, because the game uses an older copy of it on disk 1 (NOTES, DECISIONS).
- Request for another disk reworded ("Drive 2 needs disk 3. Please insert."). Installer run to the end from the English disks: 405 files equal to the build; the installed copy starts and plays.
- Neko Project 21/W starts from the floppies and plays. autoplay.py can now play from disk images and changes disks by itself.
- From the final floppies in DOSBox-X: campaign to the ending and back to the title, three short scenarios.
- Three patches (108 KB together), each rebuilt with smallpatch.py and again with xdelta3: exact.
