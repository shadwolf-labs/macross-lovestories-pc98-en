"""MAC3.EXE: undo Microsoft EXEPACK, write a plain .EXE again."""
import struct
DS = 0x170a0                        # data segment inside the unpacked program
# translation patch (place, original, new): the apostrophe is drawn like every other letter
PATCHES = [(0x15603, '80fc27', '80fc01')]
def patch(img):
    for o, a, b in PATCHES:
        a, b = bytes.fromhex(a), bytes.fromhex(b); assert img[o:o + len(a)] == a, f'patch {o:x} does not fit'; img[o:o + len(a)] = b
def unpack(b):
    """-> (program image, [(segment, offset) relocations], header values)"""
    h = struct.unpack('<14H', b[:28]); img = b[h[4] * 16:(h[2] - 1) * 512 + h[1] if h[1] else h[2] * 512]; e = h[11] * 16; ip = h[10]
    w = struct.unpack(f'<{ip // 2}H', img[e:e + ip]); assert img[e + ip - 2:e + ip] == b'RB', 'not EXEPACK'
    rip, rcs, _, size, rsp, rss, dl = w[:7]; skip = w[7] if ip == 0x12 else 1
    n = e - (skip - 1) * 16; out = bytearray(dl * 16); out[:n] = img[:n]; d, s = dl * 16, n
    while out[s - 1] == 0xff: s -= 1
    while True:
        op = out[s - 1]; n = out[s - 3] | out[s - 2] << 8; s -= 3
        if op & 0xfe == 0xb0: s -= 1; v = out[s]; d -= n; out[d:d + n] = bytes([v]) * n
        elif op & 0xfe == 0xb2: d -= n; s -= n; out[d:d + n] = out[s:s + n]
        else: raise ValueError('bad EXEPACK data')
        if op & 1: break
    stub = img[e:e + size]; p = stub.index(b'Packed file is corrupt') + 22; rel = []
    for seg in range(16):
        n = struct.unpack('<H', stub[p:p + 2])[0]; p += 2
        for _ in range(n): rel.append((seg * 0x1000, struct.unpack('<H', stub[p:p + 2])[0])); p += 2
    mem = h[5] + (len(img) + 15) // 16                     # paragraphs the packed program asks for
    return bytearray(out), rel, dict(ip=rip, cs=rcs, sp=rsp, ss=rss, mem=mem)
def image(b):
    """program image of a packed or of a plain .EXE"""
    h = struct.unpack('<14H', b[:28]); e = h[4] * 16 + h[11] * 16 + h[10]
    return unpack(b)[0] if b[e - 2:e] == b'RB' else bytearray(b[h[4] * 16:])
def pack(img, rel, r):
    head = -(-(28 + len(rel) * 4) // 512) * 32; size = head * 16 + len(img); low = max(r['mem'] - len(img) // 16, r['ss'] + r['sp'] // 16 + 1 - len(img) // 16, 0)
    h = struct.pack('<14H', 0x5a4d, size % 512, -(-size // 512), len(rel), head, low, low, r['ss'], r['sp'], 0, r['ip'], r['cs'], 28, 0)
    return (h + b''.join(struct.pack('<HH', o, s) for s, o in rel)).ljust(head * 16, b'\0') + bytes(img)
