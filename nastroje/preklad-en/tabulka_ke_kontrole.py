"""Vytvoří pracovni/preklad-en-ke-kontrole.csv: přehled „česky → anglicky“ pro korektora (otevře se v Excelu).

Spuštění z kořene repozitáře:  python3 nastroje/preklad-en/tabulka_ke_kontrole.py
"""
import csv
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_en as F  # noqa: E402

B = F.B
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGES = [('Domů / Home', 'index.html'), ('Jak natáčet udržitelně / How to film sustainably', 'jak-natacet-udrzitelne/index.html'),
         ('Proč natáčet udržitelně / Why film sustainably', 'proc-natacet-udrzitelne/index.html'), ('Storytelling', 'storytelling/index.html'),
         ('Návod: dřevo / Guide: timber', 'druhy-zivot-filmoveho-dreva/index.html'),
         ('Návod: přípojky / Guide: grid connection', 'kratkodobe-pripojeni-k-siti/index.html'),
         ('O Platformě / About the Platform', 'o-platforme/index.html')]
ATTRS = re.compile(r'\b(alt|aria-label|title|placeholder)="([^"]*)"')

rows, seen = [], set()
for name, f in PAGES:
    s = open(os.path.join(REPO, 'docs', f), encoding='utf-8').read()
    s = re.sub(r'<!-- AKTUALITY:START -->.*?<!-- AKTUALITY:END -->', '', s, flags=re.S)
    s = re.sub(r'<details class="principy-item".*?</details>', '', s, flags=re.S)
    key = [k for k, v in F.PAGES.items() if v[0] == f][0]
    rows.append((name, 'titulek stránky', html.unescape(re.search(r'<title>(.*?)</title>', s).group(1)), F.PAGES[key][3]))
    rows.append((name, 'popis pro vyhledávače', html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s).group(1)), F.PAGES[key][4]))
    body = re.sub(r'<script.*?</script>|<style.*?</style>|<!--.*?-->', '', s[s.find('<body'):], flags=re.S)
    for piece in re.split(r'(<[^>]+>)', body):
        items = [('popis obrázku / přístupnost', v) for a, v in ATTRS.findall(piece)] if piece.startswith('<') else [('text', piece)]
        for kind, t in items:
            k = B.norm(t)
            if k and k not in seen and re.search(r'[A-Za-zÀ-ž]', k) and k in B.T and B.T[k] != k:
                seen.add(k)
                rows.append((name, kind, k, B.T[k]))
for num, (t, b) in B.POINTS.items():
    rows.append(('Principy – body (z oficiálního EN PDF)', 'bod ' + num, '', t + ' — ' + b))
for a in json.load(open(os.path.join(REPO, 'obsah', 'aktuality.json'), encoding='utf-8'))['aktuality']:
    e = a.get('en', {})
    for fld in ('datum_text', 'stitek', 'nadpis', 'text'):
        rows.append(('Aktuality / News', 'aktualita: ' + fld, a[fld], e.get(fld, '')))
    if a.get('odkaz'):
        rows.append(('Aktuality / News', 'aktualita: odkaz', a['odkaz']['text'], e.get('odkaz', '')))
    if a.get('obrazek'):
        rows.append(('Aktuality / News', 'aktualita: popis obrázku', a['obrazek'].get('popis', ''), e.get('popis', '')))

out = os.path.join(REPO, 'pracovni', 'preklad-en-ke-kontrole.csv')
with open(out, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh, delimiter=';')
    w.writerow(['Stránka', 'Typ', 'Česky', 'Anglicky (návrh)', 'Poznámka korektora'])
    for r in rows:
        w.writerow(list(r) + [''])
print(len(rows), 'řádků →', out)
