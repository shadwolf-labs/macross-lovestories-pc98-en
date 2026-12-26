"""Draws English words over the Japanese ones in pictures. The words are in text/pictures.tsv (picture <tab> place <tab> English); BOXES says where a place is
and which colours it has. The letters are our own (capitals 4 or 5 dots wide, 7 rows, drawn taller where there is room).

    python -X utf8 tools/labels.py OUT.png PICTURE [file.tsv]     look at the result without running the game
"""
import os
import sys

import game
import ozm

F = """A .##. #..# #..# #### #..# #..# #..#|B ###. #..# #..# ###. #..# #..# ###.|C .##. #..# #... #... #... #..# .##.|D ###. #..# #..# #..# #..# #..# ###.
E #### #... #... ###. #... #... ####|F #### #... #... ###. #... #... #...|G .##. #..# #... #.## #..# #..# .##.|H #..# #..# #..# #### #..# #..# #..#
I ### .#. .#. .#. .#. .#. ###|J ..## ...# ...# ...# ...# #..# .##.|K #..# #..# #.#. ##.. #.#. #..# #..#|L #... #... #... #... #... #... ####
M #...# ##.## #.#.# #.#.# #...# #...# #...#|N #..# ##.# ##.# #.## #.## #..# #..#|O .##. #..# #..# #..# #..# #..# .##.|P ###. #..# #..# ###. #... #... #...
Q .##. #..# #..# #..# #..# #.#. .#.#|R ###. #..# #..# ###. #.#. #..# #..#|S .### #... #... .##. ...# ...# ###.|T ### .#. .#. .#. .#. .#. .#.
U #..# #..# #..# #..# #..# #..# .##.|V #..# #..# #..# #..# #..# .##. .##.|W #...# #...# #...# #.#.# #.#.# ##.## #...#|X #..# #..# .##. .##. .##. #..# #..#
Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..|Z #### ...# ..#. ..#. .#.. #... ####|- ... ... ... ### ... ... ...|. .. .. .. .. .. ## ##|/ ..# ..# .#. .#. .#. #.. #.."""
# larger letters with small ones, 9 rows above the line and 3 below, only those the credit on the title needs
CREDIT = """T ####### ...#... ...#... ...#... ...#... ...#... ...#... ...#... ...#...|r ..... ..... ..... #.##. ##..# #.... #.... #.... #....|a ..... ..... ..... .###. ....# .#### #...# #..## .##.#
n ..... ..... ..... #.##. ##..# #...# #...# #...# #...#|s ..... ..... ..... .#### #.... .###. ....# ....# ####.|l # # # # # # # # #|t .#.. .#.. .#.. #### .#.. .#.. .#.. .#.. ..##
i # . . # # # # # #|o ..... ..... ..... .###. #...# #...# #...# #...# .###.|b #.... #.... #.... #.##. ##..# #...# #...# ##..# #.##.
y ..... ..... ..... #...# #...# #...# #...# .#.#. ..#.. ..#.. .#... #....|h #.... #.... #.... #.##. ##..# #...# #...# #...# #...#
d ....# ....# ....# .##.# #..## #...# #...# #..## .##.#|w ....... ....... ....... #..#..# #..#..# #..#..# #..#..# #.#.#.# .#...#.|f ..## .#.. .#.. #### .#.. .#.. .#.. .#.. .#..
- .... .... .... .... .... .... #### .... ...."""
CREDIT = {g.split()[0]: g.split()[1:] for l in CREDIT.split('\n') for g in l.split('|')}
FONT = {g.split()[0]: g.split()[1:] for l in F.split('\n') for g in l.split('|')}
TALL = {7: (0, 1, 2, 3, 4, 5, 6), 10: (0, 1, 1, 2, 2, 3, 4, 4, 5, 6), 12: (0, 1, 1, 2, 2, 2, 3, 4, 4, 5, 5, 6)}

# picture -> {place: [(x, y, width, height, paper, ink, shadow, frame)]}; frame = colours of the top, left, right and bottom edge or None
BLUE = (1, 15, None, None)      # white on blue stands at the left, the rest in the middle
UP, DOWN = (2, 0, None, None), (10, 0, None, None)


def buttons(names):
    """sheet of buttons, 12 to a row (48 x 48), each first as it is and then pressed; the room is measured in the picture (see field)"""
    return {n: [(96 * (i % 6), 48 * (i // 6), 48, 48, *UP), (96 * (i % 6) + 48, 48 * (i // 6), 48, 48, *DOWN)] for i, n in enumerate(names) if n}


def field(px, x, y, pressed):
    """the room for the word: inside the brown frame (colour 6) of the button, which is some dots wider for long words"""
    f = px[y:y + 48, x:x + 48] == 6
    rows = [r for r in range(48) if f[r].sum() > 12]; rows = rows[0], rows[-1]; assert rows[1] - rows[0] in (17, 19), (x, y, rows)       # a letter may cover part of it
    cols = f[rows[0]:rows[1] + 1].any(0).nonzero()[0]; k = 2 if pressed else 1
    for i, c in enumerate((6, 15)[:k]):                 # the Japanese letters touch the frame: draw it again
        a, b, l, r = y + rows[0] + i, y + rows[1] - i, x + int(cols[0]) + i, x + int(cols[-1]) - i
        px[a, l:r + 1] = px[b, l:r + 1] = c; px[a:b + 1, l] = px[a:b + 1, r] = c
    return x + int(cols[0]) + k, y + rows[0] + k, int(cols[-1] - cols[0]) + 1 - 2 * k, rows[1] - rows[0] + 1 - 2 * k


# the credit stands on the seam of two pictures of the title (the second begins at column 336): each gets its part
BOXES = {f'TITLE{n}.OZM': {f'credit {i + 1}': [(270 - x, 188 + 14 * i, 110, 14, 0, None, None, None)] for i in range(2)} for n, x in ((1, 0), (0, 336))} | {
         'TAC_MENU.OZM': buttons(['move', 'attack', 'tactics', 'battle', 'launch', '', '', '', '', 'refit', 'formation', 'system', 'squads', 'music', 'play', 'stop', 'screen', 'detail',
                                  'simple', 'disk', 'save', 'load', 'end', 'end turn', '', 'transform']),
         'STR_MENU.OZM': buttons(['repair', 'build', 'supplies', 'aircraft', 'develop', 'city', 'weapons', 'industry', 'end'])}


def width(s):
    return sum(3 if c == ' ' else len(FONT[c][0]) + 1 for c in s) - 1


def credit(px, box, words, ink):
    x, y, w, *_ = box
    left = x + (w - sum(5 if c == ' ' else len(CREDIT[c][0]) + 2 for c in words) + 2) // 2
    for c in words:
        for r, k in enumerate(CREDIT.get(c, ())):
            for q, v in enumerate(k):
                if v == '#' and 0 <= left + q < px.shape[1]:
                    px[y + r, left + q] = ink
        left += 5 if c == ' ' else len(CREDIT[c][0]) + 2


def draw(px, box, words):
    x, y, w, h, paper, ink, shadow, frame = box
    px[y:y + h, x:x + w] = paper
    if frame:
        px[y, x:x + w], px[y + h - 1, x:x + w] = frame[0], frame[3]
        px[y:y + h - 1, x], px[y + 1:y + h, x + w - 1] = frame[1], frame[2]
        x, y, w, h = x + 1, y + 1, w - 2, h - 2
    lines = words.upper().split('/')
    rows = TALL[max(t for t in TALL if (t + 1) * len(lines) <= h)]
    top = y + (h - (len(rows) + 1) * len(lines) + 1) // 2
    dots = set()
    for i, l in enumerate(lines):
        assert width(l) <= w, f'"{l}" is {width(l)} dots wide, there is room for {w}'
        left = x if (paper, ink) == BLUE[:2] else x + (w - width(l)) // 2
        for c in l:
            if c == ' ':
                left += 3
                continue
            for r, k in enumerate(rows):
                dots |= {(top + i * (len(rows) + 1) + r, left + q) for q, v in enumerate(FONT[c][k]) if v == '#'}
            left += len(FONT[c][0]) + 1
    if shadow is not None:
        for a, b in dots:
            if b + 1 < x + w:
                px[a, b + 1] = shadow
    for a, b in dots:
        px[a, b] = ink


def read(tsv):
    out = {}
    for l in open(tsv, encoding='utf-8'):
        if l.strip() and not l.startswith('#'):
            p, place, words = l.rstrip('\n').split('\t')
            out.setdefault(p, {})[place] = words
    return out


def build(v, words):
    """{picture: new file}"""
    files = {}
    for p, ws in words.items():
        original = game.original(p, v)
        px = ozm.pixels(ozm.planes(original)[0]).copy()
        for place, w in ws.items():
            for box in BOXES[p][place]:
                if box[5] is None:
                    colours = [sum(original[9 + 3 * i:12 + 3 * i]) for i in range(16)]
                    credit(px, box, w, colours.index(max(colours)))
                else:
                    if box[2:4] == (48, 48): box = field(px, *box[:2], box[4:] == DOWN) + box[4:]
                    draw(px, box, w)
        files[p] = ozm.write(original, ozm.from_pixels(px))
        assert (ozm.pixels(ozm.planes(files[p])[0]) == px).all()
    return files


if __name__ == '__main__':
    out, p = sys.argv[1:3]
    tsv = sys.argv[3] if len(sys.argv) > 3 else os.path.join(game.ROOT, 'text', 'pictures.tsv')
    ozm.image(build('ja', {p: read(tsv)[p]})[p]).save(out)
