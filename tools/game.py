import glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); WORK = os.path.join(ROOT, 'work')
ZIPS = sorted(glob.glob(os.path.join(ROOT, 'Macross 3 - *.zip')))          # one per disk; never written
PACK = os.path.join(os.path.dirname(ROOT), 'Macross Skull Leader Complete Pack')   # the bigger sister project: read only
EXE = 'MAC3.EXE'
def original(name, version='ja'): return repair(name, open(os.path.join(WORK, version, name), 'rb').read())
def scripts():
    """names of the scene scripts: every .BIN except tables and battle maps (*SIM.BIN)"""
    return sorted(n for n in os.listdir(os.path.join(WORK, 'ja')) if n.endswith('.BIN') and not n.endswith('SIM.BIN') and not n.startswith(('MAC_DATA', 'BODY_MES', 'CHAR_MES')))
def repair(name, d):
    """S03_C10: a mistake in the original game. Two lines of dialogue were compiled as speaker's names (command 19 instead of 18): the game shows
    garbage there (seen running). They become dialogue, as in the Complete Pack (K06_R02)."""
    if name == 'S03_C10.BIN':
        import re, script
        bad = re.compile(rb'\x19\x14\x40\x01\x00\x00\x0e\x01\x01\x00\x00([^\\\0]+\\CR)\x00([^\\\0]+\\HA\\CL)\x00', re.S)
        return script.replace_raw(d, bad, lambda m: b'\x18\x02' + m.group(1) + m.group(2) + b'\\E')
    return d
