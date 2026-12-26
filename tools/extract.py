"""All scene texts -> work/script.tsv (file, position, kind, Japanese) and work/unique.tsv (kind, times, Japanese, likeness, closest line in the
Complete Pack, its English if translated there). kind: say = dialogue (command 18), name = speaker's name or menu lines (command 19).
likeness 1.00 = the same apart from line breaks and punctuation: reuse that English. The last columns need work/script.tsv of the Complete Pack."""
import collections, os, re
import game, script
def texts(names=None):
    for n in names or game.scripts():
        d = game.original(n)
        for _, l in script.load(d):
            for s, op, x in l:
                for p, t in script.texts_of(d, s, op, x): yield n, p, 'say' if op == 0x18 else 'name', t
def show(t):
    """bytes -> text without its end mark; tab and line-break bytes become <09> <0D> <0A>"""
    return re.sub('[\0-\x1f]', lambda m: f'<{ord(m.group()):02X}>', (t[:-1] if t[-1:] == b'\0' else t[:-2]).decode('cp932'))
def bare(t): return re.sub(r'\\[A-Z]{2}\d+\\|\\[A-Za-z]{2}|[\s。、，．,.！？!?…・]', '', t)
def pairs(t): t = bare(t) or '-'; return {t[i:i + 2] for i in range(len(t) - 1)} or {t}
class Pack:
    def __init__(self):
        read = lambda *p: [l.rstrip('\n').split('\t') for l in open(os.path.join(game.PACK, *p), encoding='utf-8')] if os.path.exists(os.path.join(game.PACK, *p)) else []
        self.t = {k: sorted({r[4] for r in read('work', 'script.tsv') if len(r) > 4 and r[3] == k and r[4].strip()}) for k in ('say', 'name')}
        self.en = {r[0]: r[1] for r in read('text', 'english.tsv') if len(r) > 1}; self.ix = {}
        for k, l in self.t.items():
            for i, t in enumerate(l):
                for b in pairs(t): self.ix.setdefault((k, b), []).append(i)
    def find(self, k, t):
        l = self.t[k]; b = pairs(t); c = collections.Counter(i for x in b for i in self.ix.get((k, x), ()))
        s, i = max(((2 * n / (len(b) + len(pairs(l[i]))), i) for i, n in c.most_common(5)), default=(0, 0))
        return ('%.2f' % s, l[i], self.en.get(l[i], '')) if s >= .5 else ('', '', '')
if __name__ == '__main__':
    rows = [(n, p, k, show(t)) for n, p, k, t in texts()]; u = collections.Counter((k, t) for *_, k, t in rows if t.strip()); pk = Pack()
    out = [(k, c, t, *pk.find(k, t)) for (k, t), c in u.items()]
    for f, l in (('script.tsv', rows), ('unique.tsv', out)): open(os.path.join(game.WORK, f), 'w', encoding='utf-8').write('\n'.join('\t'.join(map(str, r)) for r in l))
    for kind in ('say', 'name'):
        q = [r for r in out if r[0] == kind]; n = lambda f: (sum(map(f, q)), sum(len(bare(r[2])) for r in q if f(r)))
        print(kind, sum(r[2] == kind for r in rows), 'texts; different: %d (%d characters)' % n(lambda r: 1), '| same in the Complete Pack: %d (%d)' % n(lambda r: r[3] == '1.00'), '| similar: %d (%d)' % n(lambda r: '' < r[3] < '1.00'), '| new: %d (%d)' % n(lambda r: not r[3]))
