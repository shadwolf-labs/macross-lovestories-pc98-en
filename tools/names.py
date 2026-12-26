"""The glossary. text/names.tsv is the only place where names are changed (group, Japanese, English, mark, remark).
    python -X utf8 tools/names.py -> checks them (each fits its room, none missing in the game's lists) and writes docs/GLOSSARY.md and
                                     docs/names.html (the same list for the user to read in a browser)"""
import html, os, re
import game, tables

GROUPS = dict(PEOPLE='People: the Macross crew', STORY2="People of the second story (Kei's)", SHORT='Short forms and unnamed people', ENEMY='The Zentradi and Meltrandi', TERM='Macross words',
              LOCATION='Places and ships in the story', CHOICE='Rooms and menu words', EPISODE='Chapter titles', RANK='Ranks', SQUAD='Squadrons', PILOT='Pilots in the battle lists',
              UNIT='Aircraft and ships in battle', TYPE='Types of ships', WEAPON='Weapons', PLACE='Battlefields')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load():
    with open(os.path.join(ROOT, 'text', 'names.tsv'), encoding='utf-8') as f:
        return [(l.rstrip('\n').split('\t') + ['', ''])[:5] for l in f if l.strip() and l[0] != '#']

def check(names):
    """-> list of faults"""
    english = {(g, j): e for g, j, e, *_ in names}; bad = []
    if len(english) != len(names): bad.append('a name is listed twice')
    for t in dict.fromkeys(tables.texts()):
        if t.place not in ('RANK', 'SQUAD', 'PILOT', 'UNIT', 'TYPE', 'WEAPON', 'PLACE'): continue
        if not re.search('[\u3041-\u30ff\u3400-\u9fff\uff66-\uff9f]', t.text) or t.text.startswith('ｪｪ') or t.text == 'ﾝﾝ': continue
        e = english.get((t.place, t.text))
        if e is None: bad.append(f'missing: {t.place} {t.text}')
        elif len(e) > t.room: bad.append(f'too long: {t.place} {e} ({len(e)} of {t.room})')
        elif not e.isascii(): bad.append(f'not plain letters: {e}')
    return bad

if __name__ == '__main__':
    names = load(); bad = check(names); print(len(names), 'names,', len(bad), 'faults', *bad, sep='\n  ')
    md = ['# Glossary (made by tools/names.py from text/names.tsv: change names there)',
          'State: accepted by the user 2026-12-25, main names checked with the Macross Compendium (macross.anime.net). **?** = our own reading, no outside source.']
    page = []
    for g, title in GROUPS.items():
        rows = [n for n in names if n[0] == g]
        md += ['', f'## {title}', '| Japanese | English | | Remark |', '|---|---|---|---|'] + [f'| {j} | {e} | {m} | {r} |' for _, j, e, m, r in rows]
        page.append(f'<h2>{html.escape(title)}</h2><table>' + ''.join(
            f'<tr class="{"ask" if m == "!" else "own" if m else ""}"><td class=e>{html.escape(e)}</td><td class=j lang=ja>{html.escape(j)}</td><td>{m}</td><td class=r>{html.escape(r)}</td></tr>'
            for _, j, e, m, r in rows) + '</table>')
    with open(os.path.join(ROOT, 'docs', 'GLOSSARY.md'), 'w', encoding='utf-8', newline='\n') as f: f.write('\n'.join(md) + '\n')
    with open(os.path.join(ROOT, 'docs', 'names.html'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('''<!DOCTYPE html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width"><title>Macross Skull Leader: names</title>
<style>:root{color-scheme:light dark}body{font:16px/1.45 system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem}h2{margin:2rem 0 .4rem;font-size:1.15rem}
table{border-collapse:collapse;width:100%}td{padding:.25rem .6rem;border-bottom:1px solid #8884;vertical-align:top}.e{font-weight:600;width:32%}.j{width:28%}.r{opacity:.75}
.ask{background:#e8a20040}.own{background:#3b82f620}.k{padding:.1rem .5rem}</style><h1>Names for the English version</h1>
<p>These are suggestions. Tell me only the ones you want changed.</p>
<p><span class="k ask">!</span> please look at this one &nbsp; <span class="k own">?</span> my own reading of the Japanese name; I found no official spelling &nbsp; unmarked: known Macross name or plain translation</p>''' + ''.join(page) + '</html>')
