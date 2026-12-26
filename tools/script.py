"""The scene scripts (*.BIN) of Skull Leader and Love Stories: the OLDER command set. Same file format as the Complete Pack, whose
script.py this is taken from, but 1A and everything from 1F on have other operands (read from the handlers in MAC.EXE / MAC3.EXE).
(*.BIN): decompiler and compiler.
File = table of word offsets (the first word is also the table's size) to sections; a section is a list of commands ended by FF.
A command = 1 byte + operands. Operand codes: b byte, w word, r register number, T text up to and including \\E,
L as many texts ending in 00 as the last b says, M menu boxes (count in the byte before, 8 bytes each), W that many words,
A animation steps (count, then per step a word: FFFF + byte, FFFE, or 4 more words). Lengths read from the handlers (jump table: unpacked MAC.EXE 7574, MAC3.EXE 75B4).
Jumps go to an address held in a register: 07 reg word loads it, 00-06 / 30-32 use it. So a word of command 07 can be an address or a number."""
import struct
OPS = {0x0: 'rrr', 0x1: 'rrr', 0x2: 'rrr', 0x3: 'rrr', 0x4: 'rrr', 0x5: 'rrr', 0x6: 'r', 0x7: 'rw',
       0x8: 'rr', 0x9: 'rr', 0xa: 'rr', 0xb: 'rr', 0xc: 'rr', 0xd: 'r', 0xe: 'r', 0xf: 'wbwbwbwbbbw',
       0x10: 'bwbb', 0x11: 'bwbwwb', 0x12: 'bwbbb', 0x13: 'b', 0x14: 'bbbb', 0x15: 'wbw', 0x16: 'bwbbwwwwwbbwbbb', 0x17: 'b',
       0x18: 'bT', 0x19: 'bwwbbbwL', 0x1a: 'bM', 0x1b: 'w', 0x1c: '', 0x1d: 'b', 0x1e: '', 0x1f: 'wb',
       0x20: 'w', 0x21: 'w', 0x22: 'wbbbbbbbwbw', 0x23: 'brb', 0x24: 'rbbwb', 0x25: 'wbwA', 0x26: 'wwwww', 0x27: 'w',
       0x28: '', 0x29: '', 0x2a: '', 0x2b: 'bbbb', 0x2c: 'bbbb', 0x2d: '', 0x2e: '', 0x2f: 'bb',
       0x30: 'bbb', 0x31: 'bbb', 0x32: 'bbbb', 0x33: '', 0x34: '', 0x35: '', 0x36: '', 0x37: 'b'}
def text_end(d, i):
    while not (d[i] == 0x5c and d[i + 1] in b'Ee'):
        i += 2 if 0x81 <= d[i] <= 0x9f or 0xe0 <= d[i] <= 0xfc else 1
    return i + 2
def sections(d):
    n = struct.unpack('<H', d[:2])[0]; assert n % 2 == 0 and 0 < n <= 512
    return list(struct.unpack(f'<{n // 2}H', d[:n]))
def parse(d, i, end):
    """commands from i to end: [(position, opcode, [operands])]; raises ValueError where it can't go on"""
    out = []
    while i < end:
        s = i; op = d[i]; i += 1
        if op == 0xff: out.append((s, op, [])); continue
        if op not in OPS: raise ValueError(f'{s:04x}: unknown command {op:02x}')
        a = []
        for c in OPS[op]:
            if c in 'br': a.append(d[i]); i += 1
            elif c == 'w': a.append(d[i] | d[i + 1] << 8); i += 2
            elif c == 'M': n = a[-1] * 8; a.append(bytes(d[i:i + n])); i += n
            elif c == 'W': n = a[-1] * 2; a.append(tuple(struct.unpack(f'<{n // 2}H', d[i:i + n]))); i += n
            elif c == 'A':
                n = d[i]; j = i; i += 1
                for _ in range(n): w = d[i] | d[i + 1] << 8; i += {0xffff: 3, 0xfffe: 2}.get(w, 10)
                a.append(bytes(d[j:i]))
            elif c == 'T': e = text_end(d, i); a.append(bytes(d[i:e])); i = e
            elif c == 'L':
                for _ in range(a[5]): e = d.index(b'\0', i) + 1; a.append(bytes(d[i:e])); i = e
        out.append((s, op, a))
    if i != end: raise ValueError(f'{s:04x}: command {op:02x} runs past the section')
    return out
def load(d):
    """-> [(start, commands)] in file order"""
    s = sorted(set(x for x in sections(d) if x < len(d))); s.append(len(d))
    return [(a, parse(d, a, b)) for a, b in zip(s, s[1:])]

JUMP = {0: 2, 1: 2, 2: 2, 3: 2, 4: 2, 5: 2, 6: 0}        # command -> which operand is the register with the address
def addresses(d, parts=None):
    """positions of the words that hold an address inside the file: every 'load register' (07) that can reach a jump through that
    register, found by following all paths. -> {position of the word: target}"""
    parts = parts or load(d); res = {}; cmds = [c for _, l in parts for c in l]; at = {c[0]: k for k, c in enumerate(cmds)}
    state = {}; todo = [(at[a], {}) for a, _ in parts]; rest = 0
    while True:
        if not todo:                                    # code nothing leads to (menu entries never offered): treat it the same way
            while rest < len(cmds) and rest in state: rest += 1
            if rest == len(cmds): break
            todo.append((rest, {}))
        k, regs = todo.pop()
        while k < len(cmds):
            old = state.get(k); new = {r: regs.get(r, frozenset()) | (old or {}).get(r, frozenset()) for r in {*regs, *(old or {})}}
            if old is not None and old == new: break
            state[k] = new; regs = dict(new); s, op, x = cmds[k]
            if op == 0xff: break
            if op == 7: regs[x[0]] = frozenset([(s + 2, x[1])])
            elif op in (8, 9, 0xa, 0xb, 0xc, 0xd, 0xe): regs[x[0]] = frozenset()
            if op in JUMP:
                for w, t in regs.get(x[JUMP[op]], ()):
                    if t < parts[0][0]: continue      # 0 or 1: a plain number, not an address (two files)
                    if t not in at: raise ValueError(f'{s:04x}: jump to {t:04x}, which is not the start of a command')
                    res[w] = t; todo.append((at[t], regs))
                if op == 6: break
            k += 1
    # register 1B = "come back here" of the menus: always an address, also where nothing uses it any more.
    for s, op, x in cmds:
        if op == 7 and x[0] == 0x1b and x[1] in at: res[s + 2] = x[1]
    return res
def rebuild(d, new):
    """d with texts replaced: new = {position of the text: bytes}. Every address and the section table are recalculated."""
    parts = load(d); adr = addresses(d, parts); out = bytearray(d[:sections(d)[0]]); where = {}
    ends = [a for a, _ in parts[1:]] + [len(d)]
    for (a, cmds), end in zip(parts, ends):
        nxt = [c[0] for c in cmds[1:]] + [end]
        for (s, op, x), e in zip(cmds, nxt):
            where[s] = len(out); i = s
            for p, t in texts_of(d, s, op, x):
                for w in adr:
                    if i <= w < p: where['w', w] = len(out) + w - i
                out += d[i:p]; out += new.get(p, t); i = p + len(t)
            for w in adr:
                if i <= w < e: where['w', w] = len(out) + w - i
            out += d[i:e]
    where[len(d)] = len(out)
    for w, t in adr.items(): struct.pack_into('<H', out, where['w', w], where[t])
    for k, x in enumerate(sections(d)): struct.pack_into('<H', out, k * 2, where[x])
    return bytes(out)
def texts_of(d, s, op, x):
    """[(position, bytes)] of the texts in one command"""
    t = [y for y in x if isinstance(y, bytes)] if op in (0x18, 0x19) else []; r = []; p = s + {0x18: 2, 0x19: 11}.get(op, 0)
    for y in t: r.append((p, y)); p += len(y)
    return r
def replace_raw(d, pattern, f):
    """repair damaged commands (the file can't be decompiled before): neutral filler of the same length takes their place, then the right ones go in"""
    fill = lambda m: b'\x18\x02' + m.group()[2:-3].replace(b'\0', b' ').replace(b'\\', b'/') .ljust(len(m.group()) - 4, b' ')[:len(m.group()) - 4] + b'\\E'
    new = [(m.start(), f(m)) for m in pattern.finditer(d)]; d = pattern.sub(fill, d)
    return rebuild(d, {a + 2: t[2:] for a, t in new})
