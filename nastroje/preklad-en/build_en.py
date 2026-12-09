"""Anglická verze webu (docs/en/) generovaná z českých stránek a překladových slovníků.

Spuštění z kořene repozitáře:  python3 nastroje/preklad-en/build_en.py
Přepíše docs/en/*/index.html. Na konci vypíše české texty, které ve slovníku chybí (kromě aktualit).
Po spuštění je potřeba ještě:  python3 nastroje/aktuality.py  (anglické aktuality) a  python3 nastroje/verze_assetu.py
"""
import html
import os
import posixpath
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import preklady_zaklad as B  # noqa: E402  (překlady T, body Principů POINTS, pomocné funkce)
from preklady_doplnek import T2  # noqa: E402

B.T.update(T2)
B.T.update({
    '174 437 t CO₂e': '174,437 t CO₂e',
    'Zapojte se do Platformy': 'Join the Platform',
})
B.KEEP |= {'PRE', 'ČEZ', 'EG.D', 'Praha-Vestec', 'Pramenná 3', 'Brno (Modřice)', 'U vlečky 592', 'Ostrava-Orlová', 'Lazecká 35',
           'Kaznějov u Plzně', 'K cementárně 536', 'Jeníkov u Duchcova', 'mojekrono.cz/recyklace ↗', 'adam@planetacollective.cz',
           'Príbehy a obrazy sveta, ktorý meníme: Príručka climate storytellingu pre tvorcovstvo v audiovízii', 'Česká verze'}

ROOT, BASE = B.ROOT, B.BASE
PAGES = {
    'home': ('index.html', '/', '/en/', B.SITE_EN,
             'PUAV, the Czech Platform for Sustainable Audiovisual Production: know-how, the Principles of Sustainable Filmmaking and practical tools for the Czech audiovisual industry.'),
    'principles': ('jak-natacet-udrzitelne/index.html', '/jak-natacet-udrzitelne/', '/en/principles/',
                   'How to film sustainably – a step-by-step guide | PUAV',
                   'The complete Principles of Sustainable Filmmaking, a step-by-step guide and practical guides for specific situations on set.'),
    'why': ('proc-natacet-udrzitelne/index.html', '/proc-natacet-udrzitelne/', '/en/why-film-sustainably/', 'Why film sustainably | PUAV',
            'Data on the impact of audiovisual production, answers to the most common concerns from practice and what content itself can do.'),
    'timber': ('druhy-zivot-filmoveho-dreva/index.html', '/druhy-zivot-filmoveho-dreva/', '/en/second-life-of-film-timber/',
               'A second life for film timber – a guide to recycling sets | PUAV',
               'When sets have served their purpose, their story does not have to end in a landfill. A guide from checking the material to a confirmation you can use in your Final Report.'),
    'grid': ('kratkodobe-pripojeni-k-siti/index.html', '/kratkodobe-pripojeni-k-siti/', '/en/temporary-grid-connection/',
             'Temporary connection to the electricity grid – a guide for filmmakers | PUAV',
             'A guide for filmmakers: how to connect to the grid on location instead of using a generator. Procedures, prices and lead times at PRE, ČEZ and EG.D.'),
    'storytelling': ('storytelling/index.html', '/storytelling/', '/en/storytelling/', 'Storytelling – climate storytelling | PUAV',
                     'Climate storytelling is a creative lens that helps capture a changing world naturally across genres. Tips, data and opportunities for creators.'),
    'about': ('o-platforme/index.html', '/o-platforme/', '/en/about/', 'About the Platform | PUAV',
              'PUAV is an open industry platform connecting producers, directors, broadcasters, professional associations, film schools and sustainability experts.'),
}
B.CZ2EN.clear()
B.CZ2EN.update({v[1]: v[2] for v in PAGES.values()})

FOOTER_CZ_RE = re.compile(r'Web provozují Asociace producentů v&nbsp;audiovizi.*?vložka&nbsp;10581\.', re.S)
FOOTER_EN = 'This website is operated by the Audiovisual Producers’ Association (APA) and TV Nova.'


def build(key):
    cz_file, cz_path, en_path, title, desc = PAGES[key]
    s = open(ROOT + cz_file, encoding='utf-8').read()

    if key == 'principles':
        def point(m):
            d = m.group(0)
            num = re.search(r'<summary[^>]*><span[^>]*>([\d.]+)</span>', d).group(1)
            t, body = B.POINTS[num]
            d = re.sub(r'(<summary[^>]*><span[^>]*>[\d.]+</span><span[^>]*>)(.*?)(</span>)', lambda x: x.group(1) + html.escape(t, quote=False) + x.group(3), d, count=1)
            d = re.sub(r'(</summary><div[^>]*><p[^>]*>)(.*?)(</p>)', lambda x: x.group(1) + html.escape(body, quote=False) + x.group(3), d, count=1, flags=re.S)
            return d
        s = re.sub(r'<details class="principy-item".*?</details>', point, s, flags=re.S)
        cz_card = re.search(r'    <a href="\.\./ke-stazeni/principy-udrzitelneho-nataceni-cz\.pdf"[^>]*>.*?</a>\n', s, re.S).group(0)
        en_card = re.search(r'    <a href="\.\./ke-stazeni/principles-sustainable-filmmaking-en\.pdf"[^>]*>.*?</a>\n', s, re.S).group(0)
        s = s.replace(cz_card + en_card, en_card + cz_card)
    if key == 'about':
        a = re.search(r'<a href="\.\./ke-stazeni/memorandum-cz\.pdf"[^>]*>.*?</a>', s, re.S).group(0)
        b = re.search(r'<a href="\.\./ke-stazeni/memorandum-en\.pdf"[^>]*>.*?</a>', s, re.S).group(0)
        s = s.replace(a, '@@A@@').replace(b, a).replace('@@A@@', b)

    # contact section: advice box + social links (no "Join the Platform"), as agreed for the English version
    i = s.find('<section id="kontakt"')
    j = s.find('</section>', i) + len('</section>')
    k = s[i:j]
    a = k.find('<h2')
    b2 = k.find('</div>', k.find('</a>', k.find('</button>'))) + len('</div>')
    k = k[:a] + k[b2:]
    k = k.replace('display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 44px; align-items: start;" class="r5"', 'max-width: 640px;"', 1)
    f0 = k.find('<div style="display: flex; align-items: center; gap: 14px; flex-wrap: wrap; margin-top: 34px;">')
    f1 = k.find('</div>', k.find('</div>', k.find('Instagram', f0)) + 6) + len('</div>')
    follow = k[f0:f1].replace('margin-top: 34px;', 'margin-top: 28px;')
    k = k[:f0] + k[f1:]
    box_end = k.rfind('</div>', 0, k.rfind('</div>', 0, k.rfind('</div>')))
    k = k[:box_end] + follow + '\n    ' + k[box_end:]
    k = re.sub(r'\n\s*<div>\s*</div>\n', '\n', k, count=1)
    k = re.sub(r'<h3( style="font-size: 19px;[^"]*")>(.*?)</h3>', r'<h2\1>\2</h2>', k, count=1, flags=re.S)
    s = s[:i] + k + s[j:]

    # navigation: same items as Czech; the EN switch becomes CZ
    s = re.sub(r'<a href="[^"]*" lang="en" hreflang="en" aria-label="English version"[^>]*>EN</a>', '<!--LANG-->', s, count=1)

    # footer: English logo, English PDF, short operator sentence
    s = s.replace('width="300" height="68" src="assets/img/puav-logo-paticka.png"', 'width="398" height="68" src="assets/img/puav-logo-paticka-en.png"')
    s = s.replace('width="300" height="68" src="../assets/img/puav-logo-paticka.png"', 'width="398" height="68" src="../assets/img/puav-logo-paticka-en.png"')
    s = s.replace('ke-stazeni/principy-udrzitelneho-nataceni-cz.pdf" download="Principy udrzitelneho nataceni CZ.pdf" style="font-size: 13px',
                  'ke-stazeni/principles-sustainable-filmmaking-en.pdf" download="Principles of Sustainable Filmmaking in the Czech Republic EN.pdf" style="font-size: 13px')
    s = FOOTER_CZ_RE.sub(FOOTER_EN, s)
    s = re.sub(r'href="([./]*)ke-stazeni/principy-udrzitelneho-nataceni-cz\.pdf" download="Principy udrzitelneho nataceni CZ\.pdf"(?=[^>]*>Stáhnout)',
               r'href="\1ke-stazeni/principles-sustainable-filmmaking-en.pdf" download="Principles of Sustainable Filmmaking in the Czech Republic EN.pdf"', s)

    # head
    head_end = s.find('</head>')
    head, body = s[:head_end], s[head_end:]
    head = head.replace('<html lang="cs">', '<html lang="en">')
    head = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', head)
    head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', head)
    head = re.sub(r'<link rel="alternate" hreflang[^>]*>\n', '', head)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{BASE}{en_path[1:]}">\n'
                  f'<link rel="alternate" hreflang="cs" href="{BASE}{cz_path[1:]}">\n<link rel="alternate" hreflang="en" href="{BASE}{en_path[1:]}">', head)
    head = head.replace('content="PUAV – Platforma udržitelné audiovize"', f'content="{B.SITE_EN}"')
    head = head.replace('<meta property="og:locale" content="cs_CZ">', '<meta property="og:locale" content="en_GB">')
    head = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{title}">', head)
    head = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{desc}">', head)
    head = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{BASE}{en_path[1:]}">', head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>\n', '', head, flags=re.S)
    s = head + body

    s = B.rewrite_urls(s, cz_path, en_path)
    s = B.translate_html(s, key)
    lang_href = (posixpath.relpath(cz_path, en_path) + '/').replace('//', '/')
    # tlačítko v hlavičce: „Contact“ (rozhodnutí pro anglickou verzi); jinde „Zapojte se“ = „Get involved“
    ni = s.find('<nav id="hlavni-navigace"'); nj = s.find('</nav>', ni)
    nav = s[ni:nj]; li = nav.rfind('>Get involved</a>')
    if li > 0:
        s = s[:ni] + nav[:li] + '>Contact</a>' + nav[li + len('>Get involved</a>'):] + s[nj:]
    s = s.replace('<!--LANG-->', f'<a href="{lang_href}" lang="cs" hreflang="cs" aria-label="Česká verze" style="{B.LANG_LINK_STYLE}">CZ</a>')
    return s


if __name__ == '__main__':
    for key in PAGES:
        out = build(key)
        dst = ROOT + PAGES[key][2][1:] + 'index.html'
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'w', encoding='utf-8').write(out)
        print('written', dst)
    for w, k in sorted(B.missing):
        if 'AKTUALITY' in w:
            continue
        print('MISSING', w, '|', k[:140])
