"""Test copy that starts right in one scene: python -X utf8 tools/jump.py S01_VIS [en|ja] -> work/jump/<scene>_<version>
(the wanted script takes the place of START.BIN). Then: dosbox-x -conf tools/dosbox-x.conf -c "mount c FOLDER" -c "c:" -c "PMD.COM /m8 /e2 /v0 /k" -c "MAC3.EXE" """
import os, shutil, sys
import game
s, v = sys.argv[1].upper().replace('.BIN', ''), (sys.argv[2:] or ['en'])[0]
a = os.path.join(game.WORK, v); b = os.path.join(game.WORK, 'jump', f'{s}_{v}'); shutil.copytree(a, b, dirs_exist_ok=True)
shutil.copy(os.path.join(a, s + '.BIN'), os.path.join(b, 'START.BIN')); print(b)
