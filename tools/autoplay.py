"""Plays the game by itself, invisibly and in fast-forward, to test the translation: python -X utf8 tools/autoplay.py NAME campaign|short1|short2|short3 [FOLDER] [MINUTES]
Reads from the game's memory which script and which command is running. Texts: click. Menus: the item used least so far, so every room is
gone through again and again. Battles: end turn after turn; the test copy in memory can't lose, and a battle that isn't won by lasting some
turns is declared won after turn 6. Stops back at the title, when nothing moves for 2 minutes (15 in a battle), or after MINUTES (55).
captures/runs/NAME: auto.log (one line per command reached), menu / every 40th text (SHOTS=5: every 5th) / battle pictures, end.png.
    python -X utf8 tools/autoplay.py NAME campaign|short1|short2|short3 FOLDER MINUTES EARLIER [EARLIER ...]    prefers menu items not chosen in the runs EARLIER
    HOLD=60 (environment) keeps still for 60 seconds at the first turn of a battle, to try things from outside (peek.attach)
    JUMP=S03_VIS:2 (environment) goes straight to that script, part 2 (default 0; EVN scripts belong inside battles)
        once the story has begun (story flags as at the beginning); SET=2=9,122=1 with it gives the story's variables 2 and 122 those values (in the running copy only)
    AUTOEXEC=... (as in emu.py) with CONF="sdl|showmenu=true" plays from disk images; FOLDER must hold the same files. Drive B changes between disks 2 and 3 when the game asks for the other one.
    python -X utf8 tools/autoplay.py report NAME [NAME ...]    which texts of which scripts were reached"""
import bisect, collections, json, os, random, struct, sys, time
import game, script
FD = game.original('FILE.DEF'); OFF = struct.unpack('<570H', FD[:1140])
def file(n):
    if n >= 570: return ''
    e = FD[OFF[n] + 1:OFF[n] + 40].split(b'\0')[0].decode('ascii', 'replace').upper(); return e if e.endswith('.BIN') else ''
def commands(folder, n, cache={}):
    if (folder, n) not in cache:
        cmds = [c for _, l in script.load(open(os.path.join(folder, n), 'rb').read()) for c in l]; cache[folder, n] = [c[0] for c in cmds], cmds
    return cache[folder, n]
def play(name, story, folder, minutes, before=()):
    os.environ['CONF'] = 'cpu|turbo=true;' + os.environ.get('CONF', ''); import emu
    e = emu.Emu(name, folder); log = open(os.path.join(e.out, 'auto.log'), 'w', encoding='utf-8'); t0 = time.time(); used = earlier(before); seen = collections.Counter()
    word = lambda o: struct.unpack('<H', e.data(o, 2))[0]; put = lambda o, v: e.poke(o, struct.pack('<H', v))
    def code(o, b): emu.k32.WriteProcessMemory(e.h, emu.ctypes.c_ulonglong(e.ram + e.prog + o), b, emu.ctypes.c_size_t(len(b)), None)
    def note(*a): log.write(json.dumps([round(time.time() - t0, 1), *a]) + '\n'); log.flush()
    def click(o=0x1f3d): e.poke(o, b'\1'); time.sleep(.03); e.poke(o, b'\0'); time.sleep(.03)
    last, moved, shots, battle, turn, why, left, ended, jump = None, time.time(), 0, None, None, 'time is up', False, 0, os.environ.get('JUMP')
    swapped, inside = 0, 1
    try:
        while time.time() - t0 < minutes * 60:
            if e.p.poll() is not None: why = 'the emulator ended'; break
            e.nudge()
            if not e.find():
                if time.time() - moved > 60: why = 'the program is gone'; break
                time.sleep(.3); continue
            if battle is None:                                                  # once: "lost" is no longer written
                for a in 0x23b1, 0x2423, 0x2439:
                    assert e.read(e.ram + e.prog + a, 6) == bytes.fromhex('c706882d0200'); code(a, b'\x90' * 6)
                battle = 0
            f, pos, seg = word(0x302e), word(0x3036), word(0x2e2c); n = file(f)
            if seg == 0xffff:                                                   # no script loaded: a battle (or a script being loaded)
                t = word(0x2d82), word(0x2d84); now = ('battle', f, *t, word(0x2d88))
                if t[1] == 0 and n:
                    if t != turn: turn = t; battle += 1; note('turn', n, t[0]); e.shot(f'battle_{battle:03d}')
                    if os.environ.get('HOLD') and t[0]: note('hold'); time.sleep(float(os.environ.pop('HOLD')))
                    put(0x2d86, 1)
                    if t[0] > 6 and not e.data(0x2d88, 1)[0] and not limited(e, word): put(0x2d88, 1)
                if t[1] and time.time() - moved > 8 and time.time() - ended > 4:       # an enemy's duel can wait for our side of it: End Turn, confirm
                    ended = time.time(); seen['duel'] += 1; pic = lambda q: seen['duel'] <= 6 and e.shot(f'duel_{seen["duel"]:02d}{q}')
                    pic('a'); e.move(440, 342); time.sleep(.2); e.click(); time.sleep(.6); pic('b'); e.click(); e.move(20, 200); note('duel turn')
                if not t[1] and time.time() - moved > 5 and time.time() - ended > 3: ended = time.time(); e.move(20, 200); e.click(True); note('close menu')
                click()
            elif n in game.scripts():
                at, cmds = commands(os.path.join(e.out, 'game'), n); k = bisect.bisect_left(at, pos) - 1
                if k < 0: time.sleep(.02); continue
                s, op, x = cmds[k]; now = n, s
                if jump and left:                                               # the program's own switch to another script: number, entry, "load it"
                    to, _, part = jump.partition(':'); put(0x302e, next(i for i in range(570) if file(i) == to + '.BIN')); put(0x3030, int(part or 0)); [put(0x2e2e + 2 * int(v.split('=')[0]), int(v.split('=')[1])) for v in os.environ.get('SET', '').split(',') if v]; put(0x3034, 1); jump = None; note('jump'); time.sleep(.5); continue
                if n == 'START.BIN' and left and op == 0x1a: why = 'back at the title'; break
                if n[:2] == 'S0': left = True
                if now != last:
                    if op in (0x18, 0x19, 0x1a) and not seen[now]:
                        shots += 1; note('at', n, s, op)
                        if op == 0x1a or shots % int(os.environ.get('SHOTS', 40)) == 0: time.sleep(.15); e.shot(f'{"menu" if op == 0x1a else "text"}_{n[:-4]}_{s:04x}')
                    seen[now] += 1
                if op == 0x1a:
                    end = cmds[k + 1][0] if k + 1 < len(cmds) else 0
                    if pos == end:
                        boxes = [b for b in struct.iter_unpack('<4H', x[1]) if b[0] < 80]
                        if n == 'START.BIN': i = 0 if story == 'campaign' else 1 if len(boxes) == 5 else int(story[-1]) - 1
                        elif any(b'Load' in str(v).encode() for v in cmds[k - 1][2]):                                  # Save, Music On, Music Off once each, then Back to Menu (never Load, Quit)
                            i = next((q for q in (0, 2, 3) if not used['system', q]), None); used['system', i] += 1
                            if i is None: i = len(boxes) - 1
                        else: i = min(range(len(boxes)), key=lambda q: (used[n, s, q], random.random() if before else q))
                        used[n, s, i] += 1; b = boxes[i]; e.move(b[0] * 8 + 24, b[1] + b[3] // 2); time.sleep(.08); note('choose', n, s, i); click(); time.sleep(.1)
                elif op == 0x2e:                                                # the strategy screen between two chapters: Exit, confirm
                    if not seen['strategy', n]:                                   # once: look into its menus
                        seen['strategy', n] = 1; time.sleep(1); e.shot(f'strategy_{n[:3]}'); note('strategy', n)
                        for q in 200, 248, 296:
                            e.move(q, 342); time.sleep(.2); e.click(); time.sleep(.8); e.shot(f'strategy_{n[:3]}_{q}')
                            for r in 200, 248, 296, 344: e.move(r, 342); time.sleep(.2); e.click(); time.sleep(.8); e.shot(f'strategy_{n[:3]}_{q}_{r}'); e.click(True); time.sleep(.4)
                            for _ in range(2): e.click(True); time.sleep(.4)
                    e.move(344, 342); time.sleep(.2); e.click(); time.sleep(.6); e.click(); time.sleep(.6)
                else: click()
            else: now = f, pos; click()
            if now != last: last, moved = now, time.time()
            elif os.environ.get('AUTOEXEC') and time.time() - moved > 2 and time.time() - swapped > 2 and e.data(0x6ae, 1)[0] - 0x50 != inside:   # played from disk images: another disk is asked for (06AE = its number)
                want = e.data(0x6ae, 1)[0] - 0x50; swapped = time.time(); e.shot(f'swap_{len(seen):04d}_{want + 1}')
                if want in (1, 2): inside = want; note('swap', *map(str, last), want + 1, e.menu('B/Swap')); time.sleep(1); click()
            elif time.time() - moved > (900 if now[0] == 'battle' else 120): why = 'stuck'; break
    finally:
        try:
            if why == 'stuck':                                                  # does the game still count time, take the pointer?
                for _ in range(4): note('state', e.pointer(), e.data(0x1fdf, 8).hex(), e.data(0x1d98, 8).hex(), e.data(0x1f3d, 4).hex()); time.sleep(.3)
            e.shot('end'); note('end', why, *[str(v) for v in last or ()])
        finally: e.stop()
    print(f'{name}: {why} at {last} after {(time.time() - t0) / 60:.1f} minutes; {len(seen)} commands reached')
def earlier(names):
    """how often each menu item was chosen in earlier runs (one choice there counts little: what never was chosen comes first)"""
    c = collections.Counter()
    for n in names:
        for l in open(os.path.join(game.ROOT, 'captures', 'runs', n, 'auto.log'), encoding='utf-8'):
            r = json.loads(l)
            if r[1] == 'choose' and r[2] != 'START.BIN': c[r[2], r[3], r[4]] += 1
    return c
def limited(e, word):
    """is this battle won by lasting a number of turns?"""
    tac = e.ram + word(0x26fd) * 16; at = struct.unpack('<H', e.read(tac, 2))[0]; return e.read(tac + at, 1)[0] & 2
def report(names):
    got = set()
    for n in names:
        for l in open(os.path.join(game.ROOT, 'captures', 'runs', n, 'auto.log'), encoding='utf-8'):
            r = json.loads(l)
            if r[1] == 'at': got.add((r[2], r[3]))
    total = reached = 0
    for n in game.scripts():
        cs = [s for s, op, _ in commands(os.path.join(game.WORK, 'en'), n)[1] if op == 0x18]; g = sum((n, s) in got for s in cs); total += len(cs); reached += g
        if cs: print(f'{n[:-4]:9} {g:4} of {len(cs):4}' + ('' if g else '   not reached'))
    print(f'all: {reached} of {total} dialogue texts')
if __name__ == '__main__':
    if sys.argv[1] == 'report': report(sys.argv[2:])
    else: play(sys.argv[1], sys.argv[2], (sys.argv[3:] + [os.path.join(game.WORK, 'en')])[0], float((sys.argv[4:] + [55])[0]), sys.argv[5:])
