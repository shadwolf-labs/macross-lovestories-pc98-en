"""Picture of a running test copy from outside, without disturbing it: python -X utf8 tools/peek.py NAME OUT.png (NAME as in captures/runs)"""
import os, subprocess, sys, types
import emu, exe, game
def attach(name):
    q = "Get-CimInstance Win32_Process -Filter \"Name='dosbox-x.exe'\" | ForEach-Object { \"$($_.ProcessId)`t$($_.CommandLine)\" }"
    ps = subprocess.run(['powershell', '-NoProfile', '-Command', q], capture_output=True, text=True).stdout.splitlines()
    pid = next(int(l.split('\t')[0]) for l in ps if os.path.join(emu.RUNS, name, 'run.conf') in l)
    e = emu.Emu.__new__(emu.Emu); e.p = types.SimpleNamespace(pid=pid); e.out = ''; e.ram = None; e.h = emu.k32.OpenProcess(0x1F0FFF, False, pid)
    e.hwnd = [w for w in e.windows() if w[2] >= 640][0][0]; e.img = bytes(exe.unpack(game.original(game.EXE))[0]); e.sig = e.img[emu.SIG:emu.SIG + 0x6c]; return e
if __name__ == '__main__':
    e = attach(sys.argv[1]); e.shot(os.path.abspath(sys.argv[2])[:-4]); e.find(); w = lambda o: int.from_bytes(e.data(o, 2), 'little')
    print('pointer', e.pointer(), 'file', w(0x302e), 'position', w(0x3036), 'turn', w(0x2d82), 'side', w(0x2d84), 'result', w(0x2d88))
