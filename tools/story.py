"""The English of the scenes: text/story/*.txt. No Japanese in them: a line is found by its file and position (work/ctx shows both, reuse.py).
    =S01_VIS            the file the next lines belong to
    476 Prologue
Dialogue is broken into lines (48 letters; 2 lines under a name plate, 3 in the boxes of the narrator) and gets the end marks (\\HA wait, \\CL clear) of the Japanese by itself. | = new line here.
- alone = show nothing (a speaker's name that the original wrongly has as dialogue, in front of the sentence). ~ alone = Zentradi speech, spelled in our letters by zentradi().
The same Japanese text elsewhere gets the same English unless that place has a line of its own. Speakers and places come from text/names.tsv.
reused.txt = lines taken over from the Complete Pack (made by reuse.py; a line in another file goes before it).
    python -X utf8 tools/story.py -> what is done, file by file; tools/story.py S01_VIS -> the texts of that file without English"""
import glob, os, re, sys, unicodedata
import extract, game, names, script

WIDTH, LINES = 48, 3
MARK = re.compile(r'\\[A-Za-z]{2}(?:\d+\\)?')

def plain(t): return re.sub(r'\s|<..>', '', unicodedata.normalize('NFKC', t)).replace('-', 'ー').replace('−', 'ー')

# --- Zentradi speech
KANA = dict(zip('アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポヴ',
                'a i u e o ka ki ku ke ko sa shi su se so ta chi tsu te to na ni nu ne no ha hi fu he ho ma mi mu me mo ya yu yo ra ri ru re ro wa o ga gi gu ge go za ji zu ze zo da ji zu de do ba bi bu be bo pa pi pu pe po vu'.split()))
SMALL = dict(zip('ァィゥェォャュョ', 'a i u e o ya yu yo'.split()))
KNOWN = {'カーシ': 'lyric-oo', 'ミーゾーン': 'mee-zone', 'キースー': 'kiss-oo', 'マーカウケイ': 'marka ukei', 'デ・カルチャ': 'deculture', 'デカルチャ': 'deculture', 'ヤック': 'yack', 'プロトカルチャー': 'Protoculture', 'プロトカルチャラン': 'Protoculturan', 'ゼントラン': 'Zentran', 'メルトラン': 'Meltran',
         'ゼントラーディ': 'Zentradi', 'メルトランディ': 'Meltrandi', 'マイクラン': 'miclan', 'マイクラーン': 'miclan', 'マイクローン': 'Micronian', 'デ・フォールド': 'de fold', 'フォールド': 'fold', 'ブリタイ': 'Britai',
         'ボドルザ': 'Boddole Zer', 'ゴルボドルザ': 'Golg Boddole Zer', 'カールチューン': 'culturne', 'カルチャーガーマ': 'culture-garma', 'カルチャガーマ': 'culture-garma', 'マクロス': 'Macross'}
def word(w):
    if w in KNOWN: return KNOWN[w]
    if '・' in w: return ' '.join(word(x) for x in w.split('・'))
    s = []; double = False
    for c in w:
        if c in SMALL:
            if s and s[-1][-1:] in 'aiueo': s[-1] = s[-1][:-1]
            s.append(SMALL[c][1:] if s and s[-1] in ('ch', 'sh', 'j') and SMALL[c][0] == 'y' else SMALL[c])
        elif c == 'ッ': double = True
        elif c == 'ー': pass
        elif c == 'ン': s.append('n')
        else:
            k = KANA[c]; s.append(k[0] + k if double else k); double = False
    out = ''
    for i, k in enumerate(s):
        end = i + 1 == len(s); nxt = '' if end else s[i + 1]
        if i and k in ('su', 'ru', 'ku', 'gu', 'to', 'do', 'mu', 'bu', 'zu', 'fu', 'tsu') and (end or nxt[0] not in 'aiueo'):
            k = {'ru': 'l', 'tsu': 'ts'}.get(k, k[:-1])
        out += k
    return out
def zentradi(j):
    t = re.sub(r'\\CR', '　', j); t = MARK.sub('', t); out = ''; start = True
    for p in re.split(r'([　\s、。，！？…]+)', t):
        if not p: continue
        if re.match(r'[　\s、。，！？…]', p):
            q = re.sub(r'\s+', ' ', p.translate(str.maketrans({'　': ' ', '、': ', ', '，': ', ', '。': '. ', '！': '!', '？': '?', '…': '.'})))
            q = re.sub(r'\.{2,}', '...', q); out += q if q[-1] == ' ' or q[-1] == '.' else q + ' '; start = any(c in q for c in '.!?')
        else: w = word(p); out += w[0].upper() + w[1:] if start or not out else w; start = False
    out = re.sub(r' +', ' ', out).strip(); return out if out[-1] in '.!?,' else out + '.'

# --- files
def read():
    """-> {(file, position): English}; reused.txt last, only where no other file has the line"""
    r = {}; d = os.path.join(game.ROOT, 'text', 'story')
    for f in sorted(glob.glob(os.path.join(d, '*.txt')), key=lambda f: (f.endswith('reused.txt'), f)):
        n = None; again = f.endswith('reused.txt')
        for i, l in enumerate(open(f, encoding='utf-8'), 1):
            l = l.rstrip('\n')
            if not l.strip() or l[0] == '#': continue
            if l[0] == '=': n = l[1:].strip(); continue
            m = re.match(r'(\d+) (.*)', l); assert m and n, f'{f}:{i}: {l}'
            k = n + '.BIN', int(m[1])
            if k in r: assert again, f'{f}:{i}: twice'; continue
            r[k] = m[2]
    return r

def wrap(t, width):
    """as few lines as possible, and of these the most even ones (no single word left over)"""
    out = []
    for part in t.split('|'):
        ws = part.split(' '); best = [(0, 0, [])] + [None] * len(ws)          # best way to set the first n words: lines, unevenness, lines themselves
        for n in range(1, len(ws) + 1):
            for m in range(n):
                l = ' '.join(ws[m:n])
                if best[m] and len(l) <= width:
                    c = (best[m][0] + 1, best[m][1] + (width - len(l)) ** 2, best[m][2] + [l])
                    if best[n] is None or c[:2] < best[n][:2]: best[n] = c
        out += best[-1][2]
    return out

def dialogue(j, e):
    """Japanese and English -> the text for the game"""
    if e == '~': e = zentradi(j)
    if e == '-': return ''
    if '\\' not in e:
        tail = re.search(r'(?:\\(?:HA|CL|CR|ha|cl|cr))*$', j)[0]; tail = re.sub(r'^(?:\\(?:CR|cr))+', '', tail); inner = [m for m in MARK.findall(j[:len(j) - len(tail)] if tail else j) if m.upper() != '\\CR']
        assert not inner, f'write the marks {inner} yourself: {j}'
        e = '\\CR'.join(wrap(e, WIDTH)) + tail
    ends = lambda t: [m.upper() for m in MARK.findall(t) if m.upper() in ('\\HA', '\\CL')]
    assert ends(e) == ends(j), f'other wait / clear marks than the Japanese: {e}  {ends(j)}'
    for box in re.split(r'\\(?:CL|cl)', e):
        ls = [MARK.sub('', x) for x in box.split('\\CR')]
        assert len(ls) <= LINES and max(map(len, ls)) <= WIDTH, f'does not fit ({WIDTH} letters, {LINES} lines): {ls}'
    return e

def width(t): return len(t.encode('cp932'))

def boxes(d):
    """{position of a command-19 text: (letters that fit, position of the command, column, row, Japanese)}"""
    r = {}
    for _, l in script.load(d):
        box, board = {}, []
        for s, op, x in l:
            if op == 0x12: box[x[0] + 2, x[1] + 16] = x[2] * 2 - 4            # drawn in units of two letters, the frame takes one at each side
            elif op == 0x10: board = x
            elif op == 0x19:
                for p, t in script.texts_of(d, s, op, x):
                    w = box.get((x[0], x[1]), 80 - x[0])
                    if x[1] >= 96 and (x[0] in (20, 34, 36, 52, 54)) and board[:3] == [18, 80, 22]: w = {20: 40, 34: 26, 36: 16}.get(x[0], 60 - x[0])
                    r[p] = max(w, width(extract.show(t).rstrip(' \u3000'))), s, x[0], x[1], extract.show(t)
    return r

def place(n, d, english):
    """{position: English} of command-19 texts -> (file with moved columns, texts as they go in). Titles are centred, columns the Japanese fills with spaces are filled."""
    b = bytearray(d); out = {}
    for p, (room, s, x, y, j) in boxes(d).items():
        e = english.get(p)
        if e is None: continue
        assert len(e) <= room, f'{n} {p}: "{e}" has {len(e)} letters, there is room for {room}'
        if (x, y) == (16, 124): e = e.strip().center(18).rstrip()                                                                 # name of the place
        elif n.endswith('VIS.BIN') and y == 176 or y == 320 or n == 'ENDING.BIN' and y == 344 or n == 'START.BIN' and y == 184 or n.endswith('EVN.BIN') and (x, y) == (34, 96):      # centred by its column
            middle = 40 if y != 184 else x + width(j) // 2; b[s + 1] = middle - len(e) // 2
        elif j != j.rstrip(' \u3000'): e = e.ljust(width(j))
        out[p] = e
    return bytes(b), out

def table():
    """-> function (file, position, kind, Japanese) -> English or None"""
    lines = read(); where = {(n, p): (k, extract.show(t)) for n, p, k, t in extract.texts()}
    same = {}; own = {}; bad = []
    for (n, p), e in lines.items():
        if (n, p) not in where: bad.append(f'{n} {p}: no text at this position'); continue
        k, j = where[n, p]
        try: e = dialogue(j, e) if k == 'say' else e; assert e.isascii(), e
        except AssertionError as x: bad.append(f'{n} {p}: {x}'); continue
        own[n, p] = e; same.setdefault((k, plain(j)), e)
    assert not bad, '\n'.join(bad)
    fixed = {plain(j): e.replace('\u00e9', 'e') for g, js, e, *_ in names.load() if g not in ('RANK', 'SQUAD', 'PILOT', 'UNIT', 'TYPE', 'WEAPON', 'PLACE', 'TERM') for j in js.split(' / ')}
    def f(n, p, k, j):
        if (n, p) in own: return own[n, p]
        if k == 'name' and plain(j) in fixed: return fixed[plain(j)]
        if (k, plain(j)) in same: return same[k, plain(j)]
        t = unicodedata.normalize('NFKC', j)
        return t if k == 'name' and t.isascii() and t != j else None          # GAME OVER and numbers in wide letters
    return f

def japanese(t): return re.search('[\u3041-\u30ff\u3400-\u9fff\uff10-\uff5a\uff66-\uff9f]', t)

def rows():
    """{(file, position of a dialogue text): lines its window shows at once}; a longer text pauses and scrolls"""
    r = {}
    for n in game.scripts():
        for _, cmds in script.load(game.original(n)):
            w = {}
            for s, op, x in cmds:
                if op == 0x16: w[x[-1]] = x[3]
                if op == 0x18: r[n, s + 2] = w.get(x[0], 2)
    return r

if __name__ == '__main__':
    f = table(); done = {}; most = rows(); high = lambda t: max(len(re.split(r'\\(?:CR|cr)', b)) for b in re.split(r'\\(?:CL|cl)', t))
    for n, p, k, t in extract.texts():
        if k == 'say' and high(f(n, p, k, extract.show(t)) or '') > max(most[n, p], high(extract.show(t))): print('more lines than the window and the Japanese:', n, p)
    for n, p, k, t in extract.texts():
        j = extract.show(t)
        if not japanese(j): continue
        e = f(n, p, k, j); a = done.setdefault(n[:-4], [0, 0]); a[0] += 1; a[1] += e is not None
        if e is None and (n[:-4] in sys.argv[1:] or not sys.argv[1:]): print(n[:-4], p, k, j)
    print(sum(a[1] for a in done.values()), 'of', sum(a[0] for a in done.values()), 'texts have English; files not finished:', [n for n, a in done.items() if a[0] != a[1]])
