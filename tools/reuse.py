"""Takes over the English of the Complete Pack for every text that is the same there apart from line breaks and punctuation -> text/story/reused.txt,
and writes reading sheets work/ctx/<file>.txt (= reused, ? = Japanese without a match there; ~ = that Japanese has several translations there, look at the context).
Of several places with the same Japanese the one in the scene that shares most lines with ours is taken. Reads the Complete Pack's folder, never writes there.
Lines that need another wording here stand in the other files of text/story, which go before reused.txt."""
import collections, json, os, re, subprocess, sys
import extract, game
DUMP = r'''
import sys, json; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1])
import extract, story, game
f = story.table(); r = []
for v in game.VERSIONS:
    for n, p, k, t in extract.texts(v): j = extract.show(t); r.append((n[:-4], p, k, j, f(n, p, k, j)))
sys.stdout.write(json.dumps(r))'''
MARK = re.compile(r'\\[A-Za-z]{2}(?:\d+\\)?')
def clean(e): return ' '.join(MARK.sub(' ', e).split())
def main():
    pack = json.loads(subprocess.run([sys.executable, '-B', '-X', 'utf8', '-c', DUMP, os.path.join(game.PACK, 'tools')], capture_output=True, check=True).stdout)
    ix = collections.defaultdict(list); rows = [(n, p, k, extract.show(t)) for n, p, k, t in extract.texts()]; bare = extract.bare
    for n, p, k, j, e in pack:
        if e and bare(j): ix[k, bare(j)].append((n, p, j, e))
    shared = collections.defaultdict(collections.Counter)
    for n, p, k, t in rows:
        if k == 'say': shared[n].update({h[0] for h in ix.get((k, bare(t)), ())})
    out = ['# Made by tools/reuse.py from our own translation of the Complete Pack. Do not edit: a line in another file of this folder goes before the one here']; sheets = collections.defaultdict(list); last = None, 0; count = 0
    for n, p, k, t in rows:
        if not t.strip(): continue
        h = ix.get((k, bare(t)), []) if bare(t) else []
        if not h: sheets[n].append(f'{p} ? {t}'); continue
        b = max(h, key=lambda x: (shared[n][x[0]], x[0] == last[0], -abs(x[1] - last[1]) if x[0] == last[0] else 0)); last = b[:2]; e = clean(b[3])
        if f'={n[:-4]}' not in out: out.append(f'={n[:-4]}')
        out.append(f'{p} {e}'); count += 1
        sheets[n].append(f'{p} {"~" if len({clean(x[3]) for x in h}) > 1 else "="} {e}')
    with open(os.path.join(game.ROOT, 'text', 'story', 'reused.txt'), 'w', encoding='utf-8', newline='\n') as f: f.write('\n'.join(out) + '\n')
    os.makedirs(os.path.join(game.WORK, 'ctx'), exist_ok=True)
    for n, l in sheets.items(): open(os.path.join(game.WORK, 'ctx', n[:-4] + '.txt'), 'w', encoding='utf-8').write('\n'.join(l) + '\n')
    print(count, 'of', len(rows), 'texts taken over')
if __name__ == '__main__': main()
