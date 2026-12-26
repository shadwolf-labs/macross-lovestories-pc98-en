# Super Dimension Fortress Macross: Love Stories (PC-98) — English Translation

An English fan translation of *Choujikuu Yousai Macross: Love Stories* (超時空要塞マクロス ラブ・ストーリーズ, Family Soft, 1994) for the
NEC PC-98, by **shadwolf-labs**. Story scenes and turn-based battles aboard the SDF-1 Macross: you are the pilot Kei Izuchi, and what you say
and where you go decides which of four endings you see.

**Also known as:** Macross: Love Stories, Macross 3 (Family Soft), Chou Jikuu Yousai Macross, SDF Macross. **Platform:** NEC PC-98 (PC-9801 /
PC-9821).

**This is the original stand-alone game of 1994**, the third in the series after *Remember Me* and *Skull Leader*. The patches do not fit the
*Complete Pack* of 1995.

**Current version: 1.0** (26 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![The title screen](screenshots/title.png)
![A story scene](screenshots/scene.png)

![Where to go next](screenshots/places.png)
![Minmay and Hiromi in Central Park](screenshots/talk.png)

![Repairs, building and research between battles](screenshots/repairs.png)
![Victory conditions](screenshots/victory.png)

![The battle map](screenshots/map.png)
![The battle for Earth](screenshots/battle.png)

## Played the Complete Pack? This one is still worth it

A year later, Family Soft put Kei's story into the *Skull Leader Complete Pack*, but in a reworked form. The original is a different game to
play, and a true fan of Macross will want to give it a play-through of its own:

- **You run the ship.** Between chapters you spend the Macross's resources on repairs, on building supplies and aircraft, and on research into
  new equipment such as the Super Pack or the VF-X4. The Complete Pack has no such screen.
- **Other scenes and lines.** About one in ten of the dialogue texts here has no counterpart in the Complete Pack, and many more are worded
  differently.
- **Macross CG Gallery.** A bonus corner with the game's pictures, presented by the Macross Girls themselves.
- **Three short scenarios** to play on their own: *Battle of Pluto*, *Factory Satellite* and *Remember Love?*

The Complete Pack has its own translation: [macross-skullleadercomp-pc98-en](https://github.com/shadwolf-labs/macross-skullleadercomp-pc98-en).

## Translated

- The whole story: opening, all scenes, all branches, the talk during battles, all four endings and the staff list
- The three short scenarios, the music room and the picture gallery
- All menus, lists and messages, and the buttons in battle and on the repair screen
- Units, weapons, pilots and squadrons, the encyclopedia pages and the battle cries
- The hard disk installer
- A credit line on the title screen

Names follow the original Macross (Hikaru Ichijyo, Misa Hayase, Lynn Minmay, Zentradi), not Robotech. The Japanese title logo is kept.

## Also adjusted

- **Apostrophes.** The game's text printer skipped the rest of a line after an apostrophe; now it prints it.
- **A garbled scene.** In one shop scene the original fills the screen with garbage, because two lines were stored wrongly. They are shown
  properly now.
- **The same story from floppies and hard disk.** The original disks also hold older drafts of three files, which the game used when played from
  floppies. Now both ways of playing use the final version.

## Patching

Each disk has its own patch. The patches turn the `.fdd` images into plain `.hdm` images, which more emulators can open.

| Your disk image | Patch |
|---|---|
| `Macross 3 - Love Stories (1994)(Family Soft)(Disk 1 of 3).fdd` | `Macross.Love.Stories.PC-98.Disk.1.English.1.0.xdelta` |
| `Macross 3 - Love Stories (1994)(Family Soft)(Disk 2 of 3).fdd` | `Macross.Love.Stories.PC-98.Disk.2.English.1.0.xdelta` |
| `Macross 3 - Love Stories (1994)(Family Soft)(Disk 3 of 3).fdd` | `Macross.Love.Stories.PC-98.Disk.3.English.1.0.xdelta` |

Apply them with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta patcher, and **give the patched files the
ending `.hdm`** (for example `Macross Love Stories Disk 1.hdm`). Your file names may differ; the checksums are what counts. Patch clean copies:
an image you have played on will not match.

Checksums before patching (`.fdd`):

| Disk | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| 1 | 1,310,716 | 7DF3FF6E | 69b5a0eff1a05317a8b67ac0238deb36 | 2f8e282bec572fa30db67ab1f3a0122470a3751d |
| 2 | 1,310,716 | 6E07BF45 | 64099dc0c7954b53ba924ffad142d7de | 4021b4823feb393dedc82ee9d8fb154a70dc3bac |
| 3 | 1,310,716 | 6F316F73 | 83a49cd29191f2b895b90cb0e02b7f78 | f67b30378191493956fe8efdb5cb1d5153fe4430 |

After patching (English 1.0, `.hdm`):

| Disk | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| 1 | 1,261,568 | AFC0231D | 3654aca828f42fe23871ce462b1536f0 | e7ec8f5cc6878745141b3382d5b67b3c08db43d7 |
| 2 | 1,261,568 | 5B0C6A7E | a1011bac34138fefae80d46af542698e | 7ca14838b8d13f624cedbcf9ad0fa4f23e3c4030 |
| 3 | 1,261,568 | A9636EC9 | 0e2b29a53ba64ec5813311fb5ffcc50c | 926590492595f3c70fb4b3f44656d42d46f8556c |

## Starting the game

The game runs from the floppies or from a hard disk. **Installing it is more comfortable:** from floppies it asks for disk 2 or disk 3 again and
again.

**Installing in DOSBox-X:** set `machine=pc98` in its `[dosbox]` section and use an empty folder of your own as drive C (here `C:\pc98`).

```
mount c C:\pc98
imgmount b "Macross Love Stories Disk 1.hdm" "Macross Love Stories Disk 2.hdm" "Macross Love Stories Disk 3.hdm" -t floppy
b:
INSTALL.EXE
```

The installer suggests drive A. Press **N**, **Y**, **3** (= drive C), **N** and then **Y**. When it asks for the next disk, choose
`Drive > B > Swap disk` in the DOSBox-X menu and press a key. After disk 3, and every time you want to play:

```
c:
cd \L_STORYS
MACROSS.EXE
```

**From the floppies:** put disk 1 in the first drive and disk 2 in the second, and start the machine. When the game asks for another disk in
drive 2, change it and click. In DOSBox-X:

```
imgmount a "Macross Love Stories Disk 1.hdm" -t floppy
imgmount b "Macross Love Stories Disk 2.hdm" "Macross Love Stories Disk 3.hdm" -t floppy
boot a:
```

## Playing

The game is played with the **mouse**: left button = choose and continue, right button = back. On the keyboard the number pad moves the pointer,
Space or Enter is the left button and Esc the right one. A click skips the opening.

**Title menu:** *Campaign* starts the story, *Short Scenario* a single battle, *Continue* loads a saved game.

**Story:** click to go on. In a room, choose *Look*, *Talk* and so on; *Go* or *Go Out* leaves it. Whom you visit and how you answer matters for
the ending.

**Between chapters:** choose REPAIR, BUILD or RESEARCH, enter an amount on the number pad on the screen, and confirm with a left click. The
bars show the ship's condition (HP), supplies, spares, output and technology. EXIT goes on with the story.

**Battle:** click one of your units, then a button.

| Button | What it does |
|---|---|
| MOVE | shows where the unit can go; click a square |
| ATTACK | *BATTLE* = fight a duel on a close-up board, *TACTIC* = shoot on the map with a weapon from the list |
| FORM | the squadron's formation |
| LAUNCH | squadrons aboard the Macross; choose one, then a square beside the ship |
| REFIT | choose a weapon pack for a squadron aboard |
| SYSTEM | squadrons, music, fight pictures, save and load, end turn |

- **Saving:** in Kei's room, or in battle with SYSTEM, DISK, SAVE.
- In a duel, **SHIFT** transforms the aircraft and **END TURN** passes.
- The window at the start of a battle shows what you need to do to win, and what loses it.

Short forms: Hit / Evd. hit and evasion rate, Pow. power, Def. defence, Rng range, Qty. number of craft, sqdn squadrons.

## Notes

- Tested in DOSBox-X and Neko Project 21/W.
- Games saved with the Japanese version keep their Japanese names. Start a new game for a fully English one.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow, NumPy). No disk images are included
in this repository. Put the three zips with the disk images in the project folder, run `python -X utf8 tools/unpack.py`, then
`tools/build.py` and `tools/disks.py`; the English disks appear in `work/` as `en_disk1.img` to `en_disk3.img`. The texts are in
[`text/`](text/); [`NOTES.md`](NOTES.md) describes the game's formats.

## Credits

Translation and tools by shadwolf-labs.

*The Super Dimension Fortress Macross* © Studio Nue / Big West, game by Family Soft 1994. This is an unofficial fan translation; it contains no
disk images or ROMs.
