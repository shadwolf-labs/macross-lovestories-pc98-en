# Technical findings (feasibility study, 2026-12-25)
**[proved]** = checked on the data or by running the game, **[likely]** = strong inference, **[open]** = unknown.

## Language
All Japanese [proved]. The zips one folder up labelled "EN" hold exactly the same disk images as the zips here (same checksums). No English translation of this
stand-alone version turned up online; the 2017 one is for the Complete Pack only.

## Disks
- 3 disks: 1 = program, 2 = scenes and an extra program (HAPPY.EXE, .OLH pictures: a little bonus), 3 = events and battles. All sectors and files read without errors. Format .fdd ("VFD1.00"), read by tools/unpack.py.
- All files copied into one folder run as they are in DOSBox-X, no PC-98 ROMs needed [proved, Linux build 2024.03]:
  `dosbox-x -conf tools/dosbox-x.conf -c "mount c work\en" -c "c:" -c "MACROSS.EXE"`. MACROSS.EXE starts the music driver, then MAC3.EXE.
 S01_VIS, S01_EVN and S02_SIM exist in two versions; work/ja has the one from the later disk, as the installer leaves it.

## Script files (*.BIN)
- Same file format as the Complete Pack but an **older command set**: header and table in tools/script.py. Commands 00-19 are the same; 1A and everything from 1F
  on differ. All scene scripts decompile and rebuild byte for byte with this table [proved].
- Texts: command 18 = dialogue ending in `\E`, 19 = name or menu. Half-width letters work as they are. Dialogue box: 48 letters, **2 lines** under a name plate, **3** in the narrator's boxes (rows = 4th number of command 16) [proved on screen]. A third line under a plate is not lost: the game pauses, scrolls up one line and goes on; the Japanese has such texts too.
- Counts: 1,784 different dialogue texts (29,425 characters without punctuation), 394 names and menu lines. Against the Complete Pack: 1,275 the same apart from line breaks and punctuation, 304 similar, 205 new.
  "Similar" is counted by shared letter pairs (at least half alike; some mean something else), so check each before reusing. work/unique.tsv shows the closest line for every text, and its English
  once ..\Macross Skull Leader Complete Pack\text\english.tsv exists (run extract.py again then).
  One line means one thing in both, but boxes here are shorter: three-line English from the Complete Pack must be split or cut.

## Our program change (tools/exe.py) [proved]
The apostrophe was "skip the rest of the line"; now an ordinary letter (the same place as in MAC4.EXE). The larger script memory of the study is not needed: the biggest
English scene has 12,242 of 16,384 bytes.

## Addresses in MAC3.EXE (data segment = 0x170a0 of the unpacked program) [proved by running the tools]
Pointer 1D96/1D98, mouse counters 1D9C/1D9D, buttons 1F3D/1F3F; script: file number 302E, entry 3030, "load it" 3034, position 3036, segment 2E2C (FFFF = battle), variables 2E2E;
battle: turn 2D82, side 2D84, result 2D88 (1 won, 2 lost), battle map segment 26FD. FILE.DEF: 570 entries, first byte = disk (0-2).

## Layout of the data files [proved: read, changed and seen on screen]
MAC_DATA: 7 section words; ranks 9 bytes, squadrons 37, pilots 41, units 62 (name 24, type 14), two weapon lists 27. BODY_MES 28 entries (5 lines of 72). CHAR_MES 114 = 19 people x
(5 cries, 1 description of 4 lines of 43). *SIM: place name of 10 letters at 2A. Boxes on screen: squadron 17 letters (15 in the squad list), unit 17, weapon 16, cry 32; longer names leave letters behind.
Command 2E = strategy screen between two chapters (STR*.OZM), 2D = battle.

## Disks in detail
Older drafts of S01_VIS (disk 1), S01_EVN and S02_SIM (disk 2) are left over. **From floppies the game does use them** [proved]: it opens any file of that name on the disk in use (0:7142), and only when
there is none it looks for the disk that FILE.DEF names. So tools/disks.py puts our newest version over the drafts as well. tools/disks.py builds
English disk images: they fit (29 KB free on disk 1). OMAKE.COM / HAPPY.EXE shows private birthday photos of the staff: left as it is.

## A bug in the original game [proved]
S03_C10.BIN, two places where Kei says that Rianna used to work in this shop: the line was compiled as a name instead of dialogue. Running it, the screen fills with garbage.
The Complete Pack has it right (K06_R02). game.py repairs it when reading; the garbage is gone in our version.

## Disk check
The program still contains Skull Leader's disk check, but no script uses it [proved for all scene scripts].

## Pictures
Japanese words only on the buttons (TAC_MENU, STR_MENU) and in the title logo. "PLUTE" on the map of Pluto is a mistake of the original picture.

## Floppies, installer, second emulator [proved 2026-12-26]
- Disk 1 starts by itself (MEGDOS, CONFIG.SYS runs MACROSS.EXE). Disks 2 and 3 go in the second drive; the game asks for the other one by the marker files ADISK, BDISK, CDISK (0:7051; number asked for at data 06AE).
- INSTALL.EXE copies to \L_STORYS: 405 files, equal to work/en. DOSBox-X, disk 1 in drive B, C as hard disk: keys N, Y, 3, N, Y; then change the disk and press a key.
- autoplay.py plays from disk images (AUTOEXEC=..., changes disks by itself); np21.py runs them in Neko Project 21/W (number pad = pointer, 8 dots a press; Space = click).
