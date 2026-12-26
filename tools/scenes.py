"""The Japanese script in reading order for translating: work/scenes/<story><chapter>.tsv (H01 .. = Hikaru, K01 .. = Kei, X = menus, endings, the rest).
Columns: file, position, kind (say / menu / name), speaker, how often this text occurs in the whole game, Japanese. Order in a chapter: opening story (SN),
rooms (H01_R01 ..), battle events (EV). Speakers are recognised with text/names.tsv and OTHERS; every other command-19 text is "menu": menu lines,
place and chapter titles, and the subtitles under Zentradi speech.
    python -X utf8 tools/scenes.py"""
import collections, os, re, unicodedata
import game, names

OTHERS = 'アルバイト ウエイトレス 司会者 観客 ホステス 店員 映画監督 記者団 アナウンス ゼントラーディ兵士 ゼントラーディ兵 メルトランディ兵士 メルトランディ兵 グローバル准将 出智圭 リアンナ・シーレッチ ブリタイ司令 伊集院義一 マックス ディーヴァーミル'.split()

def plain(t): return re.sub(r'\s|<..>', '', unicodedata.normalize('NFKC', t)).replace('-', 'ー').replace('−', 'ー')

def chapter(n):
    m = re.match(r'(?:SN|EV)([HK])_?(\d+)|([HK])(\d+)_', n)
    return (m[1] or m[3]) + f'{int(m[2] or m[4]):02}' if m else 'X'

def order(n): return ('SN' != n[:2], 'EV' == n[:2], n)

def main():
    known = {plain(j) for g, j, *_ in names.load() if g in ('PEOPLE', 'STORY2', 'ENEMY')} | {plain(x) for x in OTHERS}
    def person(t): return len(plain(t)) > 1 and any(plain(t) == k or plain(t) in re.split('・', k) or k.endswith(plain(t)) for k in known) or plain(t) == '圭'
    rows = collections.defaultdict(list); count = collections.Counter()
    with open(os.path.join(game.WORK, 'script.tsv'), encoding='utf-8') as f:
        for l in f:
            v, n, p, kind, text = l.rstrip('\n').split('\t'); rows[v, n].append((int(p), kind, text)); count[kind, text] += 1
    out = collections.defaultdict(list); total = 0
    for (v, n), rs in sorted(rows.items(), key=lambda x: (x[0][0], order(x[0][1]))):
        rs.sort(key=lambda r: r[0]); who = ''
        for i, (p, kind, text) in enumerate(rs):
            total += 1
            if kind == 'say': k = 'say'
            elif i + 1 < len(rs) and rs[i + 1][1] == 'say' and person(text): k, who = 'name', text.strip()
            else: k = 'menu'
            out[chapter(n)].append((n + ('' if v == 'ja' else ' (CD)'), p, k, who if k == 'say' else '', count[kind, text], text))
    d = os.path.join(game.WORK, 'scenes'); os.makedirs(d, exist_ok=True)
    for c, rs in out.items():
        with open(os.path.join(d, c + '.tsv'), 'w', encoding='utf-8') as f: f.writelines('\t'.join(map(str, r)) + '\n' for r in rs)
        print(c, len({r[0] for r in rs}), 'files', len(rs), 'texts', sum(len(re.sub(r'\\CO\d\d\\|\\..|\s', '', r[5])) for r in rs if r[2] == 'say'), 'characters')
    print(sum(map(len, out.values())), 'of', total, 'texts written')

if __name__ == '__main__': main()
