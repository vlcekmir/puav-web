"""Build the English version (docs/en/) from the Czech pages + translations. One-off generator."""
import os
import html
import posixpath
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'docs') + '/'
BASE = 'https://puav.cz/'
SITE_EN = 'PUAV – Czech Platform for Sustainable Audiovisual Production'

# page key: (czech file, czech url path, english url path, title, description)
PAGES = {
    'home': ('index.html', '/', '/en/', SITE_EN,
             'PUAV, the Czech Platform for Sustainable Audiovisual Production: the Principles of Sustainable Filmmaking, practical tools and know-how for the Czech audiovisual industry.'),
    'principles': ('jak-natacet-udrzitelne/index.html', '/jak-natacet-udrzitelne/', '/en/principles/', 'Principles of Sustainable Filmmaking – how to start | PUAV',
                   'The Principles of Sustainable Filmmaking in the Czech Republic: 13 Key Points and 9 Recommended points, and a step-by-step guide to getting started.'),
    'about': ('o-platforme/index.html', '/o-platforme/', '/en/about/', 'About the Platform | PUAV',
              'PUAV is an open industry platform connecting producers, directors, broadcasters, professional associations, film schools and sustainability experts.'),
}
CZ2EN = {'/': '/en/', '/jak-natacet-udrzitelne/': '/en/principles/', '/o-platforme/': '/en/about/'}

T = {
    # header, footer, skip link
    'Menu': 'Menu', 'Domů': 'Home', 'Jak natáčet udržitelně': 'Principles', 'O Platformě': 'About the Platform',
    'Zapojte se': 'Contact', 'Přeskočit na hlavní obsah': 'Skip to main content',
    '© 2026 Platforma udržitelné audiovize': '© 2026 Czech Platform for Sustainable Audiovisual Production',
    'Principy udržitelného natáčení (PDF)': 'Principles of Sustainable Filmmaking (PDF)',
    # contact section
    'Kontakt': 'Contact', 'Zapojte se do Platformy': 'Join the Platform',
    'Členství je otevřené producentům, studiím, školám i jednotlivcům. Přidejte se k organizacím, které udržitelnost v audiovizi řeší společně.':
        'Membership is open to producers, studios, schools and individuals. Join the organisations that are tackling sustainability in the audiovisual industry together.',
    'Chci se přidat': 'I want to join', 'Odebírat newsletter ↗': 'Newsletter (in Czech) ↗', 'Sledujte nás': 'Follow us',
    'Potřebujete poradit? Chcete, abychom pro vás udělali přednášku nebo školení?': 'Need advice? Would you like us to give a talk or training for you?',
    'Ozvěte se — poradíme i bez členství. Od konkrétního natáčení po přednášku pro váš tým, štáb nebo školu.':
        'Get in touch — we are happy to advise, no membership required. From a specific shoot to a talk for your team, crew or school.',
    'manažer PUAV': 'PUAV manager', 'Napsat nám': 'Write to us', 'Kopírovat e-mail': 'Copy e-mail', 'Zkopírovat e-mail': 'Copy e-mail',
    # dialog
    'Kontaktní formulář': 'Contact form', 'Napište nám': 'Write to us', 'Téma': 'Topic',
    'Členství v PUAV': 'PUAV membership', 'Konzultace, přednáška nebo školení': 'Consultation, talk or training',
    'Poradit s konkrétním natáčením': 'Advice on a specific shoot', 'Něco jiného': 'Something else',
    'Jméno a příjmení': 'Full name', 'Organizace nebo projekt': 'Organisation or project', 'Zpráva': 'Message',
    'Odeslat': 'Send', 'Formulář odejde jako e-mail na vlcek@puav.cz.': 'The form is sent as an e-mail to vlcek@puav.cz.',
    'Děkujeme': 'Thank you', 'Zavřít': 'Close', 'Jana Nováková': 'Jane Smith', 'jana@studio.cz': 'jane@studio.com',
    'Nepovinné': 'Optional', 'Co potřebujete? Kdy a kde?': 'What do you need? When and where?',
    # home – hero
    'Platforma udržitelné audiovize': 'Czech Platform for Sustainable Audiovisual Production',
    'Udržitelná audiovize': 'Sustainability', 'v praxi': 'in practice',
    'Propojujeme českou audiovizuální komunitu a převádíme odborné poznatky do praktických nástrojů a společných standardů, aby se udržitelnost stala přirozenou součástí vývoje, výroby i distribuce audiovizuálních děl.':
        'We connect the Czech audiovisual community and turn expert knowledge into practical tools and shared standards, so that sustainability becomes a natural part of the development, production and distribution of audiovisual works.',
    'Stáhnout Principy udržitelného natáčení (PDF)': 'Download the Principles of Sustainable Filmmaking (PDF)',
    'Jak začít': 'How to start',
    'Štáb při natáčení: kamera, světla a technika v hale': 'Film crew at work: camera, lights and equipment in a studio hall',
    # home – principles
    'Principy udržitelného natáčení': 'Principles of Sustainable Filmmaking',
    'Třináct základních bodů udržitelného natáčení': 'Thirteen Key Points of sustainable filmmaking',
    'Principy udržitelného natáčení vznikly ve spolupráci odborníků a organizací napříč českou audiovizí jako dobrovolný a praktický rámec pro snižování dopadů natáčení na životní prostředí a posílení konkurenceschopnosti české audiovize.':
        'The Principles of Sustainable Filmmaking were created by experts and organisations from across the Czech audiovisual industry as a voluntary, practical framework for reducing the environmental impact of filmmaking and strengthening the competitiveness of the Czech audiovisual industry.',
    'Kompletní znění Principů a návody →': 'Full text of the Principles →',
    'Vyškolení producentského týmu': 'Training the production team', 'Připojení do sítě namísto agregátů': 'Grid connection instead of generators',
    'LED osvětlení': 'LED lighting', 'Dobíjecí baterie': 'Rechargeable batteries',
    'Pronájem vozů s emisní třídou EURO 6': 'Renting EURO 6 vehicles', 'Redukce letů': 'Reducing flights',
    'Ubytování se zelenou energií': 'Green-energy accommodation', 'Nakládání s odpady': 'Waste management',
    'Omyvatelné nádobí v cateringu': 'Washable catering utensils', 'Redukce masa a fair trade': 'Less meat and fair trade',
    'Papír a digitalizace': 'Paper and digitalisation', 'Podrobný plán likvidace': 'Detailed disposal plan', 'Závěrečná zpráva': 'Final Report',
    # home – tools
    'Nástroje pro praxi': 'Practical tools', 'Tvoříme, testujeme a sdílíme praktické nástroje': 'We create, test and share practical tools',
    'Nasloucháme producentům, tvůrcům a dalším profesionálům v audiovizi a jejich zkušenosti převádíme do řešení, která společně ověřujeme a zpřístupňujeme celému oboru.':
        'We listen to producers, creators and other audiovisual professionals and turn their experience into solutions that we test together and make available to the whole industry.',
    'Můžete použít': 'Ready to use', 'Hotové nástroje a standardy, které jsou k dispozici právě teď.': 'Tools and standards available right now.',
    'Databáze': 'Database', 'Mapa přípojek a databáze služeb': 'Grid connection map and service database',
    'Produkce často obtížně hledávají síťové přípojení a ověřené služby v okolí natáčení. Ve spolupráci s regionálními filmovými kancelářemi proto vznikla databáze dodavatelů pro odpady, ubytování a catering. Profesionálové tak rychleji najdou vhodné místní řešení a ušetří čas při přípravě projektu.':
        'Productions often struggle to find grid connections and reliable services near their locations. Together with regional film offices, we have therefore created a database of suppliers for waste, accommodation and catering, so that professionals can find suitable local solutions faster and save time when preparing a project.',
    'Přidat místo do mapy': 'Add a location to the map', 'Standard': 'Standard',
    'Produkcím dosud chyběl společný rámec udržitelného natáčení, který by odpovídal podmínkám českého prostředí. Principy nabízejí třináct základních a devět doporučených bodů pro výrobu audiovizuálních děl. Producentům a štábům dávají jasnou orientaci, co zahrnout do příprav, realizace i závěrečného vyhodnocení projektu.':
        'Productions lacked a common framework for sustainable filmmaking suited to Czech conditions. The Principles set out thirteen Key Points and nine Recommended points for the production of audiovisual works, giving producers and crews clear guidance on what to include in pre-production, production and the final evaluation of a project.',
    'Zobrazit Principy': 'View the Principles', 'Reporting': 'Reporting', 'Jednotný reporting Principů': 'Unified reporting on the Principles',
    'Televizní a nezávislé produkce dosud vykazovaly plnění Principů různými způsoby. Od jara 2025 je k dispozici jednotná metodika a společná struktura závěrečné zprávy. Produkcím usnadňuje reporting a umožňuje výsledky porovnávat, vyhodnocovat a využívat pro další zlepšování.':
        'Television and independent productions used to report on the Principles in different ways. Since spring 2025, a unified methodology and a common structure for the final report have been available. This makes reporting easier for productions and allows results to be compared, evaluated and used for further improvement.',
    'Vzdělávání': 'Education', 'Kurzy celoživotního vzdělávání na FAMU': 'Lifelong learning courses at FAMU',
    'Profesionálům až doteď chybělo dostupné vzdělávání, které propojuje udržitelnost s každodenní filmovou praxí. FAMU nově nabízí bezplatné kurzy zaměřené na filmovou produkci, data a reporting i environmentální komunikaci. Účastníci získají praktické znalosti využitelné v projektech a mezinárodně uznávaný mikrocertifikát.':
        'Until now, professionals lacked accessible training linking sustainability with everyday filmmaking practice. FAMU now offers free courses on film production, data and reporting, and environmental communication. Participants gain practical knowledge for their projects and an internationally recognised micro-credential.',
    'Získat více informací': 'More information (in Czech)',
    'Společně připravujeme': 'In development', 'Projekty ve vývoji, kde se můžete zapojit a ovlivnit jejich podobu.': 'Projects in development that you can join and help shape.',
    'Energie': 'Energy', 've fázi testování': 'in testing', 'EcoBox: měření spotřeby na place': 'EcoBox: measuring energy use on set',
    'Produkce často nemají přesná data o spotřebě elektřiny jednotlivých složek štábu. EcoBox, vyvinutý Planet A Collective a Kluci Base, umožňuje živě sledovat spotřebu po departmentech přímo na place. Produkčnímu týmu pomůže správně dimenzovat agregát, posoudit možnost připojení k síti a omezit zbytečnou spotřebu.':
        'Productions often lack accurate data on the electricity consumption of individual departments. EcoBox, developed by Planet A Collective and Kluci Base, allows live monitoring of consumption by department directly on set. It helps the production team size the generator correctly, assess the option of a grid connection and cut unnecessary consumption.',
    'Sociální udržitelnost': 'Social sustainability', 'sběr podnětů': 'collecting input',
    'Pracovní podmínky v české scenáristice': 'Working conditions of Czech screenwriters',
    'O pracovních podmínkách českých scenáristek a scenáristů dosud chybějí systematická data. Připravovaný výzkum mapuje formy spolupráce, příjmy a sociální ochranu. Tvůrcům poskytne podklady pro jednání o férovějších podmínkách a producentům i institucím přesnější obraz o fungování profese. Sdílejte svoji zkušenost:':
        'Systematic data on the working conditions of Czech screenwriters are still missing. Our upcoming research maps forms of collaboration, income and social protection. It will give writers a basis for negotiating fairer conditions and give producers and institutions a more accurate picture of how the profession works. Share your experience:',
    'Podněty': 'Ideas', 'Máte nápad na nové nástroje?': 'Have an idea for a new tool?',
    'Víte, co by vám nebo vašemu týmu usnadnilo práci? Sdílejte s námi svou zkušenost nebo se zapojte do testování vznikajících nástrojů. Vaše podněty nám pomohou tvořit řešení, která odpovídají skutečným potřebám české audiovize.':
        'Do you know what would make work easier for you or your team? Share your experience with us or help test new tools. Your input helps us build solutions that match the real needs of the Czech audiovisual industry.',
    # principles page
    'Jak začít? Návod krok za krokem': 'How to start? A step-by-step guide',
    'Principy jako základ udržitelného natáčení': 'The Principles as a basis for sustainable filmmaking',
    'základních bodů + doporučujících bodů': 'Key Points + Recommended points',
    'Když bod objektivně nelze splnit': 'When a point objectively cannot be met',
    'Nedostupnost služby nebo technologie stačí dostatečně odůvodnit v závěrečné zprávě; bod se pak považuje za splněný.':
        'It is enough to justify the unavailability of a service or technology in the Final Report; the point is then considered met.',
    'Ověřované a průběžně aktualizované': 'Reviewed and regularly updated',
    'Nezávislé odborné vyhodnocení a aktualizace zohledňují globální vývoj i české podmínky.': 'Independent expert evaluation and updates reflect both global developments and Czech conditions.',
    'Zobrazit plné znění všech 13 základních bodů + 9 doporučujících bodů': 'Show the full text of all 13 Key Points + 9 Recommended points',
    'Zobrazit:': 'Show:', 'Jen 13 základních': 'Key Points only (13)', 'Všech 22 bodů': 'All 22 points',
    '1. Znalost udržitelnosti': '1. Sustainability knowledge', '2. Energie': '2. Energy', '3. Doprava a ubytování': '3. Transport and accommodation',
    '4. Materiály a odpady': '4. Materials and waste', '5. Reporting': '5. Reporting',
    '„Vyrobeno v souladu s Principy udržitelného natáčení v ČR“': '“Produced in accordance with the Principles of Sustainable Filmmaking in the Czech Republic”',
    'Splníte-li všech 13 Základních bodů, máte právo tuto formulaci uvést v závěrečných titulcích díla. Splnění se dokládá Závěrečnou zprávou s čestným prohlášením.':
        'If you meet all 13 Key Points, you may use this phrase in the closing credits of the work. Compliance is demonstrated by a Final Report containing an affidavit.',
    'Dobrá zpráva:': 'Good news:',
    'pokud některý Základní bod nelze splnit kvůli nedostupnosti služby nebo technologie a vy to v Závěrečné zprávě uvedete a odůvodníte, považuje se takový bod za splněný.':
        'if a Key Point cannot be met because a service or technology is unavailable, and you state and justify this in the Final Report, the point is considered met.',
    'PDF · CZ': 'PDF · CZ', 'Principy udržitelného natáčení ↓': 'Czech version ↓', 'PDF · EN': 'PDF · EN',
    'Principles: English version ↓': 'Principles of Sustainable Filmmaking ↓',
    'Online formulář': 'Online form', 'Vyplnit Závěrečnou zprávu (brzy)': 'Submit the Final Report (coming soon)',
    'Náhled otázek v PDF připravujeme': 'PDF preview of the questions in preparation', '1 strana': '1 page',
    'Checklist 13 bodů do produkční kanceláře (brzy)': '13-point checklist for the production office (coming soon)',
    'Začít můžete jednoduše – už během přípravy': 'Getting started is simple – already in pre-production',
    'Ve čtyřech krocích vám ukážeme, na co se zaměřit a kde najít podporu. Mnohé z Principů lze přirozeně začlenit do běžných výrobních procesů, zvlášť když se s nimi počítá už při plánování.':
        'In four steps, we show you what to focus on and where to find support. Many of the Principles fit naturally into everyday production processes, especially when they are considered from the planning stage.',
    'Příprava': 'Pre-production',
    'Na začátku stačí určit producenta nebo vedoucího produkce, který se s Principy seznámí a pomůže je promítnout do plánu projektu. Už krátké školení usnadní včasné rozhodování o připojení k síti, dopravě nebo nakládání s materiály.':
        'To begin with, it is enough to appoint a producer or production manager who will get to know the Principles and help build them into the project plan. Even a short training makes it easier to decide in good time about grid connection, transport or handling materials.',
    'Podpora pro začátek:': 'Support to get started:', 'Využít můžete hodinový online seminář': 'You can take the one-hour online seminar',
    'v angličtině,': 'in English, watch a', 'záznam školení': 'recorded training', 'v češtině nebo kurzy celoživotního vzdělávání na': 'in Czech, or join lifelong learning courses at',
    'Natáčení': 'Filming',
    'Během natáčení není potřeba zavádět složitý nový systém. Pomůže určit jednoho člověka, který bude průběžně shromažďovat dostupné podklady – například odečty elektřiny, tankovací a nákupní doklady, počty jídel nebo potvrzení o odvozu odpadu. Závěrečné vyhodnocení pak bude výrazně jednodušší.':
        'There is no need to introduce a complicated new system during filming. It helps to appoint one person to collect the available records as you go – for example electricity meter readings, fuel and purchase receipts, meal counts or waste collection confirmations. The final evaluation will then be much easier.',
    'Nemusíte hledat sami:': 'You don’t have to search alone:', 'V sekci': 'The', 'Návody': 'Guides',
    'najdete mapu přípojných míst, postup krátkodobého připojení k síti i doporučení pro rozmístění košů.':
        'section (in Czech) offers a map of grid connection points, a procedure for temporary grid connection and recommendations for placing waste bins.',
    'Postprodukce': 'Post-production',
    'Možnosti produkce jsou v této fázi užší – a není nutné řešit všechno. Nejjednodušším krokem je při výběru studia nebo dodavatele zjistit, odkud bere energii a jak snižuje dopady svého provozu. I samotná poptávka pomáhá podporovat služby, které se na změnu připravují.':
        'At this stage the production’s options are narrower – and there is no need to solve everything. The simplest step is to ask a studio or supplier, when choosing them, where their energy comes from and how they reduce the impact of their operations. Even asking helps support the services that are preparing for change.',
    'Co máte ve svých rukou:': 'What is in your hands:',
    'Výběr partnera a několik jednoduchých otázek na energii, technologie a provoz studia.': 'Choosing a partner and asking a few simple questions about the studio’s energy, technology and operations.',
    'Závěrečná zpráva shrne, co se podařilo a kde zatím existují překážky. Televize nebo koprodukční partner vám poskytne Jednotný reporting k Principům udržitelného natáčení; nezávislé produkce odevzdávají stejné údaje prostřednictvím APA.':
        'The Final Report summarises what has been achieved and where obstacles remain. Your broadcaster or co-production partner will provide you with the Unified Reporting on the Principles of Sustainable Filmmaking; independent productions submit the same data via APA.',
    'Pokud některý bod nebylo možné splnit kvůli nedostupnosti služby nebo technologie, stačí důvod srozumitelně popsat. Každé takové vysvětlení zároveň pomáhá ukázat, co je potřeba v českém prostředí dále rozvíjet.':
        'If a point could not be met because a service or technology was unavailable, it is enough to describe the reason clearly. Every such explanation also helps show what still needs to be developed in the Czech context.',
    'Proč zprávu vyplňujeme:': 'Why we fill in the report:',
    'Abychom mohli sdílet zkušenosti, porovnávat výsledky a vytvářet lepší podmínky pro další produkce.': 'So that we can share experience, compare results and create better conditions for future productions.',
    # about page
    'Kdo jsme': 'Who we are', 'Propojujeme lidi, poznání a praxi.': 'We connect people, knowledge and practice.',
    'Zástupci členských organizací Platformy udržitelné audiovize na prvním setkání, 25. 1. 2024':
        'Representatives of the Platform’s member organisations at the first meeting, 25 January 2024',
    'Jsme otevřená oborová platforma, která propojuje producenty, režiséry, vysílatele, profesní asociace, filmové školy a odborníky na udržitelnost. Sdílíme ověřené know-how a vytváříme praktické nástroje, databáze a společné standardy, které usnadňují udržitelná rozhodnutí od vývoje námětu přes natáčení až po distribuci. Naším cílem je, aby se udržitelnost stala srozumitelnou a přirozenou součástí profesionální audiovizuální praxe.':
        'We are an open industry platform connecting producers, directors, broadcasters, professional associations, film schools and sustainability experts. We share proven know-how and create practical tools, databases and common standards that make sustainable decisions easier – from developing an idea through filming to distribution. Our goal is for sustainability to become a clear and natural part of professional audiovisual practice.',
    'Zakládající členové': 'Founding members', 'Další členové': 'Other members',
    'AKA (Asociace komunikačních agentur)': 'AKA (Association of Communication Agencies)', 'Asociace provozovatelů kin': 'Association of Cinema Operators',
    'Český rozhlas': 'Czech Radio', 'Kancelář Kreativní Evropa MEDIA': 'Creative Europe Desk CZ – MEDIA', 'Ostravská univerzita': 'University of Ostrava',
    'Státní fond audiovize': 'Czech Audiovisual Fund', 'Univerzita Tomáše Bati ve Zlíně': 'Tomas Bata University in Zlín',
    'Manažer Platformy': 'Platform Manager',
    'je manažerem Platformy udržitelné audiovize od ledna 2025, kdy byla tato funkce zřízena. Koordinuje činnost Platformy a jejích pracovních skupin, které hledají cesty, jak snižovat environmentální dopad filmové a televizní výroby v českém prostředí. Má na starosti Principy udržitelného natáčení, sjednocení reportingu mezi členy a vývoj praktických nástrojů pro štáby a scenáristy. Za PUAV přednáší, moderuje odborné diskuse a jedná s institucemi. Je také zapojen do mezinárodní sítě ASPA (Audiovisual Sustainability Professionals Association).':
        'has been the manager of the Czech Platform for Sustainable Audiovisual Production since January 2025, when the position was established. He coordinates the work of the Platform and its working groups, which look for ways to reduce the environmental impact of film and television production in the Czech context. He is responsible for the Principles of Sustainable Filmmaking, harmonising reporting among members and developing practical tools for crews and screenwriters. He gives talks on behalf of PUAV, moderates expert discussions and liaises with institutions. He is also a member of the international network ASPA (Audiovisual Sustainability Professionals Association).',
    'Vystudoval obor Rozhlasová a televizní dramaturgie a scenáristika na Divadelní fakultě Janáčkovy akademie múzických umění v Brně a Mediální studia a žurnalistika na Masarykově univerzitě. Tamtéž na Ústavu filmu a audiovizuální kultury získal doktorát v programu Obecná teorie a dějiny umění a kultury s disertací z oblasti produkčních studií. Působí jako odborný asistent na katedře sociologie Filozofické fakulty Ostravské univerzity, kde zároveň garantuje studijní program Žurnalistika. Ve výzkumu se zabývá mediálními průmysly z hlediska udržitelnosti v širším smyslu – nejen environmentální, ale i sociální – a to v souvislosti s klimatickou krizí, nástupem umělé inteligence a prekarizací práce.':
        'He studied Radio and Television Dramaturgy and Screenwriting at the Theatre Faculty of the Janáček Academy of Music and Performing Arts in Brno, and Media Studies and Journalism at Masaryk University, where he also earned his doctorate in General Theory and History of Art and Culture at the Department of Film and Audiovisual Culture, with a dissertation in production studies. He is an assistant professor at the Department of Sociology, Faculty of Arts, University of Ostrava, where he also guarantees the Journalism study programme. His research focuses on media industries from the perspective of sustainability in a broader sense – not only environmental but also social – in connection with the climate crisis, the rise of artificial intelligence and the precarisation of work.',
    'Memorandum · 27. září 2024': 'Memorandum · 27 September 2024',
    'Podpis Memoranda na festivalu Serial Killer v Brně, 27. září 2024. Foto: Česká televize': 'Signing of the Memorandum at the Serial Killer festival in Brno, 27 September 2024. Photo: Czech Television',
    'Memorandum pro udržitelný audiovizuální průmysl podepsali klíčoví hráči české audiovize': 'Key players of the Czech audiovisual industry signed a Memorandum for a sustainable audiovisual industry',
    'Na mezinárodním festivalu Serial Killer v Brně podepsalo šest klíčových hráčů české audiovize Memorandum o založení platformy pro udržitelnou audiovizi:':
        'At the Serial Killer international festival in Brno, six key players of the Czech audiovisual industry signed the Memorandum on the Establishment of the Czech Platform for Sustainable Audiovisual Production:',
    'Česká televize': 'Czech Television', 'a': 'and',
    'Podstatné na tom není samotné podepsání dokumentu. Podstatné je, že si ke stolu sedly organizace, které si na trhu běžně konkurují, a shodly se, že udržitelnost nemá být předmětem soutěže. Standardy, data a nástroje mají smysl jen tehdy, když platí pro celý obor.':
        'What matters is not the signing itself. What matters is that organisations that normally compete on the market sat down together and agreed that sustainability should not be a matter of competition. Standards, data and tools only make sense if they apply to the whole industry.',
    'Signatáři se zavázali sjednotit postupy pro snižování dopadů výroby, sdílet zkušenosti, podporovat vzdělávání a vytvořit databázi odpovědných dodavatelů. Platforma zahájila činnost v lednu 2025 a od té doby se rozrostla na 23 členů.':
        'The signatories committed to harmonising procedures for reducing the impact of production, sharing experience, supporting education and creating a database of responsible suppliers. The Platform started its work in January 2025 and has since grown to 23 members.',
    'Memorandum ČJ (PDF) ↓': 'Memorandum CZ (PDF) ↓', 'Memorandum EN (PDF) ↓': 'Memorandum EN (PDF) ↓',
    'Tisková zpráva k podpisu ↗': 'Press release on the signing (in Czech) ↗', 'Přidat se můžete i vy': 'You can join too',
    'Produkce často obtížně hledají síťové přípojení a ověřené služby v okolí natáčení. Díky mapě profesionálové rychleji najdou vhodné místní řešení a ušetří čas při přípravě projektu.':
        'Productions often struggle to find grid connections and reliable services near their locations. With the map, professionals can find suitable local solutions faster and save time when preparing a project.',
    'Návod ke krátkodobému připojení k síti': 'Guide to temporary grid connection (in Czech)',
    'Bezpečnost natáčení': 'Safety on set',
    'Odpovědnost producenta za bezpečnost se vztahuje na všechny osoby, které se na natáčení s jeho vědomím pohybují — nejen na vlastní zaměstnance. Připravované dokumenty shrnují, co v této oblasti ukládá zákon a jak vypadá dobrá praxe v jednotlivých oblastech výroby. Producentům ujasní, za co odpovídají, štábům dají oporu, když upozorní na riziko. Sdílejte zkušenost z praxe:':
        'The producer’s responsibility for safety covers everyone present on set with their knowledge — not only their own employees. The documents in preparation summarise what the law requires in this area and what good practice looks like in individual areas of production. They will clarify what producers are responsible for and give crews support when they point out a risk. Share your experience from practice:',
    # attributes
    'PUAV: Platforma udržitelné audiovize': 'PUAV: Czech Platform for Sustainable Audiovisual Production',
    'Hlavní navigace': 'Main navigation', 'Obsah stránky': 'Page contents',
    'Společná fotografie členů Platformy udržitelné audiovize': 'Group photo of the members of the Czech Platform for Sustainable Audiovisual Production',
    'APA: Asociace producentů v audiovizi': 'APA: Audiovisual Producers’ Association', 'ARAS: Asociace režisérů, scenáristů a dramaturgů': 'ARAS: Association of Directors, Screenwriters and Dramaturgs',
    'Zástupci APA, ARAS, České televize, FAMU, FTV Prima a TV Nova s podepsaným Memorandem na festivalu Serial Killer':
        'Representatives of APA, ARAS, Czech Television, FAMU, FTV Prima and TV Nova with the signed Memorandum at the Serial Killer festival',
    'Miroslav Vlček': 'Miroslav Vlček',
}
for n in range(1, 14):
    T[f'Základní {n}'] = f'Key Point {n}'
T['Doporučující'] = 'Recommended'

# point titles (from the official English Principles, typos corrected) and bodies
POINTS = {
    '1.1': ('Training the production team', 'At a minimum, the producer or production manager of the project will complete an online training course on a European recognised platform such as Albert (in English) of at least one hour. An alternative in Czech is to watch the lecture “Greenfilming in practice – introductory seminar” available on the Greenfilming.cz website. In addition to the video/online training, the producer or production manager will study the Green Filming Manual, which is available on the Greenfilming.cz website. After this training, the producer or the producer’s designated representative should be able to pass on all the information to all the departments so that they can work on sustainability steps continuously from preparation to post-production, collecting the continuous information and passing it on at the end to create a final sustainability report.'),
    '1.2': ('Sustainability consultant', 'It is always recommended to hire a sustainability consultant for the project who is trained for this function, has hands-on experience in filmmaking, and can communicate the various sustainability steps with all crew components to be as effective as possible.'),
    '2.1': ('Grid connection instead of generators', 'The production shall investigate the possibilities of grid connection instead of using a generator and use this connection wherever possible. For filmmaking in Prague, this standard applies even if filming on a single location overnight, as long as the connection is sufficient in capacity and less than 100 m from the location. For filmmaking outside of Prague, the network connection must be used for any filming longer than 3 days at a single location within 100 m of the connection point to the location, if available at that location.'),
    '2.2': ('Renewable energy', 'It is always recommended to investigate renewable energy options on-site at the filming location, while also inquiring about renewable energy from the on-site energy distributor. Renewable energy should also be preferred in offices and other areas during the preparation of the shoot and also during post-production at suppliers (post-production studios).'),
    '2.3': ('LED lighting', 'The production will always give preference to low-energy technologies such as LED lighting and similar lighting, as long as it does not interfere with the creative intent and the lighting is technologically affordable.'),
    '2.4': ('Batteries', 'Wherever technologically possible, the production shall use rechargeable batteries instead of disposable batteries.'),
    '3.1': ('Renting EURO 6 vehicles', 'All vehicles rented directly by the production shall have a minimum EURO 6 emission class. This does not apply to transport used by contractors in the context of their other services (construction, lights, props, etc.).'),
    '3.2': ('EURO 6 vehicles from suppliers', 'The production should as far as possible demand vehicles with at least EURO 6 emission class also from all its suppliers.'),
    '3.3': ('Reducing flights', 'The production shall avoid all domestic and international air traffic if the travel can be covered by train, by a journey no longer than 5 hours. The following order of preference should always be given to the choice of transport: public transport, electric/train – bus – car – plane. Exceptions are last-minute trips due to force majeure or unforeseen events.'),
    '3.4': ('Accommodation', 'The production will always first check the possibility of using certified green energy accommodation in and around the filming location. If such accommodation is not available, it shall, where possible, give priority to accommodation with a clearly defined sustainable strategy.'),
    '4.1': ('Waste management', 'Waste segregation is implemented at each production site during preparation, filming and post-production. Waste is separated according to the site into at least: paper, plastic, mix, metal and glass (a recommended manual for the placement of bins at the filming location is available at www.greenfilming.cz). The production will require contractors to confirm that the sorted waste from the shoot has been delivered to the appropriate waste collection site according to the type of recycling. All electrical equipment, batteries and accumulators from filming will be disposed of in an environmentally friendly manner at designated sites. At the filming location and especially at the catering, the production should always ask for or arrange for the collection of catering waste and subsequent transport to biogas stations. For the catering, the disposal of oil and waste water from the kitchen, as well as the disposal of waste water from washing machines and dishwashers, including the waste water from the costume buses used on location, will be provided in an environmentally friendly manner. Subcontractors, especially special effects (SFX) and construction, will ensure adequate disposal of hazardous waste (paints, thinners, ammunition, explosives, other hazardous substances).'),
    '4.2': ('Catering utensils', 'The production will always insist on washable crockery (e.g. ceramic plates) for the main crew at breakfast and lunch venues (where there is a proper lunch break). At the filming location, the production will provide drinking water from the local tap or through water fountains and dispensers so that the crew can use their own refillable water bottles. If it is necessary to use disposable utensils (e.g. during lunch breaks or for large numbers of extras), disposable plastic utensils will not be used.'),
    '4.3': ('Compostable utensils', 'If a production is able to ensure that compostable utensils are processed afterwards so that they are actually composted, it should always give preference to compostable utensils over other disposable utensil options.'),
    '4.4': ('Reducing meat consumption and promoting fair trade', 'A vegetarian catering option will be available every day. On projects where catering is paid for by the production, a meat-free day will be introduced at least once a week (or 20% of shooting days). The production only offers fair trade coffee and tea. In the case of capsule coffee machines, recyclable/compostable capsules are used.'),
    '4.5': ('Local and seasonal food', 'It is always recommended to work with local and seasonal foods as much as possible and to find out which foods are available around the location. Caterers should research local sources before filming and prepare recipes that work with these foods to minimise imported foods and the consumption of red meat in particular.'),
    '4.6': ('Paper and digitalisation', 'All production documents are primarily distributed digitally and printed only where necessary and only in such a way that the print takes up as few pages as possible (narrow margins, thin font, double-sided printing). Orders, invoices and documents where a digital signature is sufficient are not printed. Printed papers not containing sensitive data are collected for use for printing on the reverse side, sticking receipts, etc.'),
    '4.7': ('Recycled paper', 'All paper products (office paper, envelopes, wipes, toilet paper) should ideally contain at least 90% recycled content.'),
    '4.8': ('Eco-friendly cleaning products', 'Cleaning products in the production office and in individual departments should be certified as environmentally friendly, indicating their natural composition and easy degradability in water.'),
    '4.9': ('Make-up department', 'In the make-up department, reusable products should always be preferred over disposable products, and products in recyclable, compostable or refillable packaging. Unless prevented by technology, environmentally certified, natural or local products are always preferred. Cosmetics tested on animals should be completely eliminated, as should all aerosols.'),
    '4.10': ('Detailed disposal plan', 'During pre-production, a detailed disposal plan for sets, costumes and any materials left over after filming will be prepared for all locations. Emphasis is placed on reusing all materials as much as possible, storing or donating them for further use (including outside the film industry) so that only a minimal amount of material ends up in a landfill at the end of filming.'),
    '5.1': ('Final Report', 'At the end of the shoot, the producer, their designated staff member or sustainability consultant will compile a final report summarising all points met or not met in the form of an affidavit with a justification as to why the points could not be met. The final report template includes a table mapping the points met and a written final report explaining the fulfilment or non-fulfilment of each point.'),
    '5.2': ('Detailed sustainability report', 'It is recommended that a detailed sustainability report is issued after the project end, mapping out the detailed steps including quantified carbon footprint savings, successes and failures achieved, and including detailed photo documentation. This report should then be sent to all those involved in the project.'),
}

LANG_LINK_STYLE = 'font-size: 14px; text-decoration: none; color: rgb(63, 63, 63);'
missing = set()


def norm(t):
    return re.sub(r'\s+', ' ', html.unescape(t).replace(' ', ' ')).strip()


CZECH = re.compile(r'[áčďéěíňóřšťúůýžÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ]')
KEEP = {'in', 'f', '✕', 'E-mail', 'vlcek@puav.cz', 'Storytelling', 'APA', 'ARAS', 'FAMU', 'FTV Prima', 'TV Nova', 'BAFTA albert', 'Mgr. BcA. Miroslav Vlček, Ph.D.',
        'Art Re-Use', "Beginner's Mind", 'BGreen Film', 'CEE Animation', 'FAMO', 'Kluci Base', 'Matěj Kačírek', 'New Era Safety', 'Planet A Collective', 'Studio Beep',
        'Miroslav Vlček', 'Česká televize', 'FTV Prima', 'Kopírovat e-mail', 'EN', 'CZ', 'Česky', 'English'}


def tr(text, where):
    text = re.sub(r'^(?:&nbsp;)+', ' ', text)
    text = re.sub(r'(?:&nbsp;)+$', ' ', text)
    k = norm(text)
    if not k:
        return text
    if k in T:
        lead = text[:len(text) - len(text.lstrip())]
        trail = text[len(text.rstrip()):]
        return lead + html.escape(T[k], quote=False) + trail
    if k in KEEP or not re.search(r'[A-Za-zÀ-ž]', k):
        return text
    if not CZECH.search(k) and k[:1].isupper():
        return text  # proper names / English already
    missing.add((where, k))
    return text


def translate_html(s, where):
    out = []
    for piece in re.split(r'(<[^>]+>)', s):
        if piece.startswith('<'):
            def attr(m):
                name, val = m.group(1), m.group(2)
                k = norm(val)
                if k in T:
                    return f'{name}="{html.escape(T[k])}"'
                if name in ('alt', 'title', 'placeholder', 'aria-label') and k and CZECH.search(k) and k not in KEEP:
                    missing.add((where + ' @' + name, k))
                return m.group(0)
            piece = re.sub(r'\b(alt|aria-label|title|placeholder|value|data-contact)="([^"]*)"', attr, piece)
            out.append(piece)
        else:
            out.append(tr(piece, where))
    return ''.join(out)


def rewrite_urls(s, cz_path, en_path):
    def fix(m):
        attr, url = m.group(1), m.group(2)
        if re.match(r'(https?:|mailto:|#|data:)', url) or url == '':
            return m.group(0)
        path, q, frag = url.partition('#')[0], '', url.partition('#')[2]
        if '?' in path:
            path, q = path.split('?', 1)
            q = '?' + q
        target = posixpath.normpath(posixpath.join(cz_path, path)) + ('/' if path.endswith('/') or path in ('', './', '../') else '')
        target = target.replace('//', '/')
        if target in CZ2EN:
            target = CZ2EN[target]
        rel = posixpath.relpath(target, en_path) + ('/' if target.endswith('/') else '')
        rel = rel.replace('//', '/')
        if rel in ('./', '.'):
            rel = './'
        return f'{attr}="{rel}{q}{"#" + frag if frag else ""}"'
    return re.sub(r'\b(href|src)="([^"]*)"', fix, s)


def build(key):
    cz_file, cz_path, en_path, title, desc = PAGES[key]
    s = open(ROOT + cz_file, encoding='utf-8').read()

    # ---- structural changes on the Czech source ----
    if key == 'home':
        i = s.find('<div id="aktuality">')
        j = s.find('</div>\n    </div>\n  </div>\n  </section>', i)
        assert i > 0 and j > 0
        s = s[:i] + s[j + len('</div>\n'):]  # drop news column
        i = s.find('<!-- Galerie je dočasně skrytá')
        j = s.find('</section>', s.find('<section hidden id="galerie"')) + len('</section>')
        s = s[:i] + s[j:]
    if key == 'principles':
        i = s.find('<section id="navody"')
        j = s.find('</section>', i) + len('</section>')
        s = s[:i] + s[j:]
        s = re.sub(r'\s*<a href="#navody"[^>]*>Praktické návody</a>', '', s)
        s = s.replace('href="#navody"', 'href="CZNAVODY" lang="cs"')
        # points: titles, labels, bodies
        def point(m):
            d = m.group(0)
            num = re.search(r'<summary[^>]*><span[^>]*>([\d.]+)</span>', d).group(1)
            title, body = POINTS[num]
            d = re.sub(r'(<summary[^>]*><span[^>]*>[\d.]+</span><span[^>]*>)(.*?)(</span>)', lambda x: x.group(1) + html.escape(title, quote=False) + x.group(3), d, count=1)
            d = re.sub(r'(</summary><div[^>]*><p[^>]*>)(.*?)(</p>)', lambda x: x.group(1) + html.escape(body, quote=False) + x.group(3), d, count=1, flags=re.S)
            return d
        s = re.sub(r'<details class="principy-item".*?</details>', point, s, flags=re.S)
        # PDF cards: English first
        cz_card = re.search(r'    <a href="\.\./ke-stazeni/principy-udrzitelneho-nataceni-cz\.pdf"[^>]*>.*?</a>\n', s, re.S).group(0)
        en_card = re.search(r'    <a href="\.\./ke-stazeni/principles-sustainable-filmmaking-en\.pdf"[^>]*>.*?</a>\n', s, re.S).group(0)
        s = s.replace(cz_card + en_card, en_card + cz_card)
    if key == 'about':
        i = s.find('<section id="archiv"')
        j = s.find('</section>', i) + len('</section>')
        s = s[:i] + s[j:]
        # English memorandum first
        a = re.search(r'<a href="\.\./ke-stazeni/memorandum-cz\.pdf"[^>]*>.*?</a>', s, re.S).group(0)
        b = re.search(r'<a href="\.\./ke-stazeni/memorandum-en\.pdf"[^>]*>.*?</a>', s, re.S).group(0)
        s = s.replace(a, '@@A@@').replace(b, a).replace('@@A@@', b)

    # contact section: no "Join the Platform" part (only advice box + social links)
    i = s.find('<section id="kontakt"')
    j = s.find('</section>', i) + len('</section>')
    k = s[i:j]
    a = k.find('<h2')  # h2 + text + join/newsletter row (ends after the newsletter link)
    b = k.find('</div>', k.find('</a>', k.find('</button>'))) + len('</div>')
    k = k[:a] + k[b:]
    # one column: advice box, social links below it
    k = k.replace('display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 44px; align-items: start;" class="r5"',
                  'max-width: 640px;"', 1)
    f0 = k.find('<div style="display: flex; align-items: center; gap: 14px; flex-wrap: wrap; margin-top: 34px;">')
    f1 = k.find('</div>', k.find('</div>', k.find('Instagram', f0)) + 6) + len('</div>')
    follow = k[f0:f1].replace('margin-top: 34px;', 'margin-top: 28px;')
    k = k[:f0] + k[f1:]
    box_end = k.rfind('</div>', 0, k.rfind('</div>', 0, k.rfind('</div>')))  # end of the advice box
    k = k[:box_end] + follow + '\n    ' + k[box_end:]
    k = re.sub(r'\n\s*<div>\s*</div>\n', '\n', k, count=1)
    k = re.sub(r'<h3( style="font-size: 19px;[^"]*")>(.*?)</h3>', r'<h2\1>\2</h2>', k, count=1, flags=re.S)
    s = s[:i] + k + s[j:]

    # header navigation: EN items only
    nav_i = s.find('<nav id="hlavni-navigace"')
    nav_j = s.find('</nav>', nav_i)
    nav = s[nav_i:nav_j]
    links = re.findall(r'\s*<a [^>]*>.*?</a>', nav)
    keep = [l for l in links if re.search(r'>(Domů|Jak natáčet udržitelně|O&nbsp;Platformě|Zapojte se)</a>', l)]
    new_nav = nav[:nav.find('>') + 1] + ''.join(keep[:-1]) + '<!--LANG-->' + keep[-1] + '\n    '
    s = s[:nav_i] + new_nav + s[nav_j:]

    # footer logo -> English
    s = s.replace('width="300" height="68" src="assets/img/puav-logo-paticka.png"', 'width="398" height="68" src="assets/img/puav-logo-paticka-en.png"')
    s = s.replace('width="300" height="68" src="../assets/img/puav-logo-paticka.png"', 'width="398" height="68" src="../assets/img/puav-logo-paticka-en.png"')
    # footer PDF -> English
    s = s.replace('ke-stazeni/principy-udrzitelneho-nataceni-cz.pdf" download="Principy udrzitelneho nataceni CZ.pdf" style="font-size: 13px',
                  'ke-stazeni/principles-sustainable-filmmaking-en.pdf" download="Principles of Sustainable Filmmaking in the Czech Republic EN.pdf" style="font-size: 13px')
    # hero download button -> English PDF
    s = re.sub(r'href="([./]*)ke-stazeni/principy-udrzitelneho-nataceni-cz\.pdf" download="Principy udrzitelneho nataceni CZ\.pdf"(?=[^>]*>Stáhnout)',
               r'href="\1ke-stazeni/principles-sustainable-filmmaking-en.pdf" download="Principles of Sustainable Filmmaking in the Czech Republic EN.pdf"', s)

    # ---- head ----
    head_end = s.find('</head>')
    head, body = s[:head_end], s[head_end:]
    head = head.replace('<html lang="cs">', '<html lang="en">')
    head = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', head)
    head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', head)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{BASE}{en_path[1:]}">\n'
                  f'<link rel="alternate" hreflang="cs" href="{BASE}{cz_path[1:]}">\n<link rel="alternate" hreflang="en" href="{BASE}{en_path[1:]}">', head)
    head = head.replace('content="PUAV – Platforma udržitelné audiovize"', f'content="{SITE_EN}"')
    head = head.replace('<meta property="og:locale" content="cs_CZ">', '<meta property="og:locale" content="en_GB">')
    head = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{title}">', head)
    head = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{desc}">', head)
    head = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{BASE}{en_path[1:]}">', head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>\n', '', head, flags=re.S)
    s = head + body

    s = rewrite_urls(s, cz_path, en_path)
    s = translate_html(s, key)
    s = s.replace('href="../../jak-natacet-udrzitelne/CZNAVODY"', 'href="../../jak-natacet-udrzitelne/#navody"')
    lang_href = (posixpath.relpath(cz_path, en_path) + '/').replace('//', '/')
    s = s.replace('<!--LANG-->', f'\n      <a href="{lang_href}" lang="cs" hreflang="cs" aria-label="Česká verze" style="{LANG_LINK_STYLE}">CZ</a>')
    # the Czech-only guides link in "Filming" step stays Czech: mark language
    return s


if __name__ == '__main__':
    import os
    for key in PAGES:
        out = build(key)
        en_path = PAGES[key][2]
        dst = ROOT + en_path[1:] + 'index.html'
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        open(dst, 'w', encoding='utf-8').write(out)
        print('written', dst)
    for w, k in sorted(missing):
        print('MISSING', w, '|', k[:120])
