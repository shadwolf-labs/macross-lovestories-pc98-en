# Macross: Love Stories (PC-98) translation - project guide

Our own English translation of *Choujikuu Yousai Macross: Love Stories* (Family Soft, summer 1994, 3 disks), the stand-alone original. The Complete Pack holds a
reworked version of the same story; most of the dialogue here is the same or nearly the same there. Translation only, not a port.

**Read NOTES.md first**, then docs/PLAN.md. A feasibility study was done on 2026-12-25; its tools are in tools/.
**Lead project: ..\Macross Skull Leader Complete Pack.** It goes first. Before starting here, read its CLAUDE.md, NOTES.md and docs/ and take over what it
has solved (invisible DOSBox-X, mouse, picture format, glossary, wording). Read it, copy from it into this folder, never write there.

## The user
- Not a programmer. Plain English, explain any jargon. Short reports; say clearly what you need from them.
- Decisions: the options, what each means for the game, and a recommendation with reasons. One step at a time when they must do something.
- Never claim something works without proof (screenshots, test runs); say what is a guess.
- Ask before anything that can't be undone (deleting, pushing to GitHub, publishing).

## Ground rules
- This project lives entirely in this folder. Never modify, move or rename the original disk zips; work on copies in work/.
- Never edit a script file by hand, only through tools/build.py, which recalculates every address and checks every jump.
- It is our own translation. Nothing from the 2017 fan translation of the Complete Pack.
- Names: the original Macross names (not Robotech), as in D:\claude\Macross Eternal Love Song and the lead project's docs/GLOSSARY.md.
- Only translation-related program changes, valid on a real PC-98. "Translation by shadwolf-labs" on the title screen.
- Emulator automation stays invisible (hidden desktop, private emulator copy in captures/, never take focus).
- Git: user shadwolf-labs, 344594856+shadwolf-labs@users.noreply.github.com. Commit after each working step. Never commit game data or anything extracted from it.
- **No version numbers, no push, no release until the user says so.** Release patches: smallpatch.py from ..\..\_patch tool (read CLAUDE_section.md there).
- At the end of every task update docs/progress.md. Working unattended: log decisions in docs/DECISIONS.md with how to reverse them.

## Tools (`python -X utf8 tools/X.py`, plain Python 3)
reuse.py (English of the pack -> text/story/reused.txt) · story.py (checks text/story) · names.py / tables.py / labels.py (glossary, lists and menus, drawn words) · disks.py (-> English disk images) ·
emu.py (invisible runs) · np21.py (Neko Project 21/W) · peek.py (picture of a running test) · autoplay.py (plays by itself) · play.py (copy to play by hand) · unpack.py (first! disks -> work/ja and disk images) · extract.py (texts -> work/script.tsv, unique.tsv, with the closest line of the Complete Pack) ·
build.py [file.tsv] (-> work/en) · jump.py SCENE [en|ja] (test copy that starts in one scene) · script.py (decompiler / compiler) · exe.py (unpack and
write the program) · dosbox-x.conf (settings that run the game) · game.py (paths)
