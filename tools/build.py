"""text/story/*.txt (scenes, story.py), text/names.tsv, text/tables.txt (everything else, tables.py), text/pictures.tsv (drawn words, labels.py) -> work/en, a folder that runs.
    python -X utf8 tools/build.py"""
import os, shutil
from concurrent.futures import ProcessPoolExecutor
import extract, game, labels, names, script, story, tables
BUFFER = 0x4000                     # the program's memory for one script
def one(n, new):
    """one script with its texts replaced; the result is decompiled again: every jump checked"""
    d = game.original(n); kind = {p: k for m, p, k, _ in extract.texts([n])}
    d, lines = story.place(n, d, {p: e for p, e in new.items() if kind[p] == 'name'}); new = new | lines
    r = script.rebuild(d, {p: e.encode('ascii') + (b'\\E' if kind[p] == 'say' else b'\0') for p, e in new.items()}); script.addresses(r)
    assert len(r) <= BUFFER, f'{n} is too big for the script memory'
    return r
def main():
    out = os.path.join(game.WORK, 'en'); shutil.copytree(os.path.join(game.WORK, 'ja'), out, dirs_exist_ok=True); tell = story.table(); new = {n: {} for n in game.scripts()}
    for n, p, k, t in extract.texts():
        e = tell(n, p, k, extract.show(t))
        if e is not None: new[n][p] = e
    with ProcessPoolExecutor(4) as pool: files = dict(zip(new, pool.map(one, new, new.values(), chunksize=4)))
    big = max(files, key=lambda n: len(files[n])); print(len(files), 'scripts, every jump checked; the biggest:', big, len(files[big]), 'of', BUFFER)
    listed = {(g, j): e for g, j, e, *_ in names.load()}
    files |= tables.build('ja', lambda place, j: listed.get((place, j))) | labels.build('ja', labels.read(os.path.join(game.ROOT, 'text', 'pictures.tsv')))
    for n, b in files.items(): open(os.path.join(out, n), 'wb').write(b)
    left = [(p, t.text) for p, t in ((t.place, t) for t in tables.texts('en')) if story.japanese(t.text)]; print(len(files), 'files written; Japanese left in lists and menus:', left)
if __name__ == '__main__': main()
