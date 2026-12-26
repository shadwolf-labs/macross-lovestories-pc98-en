"""All texts outside the scene scripts: MAC3.EXE, MAC_DATA, *SIM, BODY_MES, CHAR_MES.

    texts(version)             -> list of Text(place, key, room, text): room = how many letters fit
    build(version, english)    -> {file: new content}, english(place, japanese) -> English or None

    python -X utf8 tools/tables.py -> work/tables.tsv: place, how often, room, Japanese (every different text once)

Places: MENU (texts of MAC3.EXE, room = exactly the space of the original; the rest is filled with spaces), RANK, SQUAD, PILOT, UNIT, TYPE, WEAPON (fields of
MAC_DATA), PLACE (name of the battlefield in *SIM), INFO (encyclopedia, BODY_MES, up to 5 lines, joined with /), CRY (CHAR_MES: six per pilot,
five battle cries and the pilot's description).
"""
import collections
import os
import re
import struct

import exe
import game
import story

Text = collections.namedtuple('Text', 'place key room text')
SECTIONS = {0: (9, [('RANK', 0, 8)]), 1: (37, [('SQUAD', 0, 20)]), 2: (41, [('PILOT', 0, 16)]),
            3: (62, [('UNIT', 0, 24), ('TYPE', 25, 14)]), 4: (27, [('WEAPON', 0, 20)]), 5: (27, [('WEAPON', 0, 20)])}      # MAC_DATA: record length, fields
PROFILE = 44                                       # letters of a line of a pilot's description
LINE, LINES, CRYLINE, ROOM = 72, 5, 32, 8000       # letters and lines of the encyclopedia, of a cry; the program's memory for either file
MENU = 0x170a0, 0x19210                            # part of the data segment with the texts a player can see
CHAR = rb'(?:[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]|[\xa1-\xdf]|[\x20-\x23\x25-\x7e])'
JAPANESE = re.compile(rb'(?:[\x20-\x7e]*)(?:[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]|[\xa1-\xdf])')


def words(b, n=None):
    return list(struct.unpack_from(f'<{n or struct.unpack_from("<H", b)[0] // 2}H', b))


def menu(img):
    """(offset in the program, bytes) of every Japanese text"""
    a, z = MENU
    for m in re.finditer(CHAR + rb'{2,}(?=[\0$\xff\r\n])', bytes(img[:z])):
        if m.start() >= a and JAPANESE.match(m.group()):
            yield m.start(), m.group()


def entries(b):
    o = words(b) + [len(b)]
    return [b[x + 1:y - 1].split(b'\0') for x, y in zip(o, o[1:])]


def join(es):
    out, pos = b'', 2 * len(es)
    table = []
    for ls in es:
        table.append(pos + len(out))
        out += bytes([len(ls)]) + b'\0'.join(ls) + b'\0'
    return struct.pack(f'<{len(table)}H', *table) + out


def tac():
    return sorted(n for n in os.listdir(os.path.join(game.WORK, 'ja')) if n.endswith('SIM.BIN'))


def fields(b):
    s = words(b, 7)
    for i, (size, fs) in SECTIONS.items():
        assert (s[i + 1] - s[i]) % size == 0
        for r in range(s[i], s[i + 1], size):
            for place, at, room in fs:
                assert b[r + at + room] == 0, f'{place} {r:x}'
                yield place, r + at, room


def texts(v='ja'):
    out, sjis = [], lambda x: x.decode('cp932')
    for o, t in menu(exe.image(game.original(game.EXE, v))):
        out.append(Text('MENU', o, len(t), sjis(t)))
    b = game.original('MAC_DATA.BIN', v)
    for place, o, room in fields(b):
        out.append(Text(place, o, room, sjis(b[o:o + room]).rstrip(' ')))
    for n in tac():
        out.append(Text('PLACE', n, 10, sjis(game.original(n, v)[0x2a:0x34]).rstrip(' ')))
    for place, n, room in ('INFO', 'BODY_MES', LINE), ('CRY', 'CHAR_MES', CRYLINE):
        for i, ls in enumerate(entries(game.original(f'{n}.BIN', v))):
            out.append(Text(place, i, room, '/'.join(map(sjis, ls))))
    return out


def ours():
    """text/tables.txt -> {(place or DOS file, position): English}"""
    out, place = {}, None
    for l in open(os.path.join(game.ROOT, 'text', 'tables.txt'), encoding='utf-8'):
        l = l.rstrip('\n')
        if not l or l[0] == '#':
            continue
        if l[0] == '=':
            place = l[1:].split()[-1]
            continue
        k, e = l.split(' ', 1)
        k = place, int(k, 10 if place in ('INFO', 'CRY') else 16)
        assert k not in out, l
        out[k] = e
    return out


LETTERS = re.compile(rb'(?:\xb2.\xcd\x21){4,}', re.S)        # mov dl, letter / int 21: messages printed letter by letter


def printed(img, name, en):
    """puts our words into the messages a program prints under DOS (same number of letters)"""
    left = {k for f, k in en if f == name}
    for m in LETTERS.finditer(bytes(img)):
        if m.start() in left:
            n = len(m.group()) // 4
            e = en[name, m.start()].encode('ascii')
            assert len(e) <= n, e
            img[m.start() + 1:m.end():4] = e.ljust(n)
            left.discard(m.start())
    for k in sorted(left) if name != game.EXE else ():       # INSTALL, HAPPY: ordinary texts up to 00 or $; \e = Esc, \n = new line
        end = min(x for x in (img.find(b'\0', k), img.find(b'$', k)) if x >= 0); e = en[name, k].replace(r'\x5c', '\0').replace(r'\e', '\x1b').replace(r'\r', '\r').replace(r'\n', '\n').replace('\0', '\\').encode('ascii')
        old = bytes(img[k:end]); assert len(e) <= len(old), (name, hex(k), len(e), len(old)); assert old.count(b'%s') == e.count(b'%s') and e.count(b'\n') == old.count(b'\n'), (name, hex(k))
        img[k:end] = e.ljust(len(old), b'\0') if img[end] == 0 else e[:-2].ljust(len(old) - 2) + e[-2:]; left.discard(k)
    assert not left, f'{name}: no message at {left}'


def build(v, english, own=True):
    en = ours() if own else {}
    given = english
    unused = {k for k in en if k[0] in ('MENU', 'INFO', 'CRY')}

    def english(t):
        k = t.place, t.key
        unused.discard(k)
        e = en.get(k) or given(t.place, t.text)
        if k in en and (t.place == 'INFO' or t.key % 6 == 5 and t.place == 'CRY'):
            e = '/'.join(story.wrap(e, LINE) if t.place == 'INFO' else [' ' + x for x in story.wrap(e, PROFILE - 1)])
        return story.zentradi(t.text) if e == '~' else e
    img, rel, regs = exe.unpack(game.original(game.EXE, v))
    data = bytearray(game.original('MAC_DATA.BIN', v))
    files, info = {}, {'INFO': [], 'CRY': []}

    def fit(t, e):
        assert len(e) <= {'SQUAD': 17, 'WEAPON': 16, 'UNIT': 24 if e[:5] in ('Nupet', 'Quead') else 17}.get(t.place, 99), f'the box on the screen is smaller: {e}'
        assert len(e) <= t.room, f'{t.place}: "{e}" has {len(e)} letters, there is room for {t.room} ({t.text})'
        return e.encode('ascii').ljust(t.room)

    # what the boxes on the screen really show (seen running): squadron names 17 letters, weapon names 16, unit names 17 (only two big ships have longer ones: they never fight duels)
    for t in texts(v):
        e = english(t)
        if t.place in info:
            if e is None:
                info[t.place].append([x.encode('cp932') for x in t.text.split('/')])
                continue
            ls = e.split('/')
            assert len(ls) <= (LINES if t.place == 'INFO' else 4 if t.key % 6 == 5 else 1) and max(map(len, ls)) <= (PROFILE if t.place == 'CRY' and t.key % 6 == 5 else t.room), f'{t.place}: does not fit: {e}'
            info[t.place].append([x.encode('ascii') for x in ls])
        elif e is not None:
            new = fit(t, e)
            if t.place == 'MENU':
                img[t.key:t.key + t.room] = new
            elif t.place == 'PLACE':
                b = bytearray(game.original(t.key, v))
                b[0x2a:0x34] = new
                files[t.key] = bytes(b)
            else:
                data[t.key:t.key + t.room] = new
    files['MAC_DATA.BIN'] = bytes(data)
    for place, n in ('INFO', 'BODY_MES'), ('CRY', 'CHAR_MES'):
        b = files[f'{n}.BIN'] = join(info[place])
        assert len(b) <= ROOM, f'{n} is too big: {len(b)} of {ROOM} bytes'
    assert not unused, f'nothing at {unused}'
    if own:
        printed(img, game.EXE, en)
        for n in 'MACROSS.EXE', 'HAPPY.EXE', 'INSTALL.EXE':
            if os.path.exists(os.path.join(game.WORK, v, n)):
                b = bytearray(game.original(n, v))
                printed(b, n, en)
                files[n] = bytes(b)
    exe.patch(img)
    files[game.EXE] = exe.pack(img, rel, regs)
    return files


if __name__ == '__main__':
    n = collections.Counter((t.place, t.room, t.text) for t in texts()
                            if re.search('[\u3041-\u30ff\u3400-\u9fff\uff10-\uff5a\uff66-\uff9f]', t.text) and not t.text.startswith('ｪｪ') and t.text != 'ﾝﾝ')
    with open(os.path.join(game.WORK, 'tables.tsv'), 'w', encoding='utf-8') as f:
        f.writelines(f'{p}\t{c}\t{r}\t{t}\n' for (p, r, t), c in n.items())
    print(len(n), 'different texts:', dict(collections.Counter(p for p, _, _ in n)), sum(len(re.sub(r'[ /\u3000]', '', t)) for _, _, t in n), 'characters')
