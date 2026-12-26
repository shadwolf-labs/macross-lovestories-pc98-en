"""work/en -> work/en_disk1.img .. 3.img: copies of the original disks with our files in place of the Japanese ones (everything else untouched). Reads the result back.
    python -X utf8 tools/disks.py"""
import os, struct
import game, unpack
def replace(img, new):
    """disk image with the files of new ({name: content}) replaced; FAT12, files in the root folder"""
    b = bytearray(img); bps, spc, res, nf, root, tot, _, spf = struct.unpack('<HBHBHHBH', b[11:24]); size = bps * spc
    fa = res * bps; rd = (res + nf * spf) * bps; data = rd + root * 32; n = (tot - data // bps) // spc + 2; assert n < 4087, 'not FAT12'
    def get(c): v = struct.unpack_from('<H', b, fa + c * 3 // 2)[0]; return v >> 4 if c & 1 else v & 0xfff
    def put(c, v):
        o = fa + c * 3 // 2; w = struct.unpack_from('<H', b, o)[0]; struct.pack_into('<H', b, o, w & 0xf | v << 4 if c & 1 else w & 0xf000 | v)
    todo = {}
    for i in range(rd, data, 32):
        e = b[i:i + 32]
        if not e[0]: break
        if e[0] == 0xe5 or e[11] & 0x18: continue
        name = e[:8].decode('cp932').rstrip() + ('.' + e[8:11].decode('cp932').rstrip() if e[8:11].strip() else '')
        if name in new: todo[name] = i
    assert set(todo) == set(new), set(new) - set(todo)
    chains = {}
    for name, i in todo.items():                                      # first free all of them, keeping the order of their clusters
        c, l = struct.unpack_from('<H', b, i + 26)[0], []
        while 2 <= c < 0xff0: l.append(c); d = get(c); put(c, 0); c = d
        chains[name] = l
    taken = {c for l in chains.values() for c in l}; spare = [c for c in range(2, n) if get(c) == 0 and c not in taken]
    for name, l in chains.items(): k = -(-len(new[name]) // size); spare += l[k:]; chains[name] = l[:k]
    for name, i in todo.items():
        d = new[name]; l = chains[name]
        while len(l) * size < len(d):
            assert spare, f'the disk is full at {name}'
            l.append(spare.pop(0))
        for q, c in enumerate(l): o = data + (c - 2) * size; b[o:o + size] = d[q * size:(q + 1) * size].ljust(size, b'\0'); put(c, l[q + 1] if q + 1 < len(l) else 0xfff)
        struct.pack_into('<HI', b, i + 26, l[0], len(d))
    for q in range(1, nf): b[fa + q * spf * bps:fa + (q + 1) * spf * bps] = b[fa:fa + spf * bps]
    return bytes(b), sum(get(c) == 0 for c in range(2, n)) * size
if __name__ == '__main__':
    for k in 1, 2, 3:
        img = open(os.path.join(game.WORK, f'disk{k}.img'), 'rb').read(); old = dict(unpack.fat(img)); en = {n: open(os.path.join(game.WORK, 'en', n), 'rb').read() for n in old}
        # Older drafts of S01_VIS (disk 1), S01_EVN and S02_SIM (disk 2) get our file too: the game takes a file of that name from the disk in use before it looks at the
        # disk number in FILE.DEF. Left alone: the start-up files that differ from disk to disk.
        new = {n: d for n, d in en.items() if d != old[n] and n not in ('CONFIG.SYS', 'PMD.COM')}
        out, left = replace(img, new); assert len(out) == len(img) and dict(unpack.fat(out)) == old | new; open(os.path.join(game.WORK, f'en_disk{k}.img'), 'wb').write(out)
        print(f'disk {k}: {len(new)} of {len(old)} files changed, {left} bytes free, read back correctly', [n for n in old if n not in new and en[n] != old[n]] or '')
