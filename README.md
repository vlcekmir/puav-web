# PUAV – web Platformy udržitelné audiovize

Statický web pro **puav.cz**. Web nemá databázi, administraci ani serverový kód: tvoří ho jen HTML, CSS, obrázky a PDF.

## Co kde je

```
docs/                               ← samotný web (to se publikuje)
  index.html                        Domů
  jak-natacet-udrzitelne/           Jak natáčet udržitelně
  proc-natacet-udrzitelne/          Proč natáčet udržitelně
  druhy-zivot-filmoveho-dreva/      Návod: Druhý život filmového dřeva
  kratkodobe-pripojeni-k-siti/      Návod: Krátkodobé připojení k elektrické síti
  storytelling/                     Storytelling
  o-platforme/                      O Platformě
  en/                               anglická verze (všech 7 stránek, generuje nastroje/preklad-en/build_en.py)
  404.html                          stránka „nenalezeno“
  ke-stazeni/                       PDF ke stažení
  assets/img/                       obrázky a loga
  assets/css/puav.css               písmo, efekty po najetí myší, mobilní úpravy
  assets/js/puav.js                 filtr Principů, rozbalovací komentář, kontaktní formulář
  sitemap.xml, robots.txt           pro vyhledávače
obsah/aktuality.json                aktuality (zdroj pro „Co je nového“ a „Co se událo“)
nastroje/aktuality.py               vloží aktuality do stránek (CZ i EN)
nastroje/preklad-en/                generátor anglické verze a překladové slovníky
pracovni/                           pracovní verze, které se nepublikují (např. GDPR)
nastroje/prevod-z-claude-design/    jednorázové skripty, kterými se web převedl z exportu Claude Design
```

Vzhled je většinou zapsaný přímo u prvků (atribut `style`), tak jak vznikl v Claude Design.
Hlavička, patička a kontaktní sekce jsou na každé stránce zvlášť. Při jejich změně je potřeba upravit všech 7 stránek a `404.html`.

## Jak web upravovat

Obsah se upravuje přímo v souborech ve složce `docs/`. Jsou dvě cesty:

1. **S Claude:** otevřete [claude.ai/code](https://claude.ai/code) s tímto repozitářem a popište změnu.
   Claude upraví soubory, ukáže náhled a po vašem schválení změnu uloží (commit + push).
   Do minuty je změna na webu.
2. **Ručně na GitHubu:** otevřete soubor, klikněte na ikonu tužky, upravte a uložte (Commit changes).

Každá změna se ukládá jako verze. Cokoli jde vrátit zpět.

### Aktuality

Aktuality se píšou jen jednou, do `obsah/aktuality.json`. Skript je pak vloží na dvě místa:
- **úvodní stránka**, „Co je nového“: 3 nejnovější (počet určuje `na_uvodni_strance`);
- **O Platformě**, „Co se událo“: všechny, od nejnovější.

Po úpravě souboru je potřeba spustit `python3 nastroje/aktuality.py` (stačí Python 3). S Claude to proběhne automaticky.
Obsah mezi značkami `<!-- AKTUALITY:START -->` a `<!-- AKTUALITY:END -->` v HTML se při spuštění přepíše, needitujte ho ručně.

Jedna aktualita:

```json
{
  "datum": "2026-06-15",
  "datum_text": "15. června 2026",
  "stitek": "Vzdělávání",
  "nadpis": "FAMU otevírá kurzy udržitelnosti v audiovizi",
  "text": "Bezplatné kurzy zaměřené na …",
  "odkaz": { "text": "Více ↗", "url": "https://…" },
  "obrazek": { "soubor": "aktualita-famu.png", "popis": "FAMU", "styl": "logo", "pozadi": "rgb(225, 34, 49)" }
}
```

- `datum` (RRRR-MM-DD) určuje pořadí; `datum_text` je to, co se zobrazí (může být i rozsah „23.–28. září 2026“).
- `odkaz` je nepovinný. Odkaz v rámci webu se píše od lomítka, např. `/jak-natacet-udrzitelne/#principy`. Odkaz se běžně přidá za text; má-li stát uprostřed věty, napište do textu značku `{odkaz}` (např. „Záznam je dostupný {odkaz}.“ a `"text": "zde"`).
- `obrazek` je nepovinný (bez něj se ukáže logo PUAV). Soubor patří do `docs/assets/img/`. Styly:
  `foto` (vyplní okénko 3 : 2, na mobilu 16 : 9; `pozice` = výřez, např. `"50% 25%"` posune výřez nahoru), `logo` (na barevném pozadí `pozadi`), `dokument` (náhled stránky se stínem).

**Pravidla, aby web zůstal v pořádku:**
- Nové obrázky zmenšete na nejvýš dvojnásobek velikosti, ve které se zobrazují (fotky do ~300 kB, JPEG).
- Nové PDF patří do `docs/ke-stazeni/` a odkazuje se na ně běžným odkazem.
- Nová stránka = nová složka s `index.html`, odkaz v navigaci všech stránek a záznam v `sitemap.xml`.

## Nasazení

Web běží na **GitHub Pages** (zdarma, HTTPS automaticky). Nastavení repozitáře: *Settings → Pages → Deploy from a branch → `main` / `docs`*.

### Pro správce domény puav.cz

Aby doména puav.cz ukazovala na web, je potřeba v DNS:

1. **Zrušit současné přesměrování** puav.cz → greenfilming.cz.
2. Pro **puav.cz** nastavit záznamy:

   | Typ  | Hodnota |
   |------|---------|
   | A    | 185.199.108.153 |
   | A    | 185.199.109.153 |
   | A    | 185.199.110.153 |
   | A    | 185.199.111.153 |
   | AAAA | 2606:50c0:8000::153 |
   | AAAA | 2606:50c0:8001::153 |
   | AAAA | 2606:50c0:8002::153 |
   | AAAA | 2606:50c0:8003::153 |

3. Pro **www.puav.cz** nastavit `CNAME` na `vlcekmir.github.io`.
4. **MX a další záznamy pro e-mail (@puav.cz) nechat beze změny.** Mění se jen A/AAAA a www.
5. Doporučeno: ověřit doménu v nastavení GitHub účtu (*Settings → Pages → Add a domain*). GitHub k tomu vygeneruje jeden TXT záznam.
   Ověření chrání doménu proti zneužití.

Pak se v *Settings → Pages* zadá vlastní doména `www.puav.cz` (hlavní adresa webu; puav.cz na ni přesměrovává) a zapne *Enforce HTTPS*. Certifikát vydá GitHub automaticky.
Dokumentace: [Managing a custom domain for your GitHub Pages site](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site).

**greenfilming.cz** (spravuje TV Nova): ideálně trvalé přesměrování (HTTP 301) na `https://www.puav.cz/`.

## Otevřené body v obsahu

- Galerie „Takhle to vypadá na place“ (Domů) je dočasně skrytá (atribut `hidden` u `<section id="galerie">`). Šest míst pro fotky je v kódu označeno komentářem `<!-- FOTO … -->`.
- Odkaz „Vyplnit Závěrečnou zprávu ↗“ (Jak natáčet udržitelně) vede na `ODKAZ-NA-GOOGLE-FORM`. Chybí adresa Google formuláře.
- Kontaktní formulář otevírá e-mailového klienta (mailto). Odesílání bez e-mailového klienta by vyžadovalo formulářovou službu.
