"""Pictures (.OZM) of the game: unpack, pack, and turn into PNG files.

Header, 0x3a bytes: words version (always 3), width in bytes, height, start of the data; byte 1; 16 colours (red, green, blue, 0-15 each);
byte 0x39 = which of the four colour planes are in the file (bit 0-3; an older version 2 always has all).
Data: the planes one after the other, each column by column from top to bottom. A byte that is not 0 stands for itself; after a 0 comes
  1-5: that many zero bytes          6 v nn: v, nn times (word)
  7 a b nn: a b a b..., nn bytes     8-15 nn: nn bytes from the same place in another plane (from the program's own loop at 1733:0006)

    python -X utf8 tools/ozm.py NAME...     original pictures (TITLE0.OZM) as PNG in work/pictures; no name: all of them
"""
import os
import struct
import sys

import numpy as np

import game

HEAD = 0x3a


def planes(data):
    """The picture as (4, height, width in bytes); planes that are not in the file stay 0."""
    version, w, h, i = struct.unpack_from('<4H', data)
    mask = 15 if version == 2 else data[0x39]
    out, size = [bytes(w * h)] * 4, w * h
    for p in range(4):
        if not mask >> p & 1:
            continue
        o = bytearray()
        while len(o) < size:
            c = data[i]
            i += 1
            if c:
                o.append(c)
                continue
            c = data[i]
            i += 1
            if 1 <= c <= 5:
                o += bytes(c)
            elif c == 6:
                o += data[i:i + 1] * struct.unpack_from('<H', data, i + 1)[0]
                i += 3
            elif c == 7:
                n = struct.unpack_from('<H', data, i + 2)[0]
                o += (data[i:i + 2] * (n // 2 + 1))[:n]
                i += 4
            elif 8 <= c <= 11 and c - 8 < p:
                n = struct.unpack_from('<H', data, i)[0]
                o += out[c - 8][len(o):len(o) + n]
                i += 2
            else:
                raise ValueError(f'code {c} in plane {p} at {i:x}')
        if len(o) != size:
            raise ValueError(f'plane {p}: {len(o)} instead of {size}')
        out[p] = bytes(o)
    return np.array([np.frombuffer(o, np.uint8).reshape(w, h).T for o in out]), i


def pack(planes_, w, h, mask):
    """The data for a picture: shortest way at every place, looking for runs of zeros, of one byte and of a pair."""
    out = bytearray()
    for p in range(4):
        if not mask >> p & 1:
            continue
        d, i, n = planes_[p].T.tobytes(), 0, w * h
        while i < n:
            j = i + 1
            while j < n and d[j] == d[i]:
                j += 1
            run = j - i
            pair = 0
            if i + 1 < n and run == 1:
                j = i + 2
                while j < n and d[j] == d[j - 2]:
                    j += 1
                pair = j - i
            zeros = d[i:i + pair].count(0)
            if d[i] == 0 and run <= 5:
                out += bytes([0, run])
            elif run >= 6:
                out += bytes([0, 6, d[i]]) + struct.pack('<H', run)
            elif pair >= 8 or pair >= 6 and zeros:
                out += bytes([0, 7, d[i], d[i + 1]]) + struct.pack('<H', pair)
                run = pair
            else:
                out += d[i:i + run]
            i += run
    return bytes(out)


def write(original, planes_):
    """A new file with the header (colours, planes) of the original one."""
    w, h = struct.unpack_from('<2H', original, 2)
    start = struct.unpack_from('<H', original, 6)[0]
    mask = original[0x39]
    for p in range(4):
        if not mask >> p & 1 and planes_[p].any():
            raise ValueError(f'the picture needs colour plane {p}, which the original does not have')
    return original[:start] + pack(planes_, w, h, mask)      # over 64 KB is fine: the game reads the file in portions


def palette(data):
    return [tuple(c * 17 for c in data[9 + 3 * i:12 + 3 * i]) for i in range(16)]


def pixels(planes_):
    """Colour numbers 0-15, one per pixel."""
    bits = np.unpackbits(planes_, axis=2)
    return sum(bits[p] << p for p in range(4)).astype(np.uint8)


def from_pixels(px):
    return np.array([np.packbits(px >> p & 1, axis=1) for p in range(4)])


def image(data, colours=None):
    from PIL import Image
    im = Image.fromarray(pixels(planes(data)[0]))
    im.putpalette([v for c in colours or palette(data) for v in c])
    return im


def names(v='ja'):
    return sorted(n for n in os.listdir(os.path.join(game.WORK, v)) if n.endswith('.OZM'))


if __name__ == '__main__':
    for n in sys.argv[1:] or names():
        out = os.path.join(game.ROOT, 'work', 'pictures', n[:-4].replace('/', '_') + '.png')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        image(game.original(n)).save(out)
