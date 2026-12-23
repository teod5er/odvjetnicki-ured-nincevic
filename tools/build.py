#!/usr/bin/env python3
# Generira: lijevu navigaciju na stranicama usluga, situacije.html, situacije/*.html, kontakt.html
# Čita originale stranica usluga iz backupa, pa se može pokretati više puta.
import re, sys, html
from pathlib import Path

MOCK = Path(sys.argv[1])
ORIG = Path(sys.argv[2])

SERVICES = [
    ("ugovori", "Ugovori", "odvjetnik-za-ugovore-split-1.jpg"),
    ("nekretnine", "Nekretnine", "odvjetnik-za-nekretnine-split.jpg"),
    ("naknada-stete", "Naknada štete", "odvjetnik-naknada-stete-split-1.jpg"),
    ("nasljedno-pravo", "Nasljedno pravo", "odvjetnik-ostavinska-rasprava-split.jpg"),
    ("poslovno-pravno-savjetovanje", "Poslovno pravno savjetovanje", "poslovno-savjetovanje-split-e1731345906573.jpg"),
    ("radno-pravo", "Radno pravo", "odvjetnik-radno-pravo-split.jpg"),
    ("brak", "Brak", "odvjetnik-za-razvode-split.jpg"),
    ("prekrsaj", "Prekršaj", "odvjetnik-za-prekrsaje-split.jpg"),
    ("ovrha", "Ovrha", "odvjetnik-za-ovrhu-split.jpg"),
]
NAME = {s: n for s, n, _ in SERVICES}
IMG = {s: i for s, _, i in SERVICES}
# kratki opis kategorije (lista usluga na naslovnici)
SUMMARY = {
    'ugovori': 'Izrada, pregled i pregovaranje ugovora.',
    'nekretnine': 'Kupoprodaja, najam, etažiranje i uknjižba nekretnina.',
    'naknada-stete': 'Naknada štete nakon prometne nesreće, ozljede na radu ili oštećenja imovine.',
    'nasljedno-pravo': 'Oporuke, ostavinske rasprave i nasljedni sporovi.',
    'poslovno-pravno-savjetovanje': 'Osnivanje tvrtke, poslovni ugovori i usklađenost s propisima.',
    'radno-pravo': 'Otkazi, ugovori o radu, radni sporovi i dozvole za strane radnike.',
    'brak': 'Razvod braka, bračni ugovori i imovina u braku.',
    'prekrsaj': 'Prometni, gospodarski i drugi prekršajni postupci.',
    'ovrha': 'Ovrha na plaći, računu i nekretnini te prigovori na rješenje o ovrsi.',
}

# ---------------------------------------------------------------- ikone kategorija (linijske, 24×24, boja iz teksta)
ICONS = {
    "ugovori": '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/><path class="acc" d="M9 12h6M9 16h6"/>',
    "nekretnine": '<path d="M3 11l9-7 9 7"/><path d="M5 9.5V20h14V9.5"/><path class="acc" d="M10 20v-6h4v6"/>',
    "naknada-stete": '<path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z"/><path class="acc" d="M12 9v6M9 12h6"/>',
    "nasljedno-pravo": '<circle class="acc" cx="12" cy="5" r="2"/><path d="M12 7v8M6 17v-2h12v2"/><circle cx="6" cy="19" r="2"/><circle cx="18" cy="19" r="2"/>',
    "poslovno-pravno-savjetovanje": '<path d="M3 7h18v13H3z"/><path d="M9 7V4h6v3"/><path class="acc" d="M3 12.5h18"/>',
    "radno-pravo": '<path d="M5 15a7 7 0 0 1 14 0"/><path d="M3 15h18v3H3z"/><path class="acc" d="M12 8v7"/>',
    "brak": '<circle cx="9" cy="12" r="5"/><circle cx="15" cy="12" r="5"/>',
    "prekrsaj": '<path d="M9.5 4h5l4 16h-13z"/><path class="acc" d="M8 10h8M6.8 15h10.4"/>',
    "ovrha": '<path d="M3 6h18v12H3z"/><circle class="acc" cx="12" cy="12" r="2.5"/>',
}
def icon(slug, cls="ic"):
    body = re.sub(r'<(path|circle|rect)\b', r'<\1 pathLength="1"', ICONS[slug])
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width=".7" '
            f'stroke-linecap="butt" stroke-linejoin="miter" aria-hidden="true">{body}</svg>')

# ---------------------------------------------------------------- pojedinačne usluge unutar kategorija
# kratki nazivi (za oznake i navigaciju), redom kao podnaslovi na stranici kategorije
SHORT = {
    "ugovori": ["Najam i zakup", "Kupoprodaja nekretnina", "Kupoprodaja novogradnje", "Ugovori o radu", "Ugovori o zajmu",
                "Poslovna suradnja", "Ugovori o povjerljivosti", "Licenciranje i autorska prava", "Doživotno i dosmrtno uzdržavanje"],
    "nekretnine": ["Pravna provjera nekretnine", "Zemljišne knjige i katastar", "Zemljišnoknjižni postupci", "Porez na promet nekretnina",
                   "Najam i zakup", "Etažiranje", "Pojedinačni ispravni postupak", "Utvrđenje prava vlasništva", "Smetanje posjeda",
                   "Nužni prolaz i služnosti", "Pravo stanovanja i plodouživanja"],
    "naknada-stete": ["Ozljede na radu", "Povreda ugleda i časti", "Oštećenje imovine", "Fizičke ozljede", "Sporovi o naknadi štete",
                      "Savjetovanje o naknadi štete", "Nematerijalna šteta", "Povreda ugovornih obveza", "Liječnička pogreška"],
    "nasljedno-pravo": ["Oporuka", "Nasljeđivanje bez oporuke", "Nasljedni sporovi", "Nužni dio", "Nasljednopravni sporazumi",
                        "Poništavanje oporuke", "Porez na nasljedstvo"],
    "poslovno-pravno-savjetovanje": ["Osnivanje tvrtke", "Ugovori s partnerima", "Usklađivanje s propisima", "Revizija ugovora",
                                     "Poslovni ugovori", "Intelektualno vlasništvo", "Tajnost i povjerljivost", "Poslovni sporovi", "GDPR"],
    "radno-pravo": ["Nezakonit otkaz", "Zastupanje radnika", "Zastupanje poslodavaca", "Mobbing i diskriminacija",
                    "Dozvole za strane radnike", "Pravilnik o radu", "Ozljede na radu", "Pravo na mirovinu"],
    "brak": ["Razvod braka", "Bračni i predbračni ugovori", "Imovina u braku", "Posredovanje u sporovima", "Prava supružnika"],
    "prekrsaj": ["Zastupanje u postupku", "Prometni prekršaji", "Javni red i mir", "Prekršajne prijave", "Radno zakonodavstvo",
                 "Gospodarski prekršaji"],
    "ovrha": ["Pokretanje ovrhe", "Prigovor na rješenje o ovrsi", "Provedba sudskih odluka", "Zaštita imovine",
              "Ovrha na plaći i mirovini", "Nekretnine i pokretnine", "Bankovni računi", "Obustava i ukidanje ovrhe"],
}
_TR = str.maketrans("čćžšđČĆŽŠĐ", "cczsdCCZSD")
def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.translate(_TR).lower()).strip("-")
def plain(b):
    return html.unescape(re.sub(r"<[^>]+>", "", b)).strip()
def excerpt(b, n=170):
    t = plain(b); m = re.match(r"(.+?[.!?])(\s|$)", t)
    t = m.group(1) if m and len(m.group(1)) <= n else t
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + " …"

def split_sections(blocks):
    """uvodni blokovi + [(podnaslov, blokovi)]; oznake 'Ključne usluge' se izostavljaju"""
    intro, secs = [], []
    for b in blocks:
        if b.startswith('<p class="label"'):
            continue
        if b.startswith("<h3"):
            secs.append((plain(b), []))
        elif secs:
            secs[-1][1].append(b)
        else:
            intro.append(b)
    return intro, secs

# ---------------------------------------------------------------- novosti (primjer sadržaja)
NEWS = [
 ("najam-stana-pet-provjera", "2026-11-24", ["ugovori", "nekretnine"],
  "Pet stvari koje treba provjeriti prije potpisa ugovora o najmu stana",
  "Ugovor o najmu često se potpisuje na brzinu. Nekoliko provjera unaprijed može Vas poštedjeti sporova oko depozita, troškova i otkaza.",
  ["Ugovor o najmu stana jedan je od najčešćih ugovora koje sklapamo, a ujedno i jedan od onih koji se najčešće potpisuju bez pažljivog čitanja. Kada odnos između najmodavca i najmoprimca krene po zlu, upravo ugovor određuje tko je u pravu.",
   "Prije potpisa provjerite je li najmodavac doista vlasnik stana ili ima ovlast za njegovo davanje u najam, kako su uređeni iznos i povrat depozita, tko snosi režijske i zajedničke troškove, pod kojim se uvjetima ugovor može otkazati te u kakvom se stanju stan predaje. Stanje stana dobro je zabilježiti zapisnikom i fotografijama.",
   "Ako niste sigurni u neku odredbu, pregled ugovora prije potpisa redovito je jeftiniji od spora nakon njega."]),
 ("kupnja-nekretnine-zemljisna-knjiga", "2026-11-10", ["nekretnine"],
  "Kupnja nekretnine: izvadak iz zemljišne knjige tek je prvi korak",
  "Čist izvadak ne znači nužno i čistu transakciju. Što još treba provjeriti prije nego što uplatite kaparu.",
  ["Kupci nekretnina s pravom prvo traže izvadak iz zemljišne knjige. On pokazuje tko je upisan kao vlasnik i postoje li upisani tereti poput hipoteke ili služnosti. No izvadak ne govori sve.",
   "Prije uplate kapare treba provjeriti usklađenost zemljišne knjige i katastra, postojanje dozvola za izgrađeni objekt, eventualne sudske sporove te podatke o prodavatelju. Kod stanova je važno i jesu li posebni dijelovi zgrade etažirani.",
   "Kupoprodajni ugovor treba precizno urediti dinamiku plaćanja i trenutak izdavanja tabularne isprave, kako nijedna strana ne bi preuzela nepotreban rizik."]),
 ("ozljeda-na-radu-naknada-stete", "2026-10-28", ["naknada-stete", "radno-pravo"],
  "Ozljeda na radu: kako ostvariti naknadu štete",
  "Uz prava iz zdravstvenog i mirovinskog osiguranja, ozlijeđeni radnik pod određenim uvjetima ima pravo i na naknadu štete od poslodavca.",
  ["Ozljeda na radu za radnika ne znači samo bolovanje. Ako je šteta nastala u vezi s radom, radnik može imati pravo na naknadu materijalne i nematerijalne štete, primjerice zbog pretrpljenih bolova, straha ili smanjenja životnih aktivnosti.",
   "Najvažnije je ozljedu odmah prijaviti, zatražiti liječničku dokumentaciju i sačuvati sve dokaze o okolnostima nesreće, uključujući imena svjedoka. Za zahtjeve za naknadu štete vrijede zastarni rokovi, pa se savjetovanje ne isplati odgađati.",
   "Poslodavac često ima osiguranje od odgovornosti, pa se zahtjev upućuje osiguravatelju. Ako ponuda nije primjerena, spor se može riješiti pred sudom."]),
 ("nasljedivanje-bez-oporuke", "2026-10-14", ["nasljedno-pravo"],
  "Nasljeđivanje bez oporuke: tko nasljeđuje i kojim redom",
  "Kada ostavitelj nije ostavio oporuku, imovina se raspodjeljuje prema zakonskim nasljednim redovima.",
  ["Ako ostavitelj nije sastavio oporuku, nasljeđivanje se provodi prema zakonu. Zakon nasljednike svrstava u nasljedne redove, a nasljednici bližeg reda isključuju one iz daljeg.",
   "U prvom nasljednom redu su ostaviteljevi potomci i bračni drug, koji nasljeđuju na jednake dijelove. Ako nema potomaka, nasljeđuju bračni drug i roditelji, a tek potom dalji srodnici.",
   "Ostavinski postupak vodi javni bilježnik kao povjerenik suda. Pravna pomoć dobro dođe kada postoji više nasljednika, imovina u različitim mjestima ili neslaganje oko raspodjele."]),
 ("doo-ili-jdoo", "2026-09-30", ["poslovno-pravno-savjetovanje", "ugovori"],
  "d.o.o. ili j.d.o.o.: koji oblik odabrati za novi posao",
  "Izbor pravnog oblika utječe na kapital, odgovornost i buduće planove. Kratki pregled razlika.",
  ["Društvo s ograničenom odgovornošću i jednostavno društvo s ograničenom odgovornošću najčešći su izbori za pokretanje posla u Hrvatskoj. Oba oblika štite osobnu imovinu osnivača, ali se razlikuju u pravilima o temeljnom kapitalu, broju članova i raspodjeli dobiti.",
   "j.d.o.o. je pogodan za brz i jeftin početak, dok je d.o.o. prikladniji za ozbiljnije poslovne planove, više osnivača ili suradnju s partnerima koji traže veću kapitaliziranost.",
   "Uz izbor oblika, važno je dobro urediti društveni ugovor ili izjavu o osnivanju, osobito odnose među članovima, upravljanje i izlazak iz društva."]),
 ("nezakonit-otkaz", "2026-09-16", ["radno-pravo"],
  "Kada je otkaz ugovora o radu nezakonit",
  "Otkaz mora imati opravdan razlog i propisani oblik. Što učiniti ako smatrate da otkaz nije zakonit.",
  ["Poslodavac može otkazati ugovor o radu samo uz opravdan razlog i uz poštivanje postupka koji propisuje zakon. Otkaz mora biti u pisanom obliku i obrazložen.",
   "Otkaz može biti nezakonit ako razlog nije stvaran, ako nisu poštovana pravila o zaštiti određenih skupina radnika ili ako nije proveden propisani postupak, primjerice upozorenje prije otkaza zbog skrivljenog ponašanja.",
   "Rokovi za zaštitu prava su kratki. Ako smatrate da je otkaz nezakonit, savjetujte se s odvjetnikom odmah po primitku odluke."]),
 ("sporazumni-razvod-braka", "2026-09-02", ["brak"],
  "Sporazumni razvod braka: kako izgleda postupak",
  "Kada se bračni drugovi slažu, razvod može biti brži i manje stresan. Što treba pripremiti.",
  ["Sporazumni razvod pokreće se zajedničkim prijedlogom bračnih drugova. Kada supružnici imaju zajedničku maloljetnu djecu, prije pokretanja postupka potrebno je proći obvezno savjetovanje i, u pravilu, sastaviti plan o zajedničkoj roditeljskoj skrbi.",
   "Plan uređuje s kim će dijete stanovati, način ostvarivanja osobnih odnosa s drugim roditeljem i uzdržavanje. Što je plan precizniji, manja je vjerojatnost kasnijih nesporazuma.",
   "Imovinski odnosi ne moraju se riješiti u istom postupku, ali ih je preporučljivo urediti sporazumom, kako bi se izbjegao zaseban spor."]),
 ("prometni-prekrsaj-osporavanje", "2026-08-19", ["prekrsaj"],
  "Prometni prekršaj: kada ima smisla osporavati",
  "Nije svaki prekršajni nalog konačan. Kada je opravdano tražiti preispitivanje i što pritom treba znati.",
  ["Prekršajni nalog za prometni prekršaj često se plati bez razmišljanja. No ako postoje sumnje u činjenice, mjerenje ili identitet vozača, nalog se može osporiti.",
   "Prigovor na prekršajni nalog podnosi se u kratkom roku od primitka. Tada se pokreće postupak pred prekršajnim sudom, u kojem se mogu iznijeti dokazi i saslušati svjedoci.",
   "Kod težih prekršaja, gdje prijeti zabrana upravljanja vozilom ili negativni bodovi, savjet odvjetnika može značajno utjecati na ishod."]),
 ("ovrha-na-placi-zasticeni-dio", "2026-08-05", ["ovrha"],
  "Ovrha na plaći: koji dio primanja je zaštićen",
  "Zakon štiti dio plaće i određena primanja od ovrhe. Kako provjeriti što Vam pripada.",
  ["Kada se ovrha provodi na plaći, ovrhovoditelj ne može zaplijeniti cijeli iznos. Zakon određuje dio primanja koji ostaje dužniku, a određena primanja, poput nekih socijalnih naknada i doplatka za djecu, u pravilu su u potpunosti izuzeta od ovrhe.",
   "Izuzeta primanja potrebno je zaštititi kod banke, primjerice otvaranjem zaštićenog računa. Bez toga se može dogoditi da i ta sredstva budu obuhvaćena ovrhom.",
   "Ako je ovrha već u tijeku, provjerite osnovu i iznos potraživanja. Ponekad postoji prostor za pravni lijek, obročnu otplatu ili nagodbu s vjerovnikom."]),
 ("prometna-nesreca-dokumentiranje-stete", "2026-07-22", ["naknada-stete"],
  "Prometna nesreća: kako dokumentirati štetu",
  "Dokazi prikupljeni u prvim satima nakon nesreće često odlučuju o visini naknade.",
  ["Nakon prometne nesreće prioritet su sigurnost i zdravlje. Kad je to moguće, korisno je odmah prikupiti dokaze: fotografije mjesta nesreće i vozila, podatke o drugim sudionicima i svjedocima te europsko izvješće o nesreći ili zapisnik policije.",
   "Liječnički pregled obavite što prije, čak i ako se ozljede u početku čine lakšima. Medicinska dokumentacija ključna je za naknadu nematerijalne štete.",
   "Prije prihvaćanja ponude osiguravatelja provjerite je li ona u skladu sa sudskom praksom. Nagodbom se obično odričete daljnjih zahtjeva."]),
 ("oporuka-najcesce-pogreske", "2026-07-08", ["nasljedno-pravo"],
  "Oporuka: najčešće pogreške zbog kojih se osporava",
  "Neispravan oblik ili nejasne odredbe mogu oporuku učiniti nevaljanom. Na što paziti pri sastavljanju.",
  ["Oporuka je valjana samo ako je sastavljena u obliku koji propisuje zakon. Vlastoručna oporuka mora biti u cijelosti napisana i potpisana rukom oporučitelja, a pisana oporuka pred svjedocima traži prisutnost dvaju svjedoka.",
   "Česte su i sadržajne pogreške: nejasno određeni nasljednici, imovina koja se ne može identificirati ili zanemarivanje prava nužnih nasljednika.",
   "Oporuku je moguće pohraniti kod javnog bilježnika ili odvjetnika i upisati u Hrvatski upisnik oporuka, kako bi bila pronađena kada bude potrebno."]),
 ("bracni-ugovor", "2026-06-24", ["brak", "ugovori"],
  "Bračni ugovor: što se njime može urediti",
  "Bračnim ugovorom supružnici mogu urediti imovinske odnose drugačije od zakonskog režima.",
  ["Bez bračnog ugovora imovina stečena radom tijekom braka u pravilu je bračna stečevina oba bračna druga u jednakim dijelovima. Bračnim ugovorom supružnici ili budući supružnici mogu svoje imovinske odnose urediti drugačije.",
   "Ugovorom se mogu urediti postojeća i buduća imovina, upravljanje njome i raspodjela u slučaju razvoda. Ne može se, međutim, ugovarati o roditeljskoj skrbi i osobnim odnosima s djecom.",
   "Bračni ugovor sklapa se u pisanom obliku, a potpisi se ovjeravaju. Dobro sastavljen ugovor smanjuje mogućnost dugotrajnih imovinskih sporova."]),
 ("primili-ste-rjesenje-o-ovrsi", "2026-06-10", ["ovrha"],
  "Primili ste rješenje o ovrsi: što sada",
  "Rok za reakciju je kratak. Kako procijeniti treba li izjaviti pravni lijek.",
  ["Rješenje o ovrsi, uključujući ono koje javni bilježnik donese na temelju vjerodostojne isprave, ne treba ignorirati. Ako ne reagirate u roku, rješenje postaje pravomoćno i ovrha se može provesti.",
   "Pravni lijek ima smisla ako dug ne postoji, ako je već plaćen, ako je iznos pogrešan ili ako je potraživanje zastarjelo. Kod rješenja na temelju vjerodostojne isprave prigovorom se predmet može prebaciti u parnični postupak.",
   "Ako je dug nesporan, dogovor s vjerovnikom o obročnoj otplati često je brži i jeftiniji put."]),
 ("stigao-je-prekrsajni-nalog", "2026-05-27", ["prekrsaj"],
  "Stigao je prekršajni nalog: što učiniti",
  "Plaćanje, prigovor ili savjetovanje? Kratki vodič kroz prve korake.",
  ["Prekršajni nalog može stići poštom ili Vam ga službena osoba može uručiti na licu mjesta. U nalogu su navedeni prekršaj, novčana kazna i rok za plaćanje.",
   "Ako je prekršaj nesporan, plaćanjem u roku postupak se zaključuje, a često je moguće platiti i umanjeni iznos kazne. Ako se s nalogom ne slažete, u propisanom roku možete podnijeti prigovor.",
   "Prije odluke provjerite točnost podataka u nalogu i posljedice koje on nosi, posebno za vozačku dozvolu ili poslovanje."]),
 ("zastita-osobnih-podataka-mala-tvrtka", "2026-05-13", ["poslovno-pravno-savjetovanje"],
  "Zaštita osobnih podataka u maloj tvrtki: osnovni koraci",
  "Obveze iz Opće uredbe o zaštiti podataka vrijede i za male poslodavce. Odakle krenuti.",
  ["Opća uredba o zaštiti podataka primjenjuje se na sve koji obrađuju osobne podatke, bez obzira na veličinu. I mala tvrtka obrađuje podatke radnika, kupaca i dobavljača.",
   "Osnovni koraci uključuju utvrđivanje koje podatke prikupljate i zašto, izradu obavijesti o privatnosti, uređenje odnosa s vanjskim pružateljima usluga ugovorom o obradi te definiranje rokova čuvanja.",
   "Dobra dokumentacija nije samo zaštita u slučaju nadzora, nego i znak povjerenja prema klijentima."]),
 ("zaposljavanje-stranih-radnika", "2026-04-29", ["radno-pravo", "poslovno-pravno-savjetovanje"],
  "Zapošljavanje stranih radnika: što poslodavac treba pripremiti",
  "Postupak izdavanja dozvole za boravak i rad traži dobru pripremu dokumentacije.",
  ["Državljani trećih zemalja za rad u Hrvatskoj u pravilu trebaju dozvolu za boravak i rad. Zahtjev najčešće podnosi poslodavac, a uvjeti ovise o zanimanju i stanju na tržištu rada.",
   "Potrebno je pripremiti ugovor o radu ili ponudu, dokaze o kvalifikacijama radnika i dokumentaciju o poslodavcu. Nepotpun zahtjev produljuje postupak.",
   "Pravna pomoć olakšava cijeli proces, od pripreme dokumentacije do komunikacije s nadležnim tijelima."]),
]
NEWS.sort(key=lambda n: n[1], reverse=True)
MONTHS = ["siječnja","veljače","ožujka","travnja","svibnja","lipnja","srpnja","kolovoza","rujna","listopada","studenoga","prosinca"]
def hrdate(iso):
    y, m, d = iso.split("-"); return f"{int(d)}. {MONTHS[int(m)-1]} {y}."

e = html.escape

# ---------------------------------------------------------------- dodatni stilovi
EXTRA_CSS = r"""
  /* lijeva navigacija na stranicama usluga i novosti */
  .side-nav h5{font-size:var(--t-sm);font-weight:500;color:var(--muted);margin-bottom:var(--kick)}
  .side-nav ul{list-style:none;display:grid;gap:2px;margin-bottom:var(--mid)}
  .side-nav a{display:flex;align-items:center;gap:0;padding:5px 0;color:var(--muted);transition:color .3s ease,gap .35s cubic-bezier(.16,1,.3,1)}
  .side-nav a::before{content:"";width:0;height:1px;background:currentColor;transition:width .35s cubic-bezier(.16,1,.3,1)}
  .side-nav a:hover{color:var(--ink);text-decoration:none}
  .side-nav a[aria-current]{color:var(--ink);gap:12px;pointer-events:none}
  .side-nav a[aria-current]::before{width:16px}
  .aside .btn{color:var(--paper)}
  .aside .btn:hover{text-decoration:none}
  .aside .meta-block{margin-bottom:var(--mid)}
  .aside .meta-block h5{margin-bottom:var(--tight)}
  .aside .meta-block p{color:var(--ink)}
  .nav-contact[aria-current]{text-decoration:underline;text-decoration-thickness:var(--ul-thick);text-underline-offset:var(--ul-off)}

  /* novosti: kartice bez slike, meta iznad naslova */
  .s-news .head{display:flex;justify-content:space-between;align-items:flex-end;gap:var(--act);flex-wrap:wrap;margin-bottom:var(--mid)}
  .s-news h2{font-size:var(--t-sec);letter-spacing:-.04em;line-height:1}
  .s-news .head .kicker{margin-bottom:var(--kick)}
  /* novosti: slika lijevo, datum iznad velikog naslova, strelica desno */
  .news-grid{border-top:0}
  .news-item{display:grid;grid-template-columns:minmax(180px,320px) 1fr auto;align-items:center;gap:var(--mid);padding:var(--act) 0;border-bottom:1px solid var(--line)}
  .news-item:first-child{padding-top:0}
  .news-item .im{display:block;overflow:hidden;background:var(--tint)}
  .news-item .im img{width:100%;aspect-ratio:3/2;object-fit:cover;transition:transform .8s cubic-bezier(.16,1,.3,1)}
  .news-item:hover .im img{transform:scale(1.04)}
  .news-item .meta{display:block;font-size:var(--t-sm);color:var(--muted);margin-bottom:var(--kick)}
  .news-item h3{font-size:clamp(24px,2.5vw,38px);letter-spacing:-.025em;line-height:1.1;max-width:22ch}
  .news-item .arr{color:var(--ink);transition:transform .35s cubic-bezier(.16,1,.3,1)}
  .news-item .arr svg{display:block;width:22px;height:22px}
  .news-item:hover .arr{transform:translateX(4px)}
  .news-item:hover h3{text-decoration:underline;text-decoration-thickness:var(--ul-thick);text-underline-offset:var(--ul-off)}
  @media (max-width:1000px){.news-item{grid-template-columns:200px 1fr auto;gap:var(--act)}}
  @media (max-width:640px){.news-item{grid-template-columns:104px 1fr;gap:var(--head)}.news-item .arr{display:none}.news-item h3{font-size:var(--t-md)}.news-item .meta{font-size:var(--t-xs);margin-bottom:6px}}
  .news-item[hidden]{display:none}
  .filters{display:flex;flex-wrap:wrap;gap:10px 28px;margin-bottom:var(--block)}
  .filters button{background:none;border:0;padding:0;font:inherit;font-size:var(--t-sm);font-weight:500;color:var(--muted);cursor:pointer;transition:color .3s}
  .filters button:hover,.filters button[aria-pressed="true"]{color:var(--ink)}
  .filters button[aria-pressed="true"]{text-decoration:underline;text-decoration-thickness:var(--ul-thick);text-underline-offset:var(--ul-off)}
  .n-list{padding-top:var(--mid)}
  /* članak: centrirani stupac za lako čitanje */
  .a-col{max-width:calc(720px + 2 * var(--pad))}
  .a-hero{text-align:center}
  .a-hero p{text-align:center}
  .a-hero .kicker{display:flex;justify-content:center;flex-wrap:wrap;gap:6px 0;margin-bottom:var(--head);color:var(--muted);font-weight:400}
  .a-hero .kicker > *+*::before{content:"·";margin:0 10px;color:var(--line)}
  .a-hero .kicker a{color:var(--ink);font-weight:500}
  .a-hero .kicker a:hover{text-decoration:underline;text-underline-offset:var(--ul-off)}
  .a-hero h1{font-size:clamp(34px,4vw,60px);line-height:1.06;max-width:18ch;margin:0 auto}
  .a-hero .lead{margin:var(--act) auto 0;max-width:30em;font-size:clamp(19px,1.5vw,22px);color:var(--text)}
  .a-fig{max-width:calc(1040px + 2 * var(--pad))}
  .a-fig img{width:100%;aspect-ratio:16/9;object-fit:cover}
  .a-body{padding:var(--block) 0 var(--sec)}
  .a-text p{font-size:19px;line-height:1.7;color:var(--text);margin-bottom:1.25em}
  .a-text p:first-child{font-size:21px;line-height:1.6;color:var(--ink)}
  .a-foot{display:flex;justify-content:space-between;align-items:center;gap:var(--head);flex-wrap:wrap;margin-top:var(--mid);padding-top:var(--act);border-top:1px solid var(--line)}
  .back-l svg{transform:scaleX(-1)}
  @media (max-width:640px){.a-text p{font-size:17px}.a-text p:first-child{font-size:19px}}

  /* ikone kategorija */
  .ic{display:block;width:20px;height:20px;flex:none}
  .side-nav a{gap:12px}
  .side-nav a .ic{width:18px;height:18px;opacity:.75}
  .side-nav a::before{display:none}
  .side-nav a[aria-current]{gap:12px}
  .side-nav a[aria-current] .ic{opacity:1;color:var(--gold-d)}
  .cat-ic{display:block;color:var(--brown);margin-bottom:var(--head)}
  .cat-ic .ic{width:clamp(44px,4vw,60px);height:clamp(44px,4vw,60px)}
  /* stranica kategorije: popis pojedinačnih usluga */
  .content .sub-h{font-size:var(--t-xl);letter-spacing:-.025em;line-height:1.1;margin:var(--mid) 0 var(--head)}
  .content .sub-list{list-style:none;display:block;border-top:1px solid var(--line);margin:0;max-width:none}
  .content .sub-list li{display:block;padding:0;border:0;border-bottom:1px solid var(--line);font-size:inherit}
  .content .sub-list li::before{display:none}
  .sub-list a{display:flex;align-items:center;justify-content:space-between;gap:var(--act);padding:var(--head) 0;text-decoration:none !important}
  .sub-t{display:flex;flex-direction:column;gap:6px}
  .sub-t b{font-weight:400;font-size:var(--t-md);letter-spacing:-.015em;line-height:1.25;color:var(--ink)}
  .sub-t span{font-size:var(--t-sm);line-height:1.45;color:var(--muted);max-width:40em}
  .sub-list .arr{flex:none;color:var(--ink);transition:transform .35s cubic-bezier(.16,1,.3,1)}
  .sub-list .arr svg{display:block;width:20px;height:20px}
  .sub-list a:hover .arr{transform:translateX(4px)}
  .sub-list a:hover b{text-decoration:underline;text-decoration-thickness:var(--ul-thick);text-underline-offset:var(--ul-off)}
  /* stranica pojedine usluge */
  .sub-hero h1{font-size:clamp(38px,4.6vw,80px);max-width:20ch}
  .crumbs{display:flex;flex-wrap:wrap;align-items:center;gap:6px 0}
  .crumbs a{display:inline-flex;align-items:center;gap:8px;color:var(--ink)}
  .crumbs a + a::before{content:"/";margin:0 12px;color:var(--muted)}
  .crumbs .ic{width:18px;height:18px;color:var(--gold-d)}
  .aside-cat{display:flex;align-items:center;gap:12px;font-size:var(--t-md);letter-spacing:-.015em;color:var(--ink);margin-bottom:var(--head)}
  .aside-cat .ic{width:30px;height:30px;color:var(--brown)}
  .aside-cat:hover span{text-decoration:underline;text-underline-offset:var(--ul-off)}
  .sub-body .content > p:first-child{font-size:clamp(20px,1.6vw,24px);line-height:1.45;letter-spacing:-.012em;color:var(--ink);max-width:34em}
  .sub-foot{display:flex;justify-content:space-between;gap:var(--head);flex-wrap:wrap;margin-top:var(--mid);padding-top:var(--act);border-top:1px solid var(--line)}
  .sub-foot .back-l{display:inline-flex}
  .sub-foot .back-l svg{transform:scaleX(-1)}
  /* bijeli tekst na gumbu u bočnom stupcu */
  .aside .btn,.aside .btn:hover{color:#FFFFFF}

  /* ključne usluge: u stilu ostatka stranice – tanka linija, ikona iznad teksta */
  .content .label{font-size:var(--t-sm);font-weight:500;color:var(--brown);margin:var(--mid) 0 var(--head)}
  /* uvodni odlomak na stranicama usluga: veći, kao uvod */
  .content > .c-img{margin-bottom:var(--mid)}
  .content > .c-img img{width:100%;aspect-ratio:3/2;object-fit:cover}
  .s-body .content > .c-img + p{font-size:clamp(20px,1.6vw,24px);line-height:1.45;letter-spacing:-.012em;color:var(--ink);max-width:34em;margin-bottom:var(--act)}
  /* oblikovanje iz izvornog sadržaja: podebljano i poveznice */
  .content strong{font-weight:600;color:var(--ink)}
  .content .label strong{font-weight:inherit;color:inherit}
  .content p a,.content li a{color:var(--ink);text-decoration:underline;text-decoration-thickness:var(--ul-thick);text-underline-offset:var(--ul-off);text-decoration-color:#C9BCAD;transition:text-decoration-color .3s}
  .content p a:hover,.content li a:hover{text-decoration-color:currentColor}
  .content ul{display:grid;grid-template-columns:1fr 1fr;gap:var(--act) var(--gap);border-top:0;max-width:none;margin:0 0 var(--mid)}
  .content li{display:flex;flex-direction:column;gap:var(--kick);padding:var(--head) 0 0;border-top:1px solid var(--line);border-bottom:0;font-size:var(--t-md);letter-spacing:-.015em;line-height:1.3;color:var(--ink)}
  .content li::before{position:static;width:22px;height:22px;
    background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 22 22' fill='none' stroke='%23A9A358' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='11' cy='11' r='10'/%3E%3Cpath d='M6.8 11.3l2.8 2.8 5.6-6'/%3E%3C/svg%3E") center/contain no-repeat}
  @media (max-width:640px){.content ul{grid-template-columns:1fr}}

  /* naslov na unutarnjim stranicama: riječi izranjaju iz maske kao na naslovnici */
  .t-sub{opacity:0;transform:translateY(24px);transition:opacity .9s ease .5s,transform .9s cubic-bezier(.16,1,.3,1) .5s}
  .hero-title.go ~ .t-sub{opacity:1;transform:none}
  @media (prefers-reduced-motion:reduce){.t-sub{opacity:1;transform:none;transition:none}}

  /* strelica za natrag umjesto naziva ureda, usklađena s hamburgerom (28px, linija 1.5px) */
  .back{display:inline-flex;align-items:center;justify-self:start;height:var(--nav);color:var(--ink);transition:color .6s ease}
  .back i{position:relative;display:block;width:28px;height:10px;transition:transform .4s cubic-bezier(.16,1,.3,1)}
  .back i::before{content:"";position:absolute;left:0;right:0;top:4.25px;height:1.5px;background:currentColor}
  .back i::after{content:"";position:absolute;left:.75px;top:50%;width:7px;height:7px;border-left:1.5px solid currentColor;border-bottom:1.5px solid currentColor;transform:translateY(-50%) rotate(45deg)}
  .back:hover i{transform:translateX(-4px)}
  body.is-dark header .back{color:var(--paper)}
"""

CONTACT_CSS = r"""
  /* kontakt: uvod, istaknuta forma u zasebnom bloku, izravni kontakt, karta */
  .k-page{padding:calc(var(--nav) + var(--block)) 0 var(--block)}
  .k-page .grid{align-items:start}
  .k-page h1{grid-column:1 / span 6;font-size:var(--t-sec);letter-spacing:-.04em;line-height:1;max-width:14ch}
  .k-page .txt{grid-column:8 / span 4}
  .k-panel{grid-column:1 / -1;margin-top:var(--block);padding-top:var(--mid);border-top:1px solid var(--line)}
  .k-panel h2{font-size:var(--t-sec);letter-spacing:-.04em;line-height:1}
  .k-panel .k-lead{margin:var(--head) 0 var(--mid);max-width:36em;color:var(--text)}
  .k-form form{display:grid;grid-template-columns:1fr 1fr;gap:var(--head) 16px}
  .field{position:relative;display:flex;flex-direction:column}
  .field.full{grid-column:1 / -1}
  .field label{position:absolute;left:20px;top:12px;font-size:var(--t-xs);font-weight:500;color:var(--muted);pointer-events:none}
  .field label .opt{font-weight:400;opacity:.8}
  .field input,.field select,.field textarea{width:100%;font:inherit;font-size:var(--t-base);color:var(--ink);background:#F5F0E9;border:1px solid transparent;border-radius:0;padding:34px 20px 14px;outline:none;transition:background-color .25s ease,border-color .25s ease}
  .field input::placeholder,.field textarea::placeholder{color:#B5A797}
  .field input:hover,.field select:hover,.field textarea:hover{background:#F0E9DF}
  .field input:focus,.field select:focus,.field textarea:focus{background:#EDE4D8;border-color:transparent}
  .field textarea{resize:vertical;min-height:184px;line-height:1.5}
  .field select{appearance:none;-webkit-appearance:none;padding-right:48px;cursor:pointer;
    background:#F5F0E9 url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='14' height='14' viewBox='0 0 14 14' fill='none' stroke='%233A2A21' stroke-width='1.3'%3E%3Cpath d='M2 5l5 5 5-5'/%3E%3C/svg%3E") no-repeat right 20px center}
  .field select:focus{background-color:#EDE4D8}
  .field .err-msg{display:none;margin-top:8px;font-size:var(--t-xs);color:#A8432C}
  .field.err input,.field.err textarea{border-color:#A8432C;background:#FFFFFF}
  .field.err .err-msg{display:block}
  .consent{grid-column:1 / -1;display:flex;gap:12px;align-items:center;margin-top:var(--tight);font-size:var(--t-sm);color:var(--text);cursor:pointer}
  .consent input{appearance:none;-webkit-appearance:none;flex:none;width:20px;height:20px;border:1px solid #C9BCAD;background:#FFFFFF;cursor:pointer;transition:background-color .2s,box-shadow .2s,border-color .2s}
  .consent input:checked{background:var(--ink);border-color:var(--ink);box-shadow:inset 0 0 0 4px #FFFFFF}
  .consent input:focus-visible{outline:1px solid var(--ink);outline-offset:3px}
  .consent.err{color:#A8432C}.consent.err input{border-color:#A8432C}
  .k-actions{grid-column:1 / -1;margin-top:var(--tight)}
  .k-form .btn{border:0;font:inherit;font-size:var(--t-sm);font-weight:500;height:56px;min-width:240px;justify-content:center;cursor:pointer}
  .k-form .btn svg{transition:transform .35s cubic-bezier(.16,1,.3,1)}
  .k-form .btn:hover svg{transform:translateX(4px)}
  .k-done{display:none}
  .k-done h3{font-size:var(--t-lg);margin-bottom:var(--tight)}
  .k-form.sent form,.k-form.sent .k-lead{display:none}
  .k-form.sent .k-done{display:block;margin-top:var(--head);animation:kIn .7s cubic-bezier(.16,1,.3,1)}
  @keyframes kIn{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
  .k-direct{padding-top:var(--mid)}
  .k-direct .kicker{margin-bottom:var(--act)}
  .k-info{display:grid;grid-template-columns:repeat(4,1fr);gap:var(--gap)}
  .k-info a,.k-info div{font-size:var(--t-md);color:var(--ink);letter-spacing:-.02em;line-height:1.25}
  .k-info a:hover{text-decoration:underline;text-decoration-thickness:var(--ul-thick);text-underline-offset:var(--ul-off)}
  .k-info small{display:block;font-size:var(--t-xs);letter-spacing:0;color:var(--muted);margin-bottom:var(--tight)}
  @media (max-width:1000px){.k-page h1,.k-page .txt{grid-column:1 / -1}.k-info{grid-template-columns:1fr 1fr}}
  @media (max-width:640px){.k-form form{grid-template-columns:1fr}.k-info{grid-template-columns:1fr}.k-form .btn{width:100%;min-width:0}}
"""

OLD_FONT = '<link href="https://fonts.googleapis.com/css2?family=Vollkorn:ital,wght@0,400..900;1,400..900&display=swap" rel="stylesheet">'
FONT_PREV = '<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">'
FONT_CORM = '<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;1,500&display=swap" rel="stylesheet">'
SANS_OLD = '<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:ital,wght@0,400..700;1,400..700&display=swap" rel="stylesheet">'
FONT_HEDVIG = '<link href="https://fonts.googleapis.com/css2?family=Hedvig+Letters+Sans&family=Newsreader:opsz,wght@6..72,300..700&display=swap" rel="stylesheet">'
FONT = FONT_CORM
FONT_COMM = '<link href="https://fonts.googleapis.com/css2?family=Commissioner:wght@300..900&display=swap" rel="stylesheet">'
FONT_INTER = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400..700&display=swap" rel="stylesheet">'
OVERLAY_CSS = r"""
  /* @izbornik */
  .overlay{-webkit-backdrop-filter:none;backdrop-filter:none;background:var(--brown)}
  .ov-head{grid-column:1 / -1;font-size:var(--t-xl);font-weight:400;letter-spacing:-.03em;line-height:1.1;color:var(--paper);margin-bottom:var(--tight)}
  /* izbornik: mreža 3x3; visina slika prilagođena ekranu da sve stane */
  .ov-services{grid-template-columns:repeat(3,1fr);gap:var(--head) var(--gap)}
  .ov-services img{aspect-ratio:auto;height:clamp(110px,calc((100vh - 400px) / 3),240px)}
  .ov-services .t{font-size:var(--t-sm)}
  @media (max-width:1000px){.ov-services img{height:clamp(96px,calc((100vh - 360px) / 3),200px)}}
  @media (max-width:640px){.ov-services{grid-template-columns:1fr;gap:0}.ov-services img{height:auto;aspect-ratio:1/1}.ov-head{font-size:var(--t-lg);margin-bottom:var(--kick)}.ov-services .t{font-size:var(--t-md)}}
  /* sekundarni gumb: lagana ispuna, bez obruba */
  .btn.line{background:#F3EDE5;color:var(--ink);box-shadow:none}
  .btn.line:hover{background:#E9E0D4;color:var(--ink)}
  /* serif za istaknute riječi u naslovima */
  .serif{font:inherit;letter-spacing:inherit}
  /* novi logo po uzoru na stari: znak, tanka crta, naziv u dva retka */
  .brand{display:inline-flex;align-items:center;gap:14px;color:var(--ink)}
  .brand-mark{display:block;width:26px;height:30px;flex:none}
  .brand-rule{width:1px;height:30px;background:currentColor;opacity:.3}
  .brand-name{display:flex;flex-direction:column;font-size:11.5px;font-weight:500;letter-spacing:.16em;line-height:1.4;text-transform:uppercase}
  @media (max-width:640px){.brand{gap:10px}.brand-mark{width:22px;height:26px}.brand-rule{height:26px}.brand-name{font-size:10px;letter-spacing:.14em}}
  /* gumbi potpuno zaobljeni */
  .btn,button.btn,.k-form button,.aside .btn{border-radius:999px}
  /* izbornik: lijevo stranice, desno mreža usluga; gumb izbornika desno */
  .wrap.nav,.overlay > .wrap.ov-top{display:grid;grid-template-columns:1fr auto 1fr;align-items:center}
  .wrap.nav > .logo,.ov-top > .logo{justify-self:start}
  .wrap.nav > .menu-btn,.ov-top > .menu-btn{justify-self:center;grid-column:2}
  .nav-k{justify-self:end;font-size:var(--t-sm);font-weight:500}
  .ov-top .nav-k{color:var(--paper)}
  .ov-lang{display:flex;gap:8px;font-size:var(--t-sm);color:rgba(247,243,236,.5)}
  .ov-lang a{color:rgba(247,243,236,.62)}
  .ov-lang a:hover,.ov-lang a[aria-current]{color:var(--paper)}
  @media (max-width:640px){.wrap.nav,.overlay > .wrap.ov-top{grid-template-columns:1fr auto}.wrap.nav > .menu-btn,.ov-top > .menu-btn{justify-self:end}.nav-k{display:none}}
  .nav-end{display:flex;align-items:center;gap:var(--act)}
  .overlay > .wrap.ov-top{flex:none;height:var(--nav)}
  .nav-end .nav-contact{font-size:var(--t-sm);font-weight:500}
  .ov-top .logo,.ov-top .nav-contact{color:var(--paper)}
  .overlay > .wrap.ov-body{display:grid;grid-template-columns:repeat(12,1fr);gap:var(--gap);align-items:start;align-content:center}
  .ov-side{grid-column:1 / span 3;display:flex;flex-direction:column;justify-content:space-between;gap:var(--act);align-self:stretch;padding-top:6px}
  .ov-pages{display:flex;flex-direction:column;gap:6px}
  .ov-pages a{font-size:var(--t-lg);font-weight:400;letter-spacing:-.025em;line-height:1.2;color:var(--paper);opacity:.72;transition:opacity .2s}
  .ov-pages a:hover,.ov-pages a[aria-current]{opacity:1}
  .ov-info{display:flex;flex-direction:column;gap:4px;font-size:var(--t-sm);color:rgba(247,243,236,.62)}
  .ov-info a:hover{color:var(--paper)}
  .ov-main{grid-column:5 / -1}
  .ov-main .ov-head{font-size:var(--t-sm);font-weight:500;letter-spacing:0;color:rgba(247,243,236,.62);margin-bottom:var(--head)}
  .ov-services a[aria-current] .t{text-decoration:underline;text-underline-offset:4px}
  @media (max-width:1000px){.ov-side{grid-column:1 / -1;justify-content:start}.ov-main{grid-column:1 / -1}
    .ov-pages{flex-direction:row;flex-wrap:wrap;gap:6px var(--act)}.ov-info{display:none}}
  @media (max-width:1000px){.overlay > .wrap.ov-body{align-content:start;row-gap:var(--block)}}
  @media (max-width:640px){.ov-pages{flex-direction:column}.ov-pages a{font-size:var(--t-lg)}.ov-main .ov-head{margin-bottom:var(--kick)}}
  /* font: Commissioner */
  :root{--font:"Commissioner",system-ui,-apple-system,sans-serif}
  /* znak na splash screenu */
  .sp-mark{display:block;height:clamp(56px,6vw,88px);width:auto;margin-bottom:var(--act);opacity:0;transform:translateY(16px);animation:spMark .8s cubic-bezier(.16,1,.3,1) .1s forwards}
  @keyframes spMark{to{opacity:1;transform:none}}
  @media (prefers-reduced-motion:reduce){.sp-mark{animation:none;opacity:1;transform:none}}
  /* banner: traka od ruba do ruba, sadržaj u containeru poravnat s tekstom stranice */
  /* izbornik i zaglavlje: podcrtavanje na hover, animirano slijeva nadesno */
  .ov-pages a,.ov-services .t,.ov-info a,.ov-lang a,header .nav-k,.ov-top .nav-k{text-decoration:none !important;
    background:linear-gradient(currentColor,currentColor) 0 100% / 0 2px no-repeat;padding-bottom:3px;
    transition:background-size .45s cubic-bezier(.16,1,.3,1),opacity .2s,color .2s}
  .ov-services .t{align-self:flex-start;display:inline}
  .ov-pages a{align-self:flex-start}
  .ov-pages a:hover,.ov-services a:hover .t,.ov-info a:hover,.ov-lang a:hover,header .nav-k:hover,.ov-top .nav-k:hover,
  .ov-services a[aria-current] .t,.ov-pages a[aria-current],header .nav-k[aria-current]{background-size:100% 2px}
  @media (prefers-reduced-motion:reduce){.ov-pages a,.ov-services .t,.ov-info a,.ov-lang a,header .nav-k,.ov-top .nav-k{transition:none}}
  /* forma: zaobljeni rubovi */
  body .field input,body .field select,body .field textarea{border-radius:12px}
  body .consent input{border-radius:5px}
  /* splash: redom odozgo prema dolje – znak, prvi redak, drugi redak, grad */
  .sp-mark{animation-delay:.1s}
  .sp-line{padding-bottom:.18em;margin-bottom:-.1em}
  .sp-line:nth-child(2) span{animation-delay:.35s}
  .sp-line:nth-child(3) span{animation-delay:.6s}
  .sp-city{opacity:0;transform:translateY(12px);animation:spMark .7s cubic-bezier(.16,1,.3,1) .9s forwards}
  /* akcentna boja iz znaka (zlatno-maslinasta) */
  :root{--gold:#A9A358;--gold-d:#6E6A2F}
  .kicker,.content .label{color:var(--gold-d)}
  .side-nav a[aria-current]::before{background:var(--gold);height:2px}
  .content p a,.content li a,.a-text a{text-decoration-color:var(--gold)}
  .ov-pages a,.ov-services .t,.ov-info a,.ov-lang a,.ov-top .nav-k{background-image:linear-gradient(var(--gold),var(--gold)) !important}
  header .nav-k{background-image:linear-gradient(var(--gold),var(--gold)) !important}
  .cta-bar{box-shadow:inset 0 2px 0 var(--gold)}
  ::selection{background:var(--gold);color:var(--ink)}
  body .field input:focus,body .field select:focus,body .field textarea:focus{border-color:var(--gold)}
  .consent input:checked{background:var(--gold-d);border-color:var(--gold-d)}
  /* editorijalni ritam: šire margine, više zraka između sekcija i blokova, uži stupac za čitanje */
  @media (min-width:1001px){
    :root{--pad:clamp(48px,6.5vw,120px);--wrap:1360px;--sec:clamp(160px,13vw,216px);--block:clamp(96px,8vw,136px);--mid:88px;--head:32px;--act:40px;--kick:20px;--gap:40px}
    header .wrap,.overlay > .wrap.ov-top{padding:0 clamp(32px,3vw,48px)}
    .content p,.content h2,.content h3,.a-text p{max-width:34em}
    .content h2,.content h3{margin-top:var(--mid)}
    .k-panel .k-lead,.k-page .txt p{max-width:32em}
  }
  @media (min-width:641px) and (max-width:1000px){:root{--pad:40px;--sec:136px;--block:80px}}
  /* svi underlinei u akcentnoj boji */
  *,*::before,*::after{text-decoration-color:var(--gold) !important}
  /* kontakt u podnožju kao "O nama": mala oznaka, pa veliki blok teksta, gumb, kontakt podaci */
  body .cta h2{grid-column:1 / -1;font-size:var(--t-sm);font-weight:500 !important;letter-spacing:0;line-height:1.3;color:var(--gold) !important;max-width:none;margin-bottom:var(--kick)}
  body .cta .grid{row-gap:0}
  body .cta .cinfo{margin-top:var(--block)}
  body .cta .txt{grid-column:1 / -1}
  body .cta .txt p{font-size:clamp(32px,3.9vw,64px);line-height:1.15;letter-spacing:-.025em;color:var(--paper);max-width:24em;margin-bottom:var(--mid);padding:0}
  @media (max-width:640px){body .cta .txt p{font-size:clamp(26px,7vw,34px)}}
  /* splash: "Ninčević." u akcentu */
  .sp-line:nth-child(3) span{color:var(--gold)}
  /* underline iste debljine kao obrub slika (3px) */
  :root{--ul-thick:2px}
  body .ov-pages a,body .ov-services .t,body .ov-info a,body .ov-lang a,body header .nav-k,body .ov-top .nav-k{padding-bottom:4px}
  /* gumbi na hover u akcentnoj boji */
  body .btn:hover,body .btn:not(.line):hover,body .btn.line:hover,body .cta .btn:hover,body.is-dark .cta .btn:hover,body .aside .btn:hover,body .cta-bar-btn:hover{background:var(--gold) !important;color:var(--ink) !important}
  .btn,.cta-bar-btn{transition:background-color .3s ease,color .3s ease}
  /* ispod vijesti: još vijesti u istom obliku kao lista novosti */
  .a-more{padding-top:0}
  .a-more .wrap{border-top:1px solid var(--line);padding-top:var(--block)}
  .a-more h2{font-size:var(--t-sec);letter-spacing:-.04em;line-height:1;color:var(--ink);margin-bottom:var(--block)}
  /* hero: "Pravna rješenja" u akcentu */
  .hero-title .acc,.hero-title .acc *{color:var(--gold)}
  /* Novosti i Kontakt stalno vidljivi desno u zaglavlju */
  .nav-r{justify-self:end;display:flex;align-items:center;gap:clamp(24px,2.5vw,40px)}
  @media (max-width:640px){.nav-r{display:none}}
  body .nav-r .nav-k{font-size:var(--t-sm);font-weight:500 !important;letter-spacing:0}
  /* otkrivanje slika: kosi rez pod kutem faseta znaka, mirno klizi s lijeva na desno */
  @media (prefers-reduced-motion:no-preference){
    body .tone img{clip-path:polygon(0 0,0 0,-28% 100%,0 100%);transform:scale(1.04);
      transition:clip-path 3.4s cubic-bezier(.45,.05,.25,1) .35s,transform 4s cubic-bezier(.25,.6,.3,1) .35s}
    body .tone.in img{clip-path:polygon(0 0,128% 0,100% 100%,0 100%);transform:none}
  }
  /* lagana smeđa pozadina */
  :root{--bg:#F3ECE3}
  body{background-color:var(--bg)}
  .btn.line{background:#FFFFFF}
  .btn.line:hover{background:#FBF8F4}
  body .field input,body .field select,body .field textarea{background-color:#FFFFFF}
  body .field input:focus,body .field select:focus,body .field textarea:focus{background-color:#FBF8F4}
  /* znak uz naziv ureda */
  .logo{display:inline-flex;align-items:center;gap:10px}
  .logo-mark{display:block;height:24px;width:auto;flex:none}
  /* banner za kontakt: smeđa traka od ruba do ruba */
  .cta-bar{position:fixed;left:0;right:0;bottom:0;z-index:25;background:var(--brown);color:var(--paper);
    transform:translateY(100%);transition:transform .5s cubic-bezier(.16,1,.3,1)}
  .cta-bar.on{transform:none}
  .cta-bar-in{display:flex;align-items:center;gap:var(--act);min-height:128px}
  .cta-bar-txt{flex:1;display:flex;flex-direction:column;gap:4px}
  .cta-bar .cta-bar-sub{font-size:var(--t-base);color:rgba(247,243,236,.68);letter-spacing:0;line-height:1.35}
  .cta-bar p{margin:0;padding:0;font-size:var(--t-lg);font-weight:400;letter-spacing:-.01em;line-height:1.25}
  .cta-bar-btn{display:inline-flex;align-items:center;height:58px;padding:0 32px;border-radius:999px;background:var(--paper);color:var(--brown);font-size:var(--t-sm);font-weight:500;white-space:nowrap;flex:none}
  .cta-short{display:none}
  .cta-bar-btn:hover{background:#EDE4D8}
  .cta-bar-x{width:32px;height:32px;border:0;padding:0;background:none;color:var(--paper);opacity:.6;cursor:pointer;display:grid;place-items:center;flex:none;margin-right:-8px}
  .cta-bar-x:hover{opacity:1}
  .cta-bar-x i{position:relative;width:12px;height:12px;display:block}
  .cta-bar-x i::before,.cta-bar-x i::after{content:"";position:absolute;left:0;right:0;top:5.5px;height:1.2px;background:currentColor;transform:rotate(45deg)}
  .cta-bar-x i::after{transform:rotate(-45deg)}
  @media (max-width:640px){.cta-bar-in{gap:var(--head);min-height:96px}.cta-bar p{font-size:var(--t-base)}.cta-bar .cta-bar-sub{display:none}.cta-long{display:none}.cta-short{display:inline}.cta-bar-btn{height:46px;padding:0 20px}}
  @media (prefers-reduced-motion:reduce){.cta-bar{transition:none}}
  /* kontakt: veći uvodni tekst ispod naslova; jasnija polja forme */
  body .k-page h1{grid-column:1 / -1;max-width:none}
  body .k-page .txt{grid-column:1 / span 8;margin-top:var(--head)}
  body .k-page .txt p{padding:0;font-size:var(--t-md);line-height:1.45;letter-spacing:-.01em;color:var(--ink);max-width:36em}
  body .field input,body .field select,body .field textarea{border:1px solid #D9CBB9}
  body .field input:hover,body .field select:hover,body .field textarea:hover{border-color:#C4B29D}
  body .field input:focus,body .field select:focus,body .field textarea:focus{border-color:#C4B29D;outline:none}
  body .field label{color:var(--text)}
  body .field input::placeholder,body .field textarea::placeholder{color:#9A8878}
  body .consent input{border-color:#B9A690}
  /* jasnija navigacija: naziv lijevo, glavne stranice u sredini, poziv i izbornik desno */
  body .wrap.nav,body .overlay > .wrap.ov-top{grid-template-columns:1fr auto 1fr}
  .nav-main{display:flex;align-items:center;gap:clamp(24px,2.6vw,44px);justify-self:center}
  body .nav-main .nav-k{font-size:var(--t-sm);font-weight:500 !important;color:var(--ink);white-space:nowrap}
  .nav-end{justify-self:end;display:flex;align-items:center;gap:clamp(20px,2vw,32px)}
  .nav-cta{display:inline-flex;align-items:center;height:42px;padding:0 20px;border-radius:999px;background:var(--brown);color:var(--paper);font-size:var(--t-sm);font-weight:500;white-space:nowrap;transition:background-color .3s ease,color .3s ease}
  .nav-cta:hover{background:var(--gold);color:var(--ink)}
  .ov-top .nav-cta,body.is-dark header .nav-cta{background:var(--paper);color:var(--brown)}
  body .menu-btn{gap:12px}
  .menu-btn > span{font-size:var(--t-sm);font-weight:500}
  .menu-btn i{width:22px}
  /* zaglavlje dobiva pozadinu čim se stranica pomakne, pa poveznice ostaju čitljive */
  header{transition:background-color .4s ease,box-shadow .4s ease}
  body.scrolled header{background:rgba(243,236,227,.94);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);box-shadow:0 1px 0 rgba(58,42,33,.1)}
  body.scrolled.is-dark header{background:rgba(58,42,33,.94);box-shadow:0 1px 0 rgba(247,243,236,.12)}
  body.is-dark header .nav-main .nav-k{color:var(--paper)}
  /* trenutna stranica: stalno podcrtana */
  header .nav-main .nav-k[aria-current]{background-size:100% 2px}
  @media (max-width:1100px){.nav-main{gap:24px}.nav-cta{display:none}}
  @media (max-width:900px){.nav-main{display:none}body .wrap.nav,body .overlay > .wrap.ov-top{grid-template-columns:1fr auto}body .overlay > .wrap.ov-top > span{display:none}}
  @media (max-width:640px){.nav-end{gap:0}body .nav-end .menu-btn{justify-self:end}}
  /* padajući izbornik umjesto izbornika preko cijelog ekrana */
  .nav-dd{display:inline-flex;align-items:center;gap:6px;border:0;background-color:transparent;font:inherit;cursor:pointer;color:var(--ink)}
  .nav-dd .chev{width:10px;height:10px;transition:transform .3s ease}
  .nav-dd[aria-expanded="true"] .chev{transform:rotate(180deg)}
  .nav-dd[aria-expanded="true"]{background-size:100% 2px}
  body.is-dark header .nav-dd{color:var(--paper)}
  @media (min-width:901px){body .nav-end .menu-btn{display:none}}
  header.np-open{background:rgba(243,236,227,.98);box-shadow:0 1px 0 rgba(58,42,33,.1)}
  body.is-dark header.np-open{background:rgba(58,42,33,.98)}
  .np{border-top:1px solid rgba(58,42,33,.1);background:#F3ECE3;color:var(--ink);max-height:calc(100vh - var(--nav));overflow-y:auto;box-shadow:0 24px 48px -24px rgba(58,42,33,.35)}
  .np:not([hidden]){animation:npIn .35s cubic-bezier(.16,1,.3,1)}
  @keyframes npIn{from{opacity:0;transform:translateY(-8px)}to{opacity:1;transform:none}}
  @media (prefers-reduced-motion:reduce){.np:not([hidden]){animation:none}}
  .np-in{display:grid;gap:var(--act);padding-top:var(--act);padding-bottom:var(--act)}
  .np-pages{display:none}
  .np-h{display:flex;justify-content:space-between;align-items:center;font-size:var(--t-sm);font-weight:500;color:var(--muted);margin-bottom:var(--kick)}
  .np-h a{display:inline-flex;align-items:center;gap:8px;color:var(--ink)}
  .np-h a svg{width:14px;height:14px}
  .np-h a:hover{color:var(--gold-d)}
  .np-grid{list-style:none;display:grid;grid-template-columns:repeat(3,1fr);gap:4px var(--head)}
  .np-grid a{display:flex;align-items:center;gap:16px;padding:14px 16px;margin:0 -16px;border-radius:14px;transition:background-color .2s ease}
  .np-grid a:hover,.np-grid a[aria-current]{background:#FFFFFF}
  .np-grid .ic{width:28px;height:28px;color:var(--brown)}
  .np-grid a:hover .ic{color:var(--gold-d)}
  .np-grid b{display:block;font-weight:400;font-size:var(--t-base);letter-spacing:-.01em;line-height:1.25}
  .np-grid small{display:block;font-size:var(--t-xs);color:var(--muted)}
  .np-info{display:flex;flex-wrap:wrap;gap:8px 32px;padding-top:var(--head);border-top:1px solid var(--line);font-size:var(--t-sm);color:var(--muted)}
  .np-info a:hover{color:var(--ink)}
  @media (max-width:900px){
    .np{height:calc(100vh - var(--nav))}
    .np-pages{display:flex;flex-direction:column;gap:2px}
    .np-pages a{font-size:var(--t-lg);letter-spacing:-.02em;line-height:1.3;padding:4px 0}
    .np-pages a[aria-current]{color:var(--gold-d)}
    .np-grid{grid-template-columns:1fr 1fr}
  }
  @media (max-width:640px){.np-grid{grid-template-columns:1fr}.np-grid a{padding:10px 16px}}
  /* podnožje: velik naziv ureda, stupci poveznica */
  footer.ft{background:var(--brown);color:rgba(247,243,236,.72);padding:var(--block) 0 0}
  .ft-word{font-size:clamp(44px,8.4vw,148px);letter-spacing:-.045em;line-height:.92;color:var(--paper);margin-bottom:var(--block)}
  .ft-word span{color:var(--gold)}
  .ft-cols{display:grid;grid-template-columns:2fr 1fr 1.2fr;gap:var(--gap);padding-bottom:var(--block)}
  .ft-h{font-size:var(--t-sm);font-weight:500;color:var(--gold);margin-bottom:var(--head)}
  .ft ul{list-style:none;display:grid;gap:10px;font-size:var(--t-sm);line-height:1.4}
  .ft a{color:var(--paper);transition:color .2s ease}
  .ft a:hover{color:var(--gold)}
  .ft-svc{grid-template-columns:1fr 1fr;column-gap:var(--gap)}
  .ft-svc a{display:inline-flex;align-items:center;gap:10px}
  .ft-svc .ic{width:18px;height:18px;color:var(--gold)}
  footer.ft .legal{border-top:1px solid rgba(247,243,236,.14);color:rgba(247,243,236,.5)}
  @media (max-width:1000px){.ft-cols{grid-template-columns:1fr 1fr}.ft-cols > div:first-child{grid-column:1 / -1}}
  @media (max-width:640px){.ft-cols{grid-template-columns:1fr}.ft-svc{grid-template-columns:1fr}}
  /* panel izbornika u širini sadržaja stranice */
  body header .wrap.np-in{max-width:var(--wrap);padding-left:var(--pad);padding-right:var(--pad)}
  /* kontakt sekcija uvijek tamna (ne ovisi o boji pozadine pri brzom skrolanju) */
  body section.cta{background:var(--brown)}
  body .cta,body .cta p{color:#E6DCD2}
  body .cta .cinfo a,body .cta .cinfo div{color:var(--paper)}
  body .cta .cinfo small{color:rgba(247,243,236,.55)}
  body .cta .cinfo{border-top-color:rgba(247,243,236,.18)}
  body .cta .btn{background:var(--paper);color:var(--brown)}
  /* @kraj-izbornika */
"""

THEME_CSS = r"""  /* @tema: bijela pozadina, crna slova, plavi akcent, sivi blokovi, Inter */
  :root{--font:"Inter",system-ui,-apple-system,sans-serif;
    --paper:#FFFFFF;--bg:#FFFFFF;--ink:#0B0B0C;--text:#26262A;--muted:#6B6B73;--line:#E4E4E7;--tint:#F3F3F5;--grey:#F3F3F5;
    --blue:#3A2A21;--blue-d:#261A14;--brown:#0B0B0C;--brown-d:#000;--deep:#0B0B0C;--champ:#6B6B73;--gold:#3A2A21;--gold-d:#3A2A21;
    --t-xs:14px;--t-sm:16px;--t-base:19px;--t-md:23px;--t-lg:30px;--t-xl:clamp(34px,3.6vw,48px);--t-sec:clamp(44px,5.6vw,84px);
    --sec:clamp(88px,9vw,152px);--block:clamp(56px,6vw,96px);--r:28px}
  body{background:#FFFFFF !important;color:var(--text);font-size:var(--t-base);line-height:1.5;letter-spacing:-.011em}
  body h1,body h2,body h3,body h4,body h5{font-weight:500 !important;letter-spacing:-.035em;color:var(--ink)}
  ::selection{background:var(--blue);color:#fff}
  html{scrollbar-color:#CFCFD4 transparent}
  ::-webkit-scrollbar-thumb{background:#CFCFD4}
  .logo-mark{filter:brightness(0)}
  .logo{font-size:var(--t-base);font-weight:600}
  main > section + section::before{display:none !important}
  .kicker,.content .label{color:var(--blue) !important;font-weight:500}
  /* gumbi: plavi, sekundarni sivi */
  body .btn,body .cta .btn,body .aside .btn,body .nav-cta{background:var(--blue) !important;color:#fff !important;box-shadow:none}
  body .btn.line{background:var(--grey) !important;color:var(--ink) !important}
  body .btn:hover,body .btn:not(.line):hover,body .cta .btn:hover,body .aside .btn:hover,body .nav-cta:hover{background:var(--blue-d) !important;color:#fff !important}
  body .btn.line:hover{background:#E6E6EA !important;color:var(--ink) !important}
  .btn{height:56px;padding:0 28px;font-size:var(--t-sm)}
  /* zaglavlje */
  body.scrolled header,header.np-open{background:rgba(255,255,255,.96) !important;box-shadow:0 1px 0 var(--line) !important}
  body header .menu-btn,body header .logo,body header .nav-main .nav-k,body header .nav-dd{color:var(--ink) !important}
  body .nav-main .nav-k{font-size:var(--t-sm)}
  .nav-cta{height:44px}
  /* izbornik usluga: lijevo područja, desno usluge odabranog područja */
  .np{background:#fff;border-top:1px solid var(--line);box-shadow:0 30px 60px -30px rgba(0,0,0,.25)}
  .np-in{padding-top:var(--act);padding-bottom:var(--act)}
  .np-cols{display:grid;grid-template-columns:minmax(280px,340px) 1fr;gap:var(--gap);align-items:stretch}
  .np-cats{list-style:none;display:grid;gap:2px}
  .np-cats a{display:flex;align-items:center;gap:14px;padding:12px 14px;border-radius:12px;font-size:var(--t-base);color:var(--ink);transition:background-color .15s ease}
  .np-cats .ic{width:22px;height:22px;color:var(--muted)}
  .np-cats span{flex:1}
  .np-cats .rchev{width:12px;height:12px;color:var(--muted);opacity:0}
  .np-cats a.on{background:var(--grey)}
  .np-cats a.on .ic{color:var(--blue)}
  .np-cats a.on .rchev{opacity:1}
  .np-subs{background:var(--grey);border-radius:20px;padding:32px 36px}
  .np-sub[hidden]{display:none}
  .np-sub-h{font-size:var(--t-lg);font-weight:500;letter-spacing:-.03em;color:var(--ink);line-height:1.1}
  .np-sub-d{margin-top:10px;font-size:var(--t-sm);color:var(--muted);max-width:40em}
  .np-sub ul{list-style:none;display:grid;grid-template-columns:1fr 1fr;gap:2px 32px;margin:24px 0}
  .np-sub li a{display:block;padding:9px 0;border-bottom:1px solid #E1E1E6;font-size:var(--t-sm);color:var(--ink)}
  .np-sub li a:hover{color:var(--blue)}
  .np-all{display:inline-flex;align-items:center;gap:8px;font-size:var(--t-sm);font-weight:500;color:var(--blue)}
  .np-all svg{width:14px;height:14px}
  .np-all:hover{color:var(--blue-d)}
  .np-h{color:var(--muted)}
  .np-h a{color:var(--blue)}
  @media (max-width:900px){.np-cols{grid-template-columns:1fr}.np-subs{display:none}.np-cats .rchev{opacity:1}.np-cats a.on{background:none}.np-cats a.on .ic{color:var(--muted)}
    .np-pages a{font-size:var(--t-lg)}}
  /* sivi blokovi: zaobljene plohe unutar širine sadržaja */
  .about > .wrap,.lawyer > .wrap,section.cta > .wrap,.team > .wrap{background:var(--grey);border-radius:var(--r);
    width:calc(100% - 2 * var(--pad));max-width:calc(var(--wrap) - 2 * var(--pad));padding:clamp(40px,6vw,96px) clamp(28px,5vw,88px)}
  body section.about,body section.cta{background:transparent !important}
  .about .block{color:var(--ink) !important;font-weight:400;font-size:clamp(30px,3.6vw,56px);letter-spacing:-.03em;line-height:1.15}
  .about .count{color:var(--blue) !important}
  body .cta,body .cta p,body .cta .txt p{color:var(--ink) !important}
  body .cta h2{color:var(--blue) !important;font-size:var(--t-sm) !important}
  body .cta .txt p{font-size:clamp(28px,3.2vw,48px);letter-spacing:-.03em;line-height:1.15}
  body .cta .cinfo{border-top-color:#DCDCE1 !important}
  body .cta .cinfo a,body .cta .cinfo div{color:var(--ink) !important}
  body .cta .cinfo small{color:var(--muted) !important}
  /* naslovnica */
  .hero{padding-top:calc(var(--nav) + var(--block))}
  .hero h1{font-size:clamp(48px,7.4vw,128px) !important;letter-spacing:-.05em !important;line-height:.95 !important;max-width:14ch}
  .hero .intro{font-size:clamp(20px,1.7vw,24px) !important;color:var(--text) !important;max-width:30em}
  .hero-act{display:flex;flex-wrap:wrap;gap:12px;margin-top:var(--act)}
  .hero .img img{border-radius:var(--r)}
  .hero .addr,.hero .addr a{color:var(--muted) !important}
  body .services h3.title{font-size:var(--t-sec)}
  .lawyer .img img,.team .img img{border-radius:20px}
  .lawyer h3,.team h2{font-size:clamp(36px,4.4vw,64px)}
  .lawyer .role{color:var(--muted)}
  .team p{font-size:var(--t-base);line-height:1.6}
  .news-item .im img,.map-frame{border-radius:16px}
  .news-item .im{border-radius:16px}
  .news-item,.news-grid{border-color:var(--line) !important}
  .map-frame{background:var(--grey)}
  /* stranice usluga */
  .content p,.content li{font-size:var(--t-base);line-height:1.6}
  .c-img img,.a-fig img,.s-img img{border-radius:var(--r)}
  .cat-ic,.aside-cat .ic{color:var(--blue) !important}
  .side-nav a{font-size:var(--t-sm)}
  .side-nav a[aria-current],.side-nav a[aria-current] .ic{color:var(--blue) !important}
  .sub-list a:hover b{color:var(--blue)}
  .crumbs a{color:var(--ink) !important}
  .crumbs .ic{color:var(--blue)}
  .sub-foot .more,.more{color:var(--blue)}
  .content ul li{border-color:var(--line)}
  /* podnožje: svijetlo, siva ploha */
  footer.ft{background:var(--grey);color:var(--text);margin-top:var(--sec)}
  .ft-word{color:var(--ink);font-size:clamp(40px,6.4vw,112px);font-weight:500;letter-spacing:-.05em}
  .ft-word span{color:var(--blue)}
  .ft-h{color:var(--muted);font-weight:500}
  .ft a{color:var(--ink)}
  .ft a:hover{color:var(--blue)}
  .ft-svc .ic{color:var(--blue)}
  .ft ul{font-size:var(--t-sm)}
  footer.ft .legal{border-top-color:#DCDCE1;color:var(--muted)}
  @media (max-width:640px){:root{--t-base:17px;--t-md:20px;--t-lg:26px;--r:20px}
    .about > .wrap,.lawyer > .wrap,section.cta > .wrap,.team > .wrap{width:calc(100% - 2 * var(--pad))}}
  /* jednostavnije: slike bez kosog otkrivanja */
  body .tone img{clip-path:none !important;transform:none !important;transition:none !important}
  /* na sivoj plohi sekundarni gumb je bijel */
  .about .btn.line,.lawyer .btn.line,.cta .btn.line,.np-subs .btn.line{background:#fff !important}
  .about .btn.line:hover{background:#fff !important;color:var(--blue) !important}
  /* plutajuća navigacija: izdvojena traka s blurom, smanji se pri skrolanju */
  body header{top:16px;left:50%;right:auto;width:min(1180px,calc(100% - 32px));transform:translateX(-50%);border-radius:999px;
    background:rgba(255,255,255,.72) !important;-webkit-backdrop-filter:blur(18px) saturate(1.6);backdrop-filter:blur(18px) saturate(1.6);
    border:1px solid rgba(0,0,0,.07);box-shadow:0 10px 40px -12px rgba(0,0,0,.18) !important;
    transition:width .5s cubic-bezier(.16,1,.3,1),top .5s cubic-bezier(.16,1,.3,1),background-color .3s ease}
  body.scrolled header,body header.np-open{background:rgba(255,255,255,.82) !important}
  body.scrolled header{top:10px;width:min(760px,calc(100% - 24px))}
  body header .wrap.nav{max-width:none;height:64px;padding:0 8px 0 22px;grid-template-columns:1fr auto 1fr;transition:height .5s cubic-bezier(.16,1,.3,1)}
  body.scrolled header .wrap.nav{height:52px;padding-left:18px}
  header .logo{font-size:var(--t-sm);gap:10px}
  header .logo-mark{height:22px}
  .lg-a{display:inline-block;max-width:12em;overflow:hidden;vertical-align:bottom;white-space:nowrap;margin-right:.3em;transition:margin .5s cubic-bezier(.16,1,.3,1),max-width .5s cubic-bezier(.16,1,.3,1),opacity .3s ease}
  body.scrolled .lg-a{max-width:0;opacity:0;margin-right:0}
  body .nav-dd{font-size:var(--t-sm);font-weight:500;padding:10px 16px !important;border-radius:999px;background-image:none !important;transition:background-color .2s ease}
  body .nav-dd:hover,body .nav-dd[aria-expanded="true"]{background-color:rgba(0,0,0,.05)}
  body .nav-dd[aria-current]{color:var(--blue) !important}
  body .nav-cta{display:inline-flex !important;height:48px;padding:0 24px;border-radius:999px;transition:height .5s cubic-bezier(.16,1,.3,1),background-color .2s ease}
  body.scrolled .nav-cta{height:38px;padding:0 18px}
  body .menu-btn{display:none !important}
  .hero{padding-top:calc(64px + 16px + var(--block))}
  .s-hero{padding-top:calc(64px + 16px + var(--block)) !important}
  /* panel ispod plutajuće trake */
  body .np{position:absolute;top:calc(100% + 10px);left:50%;transform:translateX(-50%);width:min(1120px,calc(100vw - 32px));height:auto !important;
    max-height:calc(100vh - 110px);border:1px solid rgba(0,0,0,.07);border-radius:24px;background:rgba(255,255,255,.94);
    -webkit-backdrop-filter:blur(18px);backdrop-filter:blur(18px)}
  .np:not([hidden]){animation:npIn2 .3s cubic-bezier(.16,1,.3,1)}
  @keyframes npIn2{from{opacity:0;transform:translate(-50%,-6px)}to{opacity:1;transform:translateX(-50%)}}
  body header .wrap.np-in{padding:24px}
  .np-foot{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px 32px;padding-top:18px;border-top:1px solid var(--line)}
  body .np-pages{display:flex !important;flex-direction:row;flex-wrap:wrap;gap:6px 24px}
  body .np-pages a{font-size:var(--t-sm) !important;color:var(--ink);padding:0}
  .np-pages a:hover{color:var(--blue)}
  .np-foot .np-info{border:0;padding:0}
  @media (max-width:900px){.np-cols{gap:0}}
  @media (max-width:640px){body header .wrap.nav{padding:0 6px 0 16px}body .nav-dd{padding:8px 12px !important}body .nav-cta{padding:0 16px;height:42px}
    .lg-a{max-width:0;opacity:0;margin-right:0}.np-foot{flex-direction:column;align-items:flex-start}}
  body .nav-main{display:flex !important}
  body header .wrap.nav{grid-template-columns:1fr auto 1fr !important}
  body .nav-end{justify-self:end}
  body .np{background:#fff}
  /* font: Hedvig Letters Serif za naslove, Hedvig Letters Sans za tekst */
  :root{--font:"Hedvig Letters Sans",system-ui,-apple-system,sans-serif;--serif:"Newsreader",Georgia,serif}
  body{letter-spacing:-.005em}
  body h1,body h2,body h3,body h4,body h5,.about .block,body .cta .txt p,.ft-word,.np-sub-h,.sub-t b,.news-item h3,.aside-cat{font-family:var(--serif);font-weight:400 !important;letter-spacing:-.02em}
  .hero h1{letter-spacing:-.03em !important;line-height:1 !important}
  body .kicker,body .cta h2,.np-h{font-family:var(--font);letter-spacing:0}
  .logo{font-weight:400}
  body .nav-dd,body .nav-cta,.btn,.svc-all,.np-all{font-weight:400 !important}
  /* oštri rubovi */
  *,*::before,*::after{border-radius:0 !important}
  /* ikone: crne, jedan detalj u plavoj */
  .ic .acc{stroke:var(--blue)}
  .cat-ic,.aside-cat .ic,.ft-svc .ic,.crumbs .ic,.np-cats a.on .ic,.np-cats .ic,.side-nav a .ic,.side-nav a[aria-current] .ic{color:var(--ink) !important;opacity:1}
  /* širi container */
  :root{--wrap:1520px}
  body header{width:min(1320px,calc(100% - 32px))}
  body .np{width:min(1280px,calc(100vw - 32px))}
  /* logo u akcentnoj boji, uvijek pun */
  body header a.logo{color:var(--blue) !important;gap:10px}
  .logo-mk{display:block;width:20px;height:25px;flex:none;background:var(--blue);-webkit-mask-size:contain;mask-size:contain;-webkit-mask-repeat:no-repeat;mask-repeat:no-repeat;-webkit-mask-position:center;mask-position:center}
  body.scrolled header{width:min(860px,calc(100% - 24px))}
  @media (max-width:640px){.lg-t{display:flex;flex-direction:column;font-size:14px;line-height:1.1}.logo-mk{width:18px;height:23px}}
  /* jednostavan izbornik: samo područja */
  body .np{width:min(820px,calc(100vw - 32px))}
  .np-list{list-style:none;display:grid;grid-template-columns:repeat(3,1fr);gap:2px}
  .np-list a{display:flex;align-items:center;gap:12px;padding:12px 14px;font-size:var(--t-sm);color:var(--ink);transition:background-color .15s ease}
  .np-list a:hover,.np-list a[aria-current]{background:var(--grey)}
  .np-list .ic{width:22px;height:22px;color:var(--ink)}
  @media (max-width:900px){.np-list{grid-template-columns:1fr 1fr}}
  @media (max-width:640px){.np-list{grid-template-columns:1fr}}
  @media (max-width:640px){body header .wrap.nav{grid-template-columns:1fr auto auto !important;column-gap:6px}body .nav-main{justify-self:end}}
  /* ---- izgled v2 ---- */
  /* izbornik: panel spojen s trakom, iste širine */
  body .np{top:100%;left:-1px;right:-1px;width:auto;transform:none;border:1px solid rgba(0,0,0,.07);border-top:1px solid var(--line);
    background:#fff;box-shadow:0 24px 40px -24px rgba(0,0,0,.25);max-height:calc(100vh - 120px)}
  .np:not([hidden]){animation:npFade .2s ease}
  @keyframes npFade{from{opacity:0}to{opacity:1}}
  body header .wrap.np-in{padding:8px}
  .np-h{display:none}
  .np-list{grid-template-columns:repeat(auto-fill,minmax(230px,1fr)) !important;gap:0}
  .np-list a{padding:14px 16px;font-size:var(--t-sm)}
  .np-list a:hover{background:var(--grey);color:var(--blue)}
  header.np-open .nav-dd{background-color:var(--grey) !important}
  /* znak ureda kao motiv: plavi, oštar */
  .hero .head{position:relative}
  .hero-mk{position:absolute;right:0;top:0;width:clamp(120px,15vw,240px);aspect-ratio:90/114;background:var(--blue);
    -webkit-mask-size:contain;mask-size:contain;-webkit-mask-repeat:no-repeat;mask-repeat:no-repeat}
  @media (max-width:1000px){.hero-mk{display:none}}
  .ft-top{display:flex;justify-content:space-between;align-items:flex-start;gap:var(--gap);margin-bottom:var(--block)}
  .ft-top .ft-word{margin-bottom:0}
  .ft-mk{flex:none;width:clamp(56px,7vw,110px);aspect-ratio:90/114;background:var(--blue);-webkit-mask-size:contain;mask-size:contain;-webkit-mask-repeat:no-repeat;mask-repeat:no-repeat}
  /* kontakt: plavi blok */
  body section.cta > .wrap{background:var(--blue)}
  body .cta,body .cta p,body .cta .txt p,body .cta .cinfo a,body .cta .cinfo div{color:#fff !important}
  body .cta h2,body .cta .cinfo small{color:rgba(255,255,255,.72) !important}
  body .cta .cinfo{border-top-color:rgba(255,255,255,.28) !important}
  body .cta .btn{background:#fff !important;color:var(--blue) !important}
  body .cta .btn:hover{background:var(--ink) !important;color:#fff !important}
  /* zaglavlja stranica: oznaka + naslov + uvod, isto svugdje */
  .crumbs{display:flex;flex-wrap:wrap;align-items:center;gap:6px 0;margin-bottom:var(--head)}
  .crumbs > * + *::before{content:"/";margin:0 12px;color:var(--muted)}
  .crumbs a + a::before{content:none}
  .crumbs .cat-ic{display:inline-flex !important;align-items:center;gap:8px;margin:0 !important;color:var(--ink) !important}
  .crumbs .cat-ic .ic{width:18px !important;height:18px !important}
  .s-hero h1{font-size:clamp(44px,6vw,96px) !important;max-width:18ch}
  .s-hero .lead{color:var(--text) !important}
  /* stranica područja: kazalo i numerirani odjeljci */
  .toc{background:var(--grey);padding:32px 36px;margin:var(--mid) 0}
  .toc-h{font-size:var(--t-sm);color:var(--muted);margin-bottom:14px}
  .content .toc ol{list-style:none;counter-reset:t;display:grid;grid-template-columns:1fr 1fr;gap:0 32px;margin:0;border:0;max-width:none}
  .content .toc li{counter-increment:t;display:block;padding:0;border:0;border-bottom:1px solid #E1E1E6;font-size:var(--t-sm);line-height:1.3}
  .content .toc li::before{display:none}
  .content .toc a{display:flex;gap:12px;padding:10px 0;color:var(--ink);text-decoration:none !important}
  .content .toc a::before{content:counter(t,decimal-leading-zero);color:var(--blue);font-variant-numeric:tabular-nums}
  .content .toc a:hover{color:var(--blue)}
  .svc-sec{display:grid;grid-template-columns:56px 1fr;gap:0 16px;padding:var(--act) 0;border-top:1px solid var(--line);scroll-margin-top:120px}
  .svc-sec-n{font-size:var(--t-sm);color:var(--blue);font-variant-numeric:tabular-nums;padding-top:.5em}
  .content .svc-sec h3{margin:0 0 var(--kick)}
  .svc-sec > div > :last-child{margin-bottom:0}
  @media (max-width:640px){.content .toc ol{grid-template-columns:1fr}.svc-sec{grid-template-columns:1fr}.toc{padding:24px}}
  /* ---- izbornik v3: siva bočna ploha + numerirani popis područja ---- */
  body .np{padding:0;max-height:calc(100vh - 110px);box-shadow:0 30px 50px -30px rgba(0,0,0,.3)}
  .np3{display:grid;grid-template-columns:minmax(240px,30%) 1fr;min-height:100%}
  .np3-side{background:var(--grey);padding:32px;display:flex;flex-direction:column;gap:10px}
  .np3-t{font-family:var(--serif);font-size:clamp(28px,2.4vw,36px);letter-spacing:-.02em;line-height:1.05;color:var(--ink)}
  .np3-d{font-size:var(--t-sm);color:var(--muted)}
  .np3-all{display:inline-flex;align-items:center;gap:8px;margin-top:8px;font-size:var(--t-sm);color:var(--blue)}
  .np3-all svg{width:14px;height:14px;transition:transform .3s cubic-bezier(.16,1,.3,1)}
  .np3-all:hover svg{transform:translateX(4px)}
  .np3-c{margin-top:auto;padding-top:24px;display:flex;flex-direction:column;gap:4px;font-size:var(--t-xs);color:var(--muted)}
  .np3-c a:hover{color:var(--blue)}
  .np3-list{list-style:none;display:grid;grid-template-columns:repeat(3,1fr);padding:16px 24px 20px;column-gap:24px;align-content:start}
  .np3-list a{display:flex;align-items:baseline;gap:12px;padding:16px 0;border-bottom:1px solid var(--line);color:var(--ink)}
  .np3-list .n{font-size:var(--t-xs);color:var(--blue);font-variant-numeric:tabular-nums}
  .np3-list .t{flex:1;font-family:var(--serif);font-size:clamp(19px,1.5vw,22px);letter-spacing:-.015em;line-height:1.2;transition:color .2s ease}
  .np3-list svg{flex:none;align-self:center;width:14px;height:14px;color:var(--blue);opacity:0;transform:translateX(-6px);transition:opacity .2s ease,transform .3s cubic-bezier(.16,1,.3,1)}
  .np3-list a:hover .t,.np3-list a[aria-current] .t{color:var(--blue)}
  .np3-list a:hover svg{opacity:1;transform:none}
  /* gumb: + se okreće u × */
  body .nav-dd{gap:10px}
  .nav-dd .pm{width:11px;height:11px;transition:transform .35s cubic-bezier(.16,1,.3,1)}
  .nav-dd[aria-expanded="true"] .pm{transform:rotate(45deg)}
  body.scrolled .np3-list{grid-template-columns:1fr 1fr}
  @media (max-width:900px){.np3{grid-template-columns:1fr}.np3-side{order:2;padding:24px}.np3-c{margin-top:8px;padding-top:12px}
    .np3-list,body.scrolled .np3-list{grid-template-columns:1fr 1fr;padding:8px 20px 12px}}
  @media (max-width:640px){.np3-list,body.scrolled .np3-list{grid-template-columns:1fr}.np3-list a{padding:13px 0}}
  /* ---- navigacija v4: puna širina, poravnata sa sadržajem, skriva se pri skrolanju ---- */
  body header,body.scrolled header{top:0 !important;left:0;right:0;width:auto !important;transform:none;border:0;border-bottom:1px solid var(--line);
    background:rgba(255,255,255,.86) !important;-webkit-backdrop-filter:blur(16px) saturate(1.5);backdrop-filter:blur(16px) saturate(1.5);box-shadow:none !important;
    transition:transform .45s cubic-bezier(.16,1,.3,1),background-color .3s ease}
  body.nav-hide header{transform:translateY(-100%)}
  body header .wrap.nav,body.scrolled header .wrap.nav{max-width:var(--wrap);height:76px;padding:0 var(--pad);grid-template-columns:auto 1fr auto !important;column-gap:clamp(28px,4vw,64px)}
  body .nav-main{justify-self:start;gap:clamp(20px,2.4vw,36px)}
  body .nav-main .nav-k,body .nav-dd{font-size:var(--t-sm) !important;color:var(--ink) !important;padding:6px 0 !important;background-color:transparent !important;
    background-image:linear-gradient(var(--blue),var(--blue)) !important;background-size:0 1px;background-position:0 100%;background-repeat:no-repeat;transition:background-size .35s cubic-bezier(.16,1,.3,1),color .2s}
  body .nav-main .nav-k:hover,body .nav-dd:hover,body .nav-dd[aria-expanded="true"],body .nav-main .nav-k[aria-current]{background-size:100% 1px;color:var(--blue) !important}
  header.np-open .nav-dd{background-color:transparent !important}
  .nav-tel{font-size:var(--t-sm);color:var(--muted)}
  .nav-tel:hover{color:var(--blue)}
  body .nav-cta,body.scrolled .nav-cta{height:44px;padding:0 22px}
  .hero{padding-top:calc(76px + var(--block)) !important}
  .s-hero{padding-top:calc(76px + var(--block)) !important}
  /* panel usluga preko cijele širine, sadržaj u containeru */
  body .np{top:100%;left:0;right:0;width:auto;border:0;border-bottom:1px solid var(--line);background:#fff;box-shadow:0 30px 50px -30px rgba(0,0,0,.25)}
  .np3{max-width:var(--wrap);margin:0 auto;padding:0 var(--pad)}
  body.scrolled .np3-list{grid-template-columns:repeat(3,1fr)}
  @media (max-width:1000px){.nav-tel{display:none}}
  @media (max-width:760px){.nav-main > .nav-k{display:none !important}body header .wrap.nav,body.scrolled header .wrap.nav{grid-template-columns:1fr auto auto !important;column-gap:16px;height:64px}
    body .nav-main{justify-self:end}.np3{padding:0}.hero,.s-hero{padding-top:calc(64px + var(--block)) !important}}
  @media (max-width:640px){body.scrolled .np3-list{grid-template-columns:1fr}}
  /* jednostavno podnožje */
  footer.ft2{background:#fff;border-top:1px solid var(--line);padding:var(--mid) 0 0;margin-top:var(--sec)}
  .ft2-row{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:24px 48px;padding-bottom:var(--mid)}
  .ft2-logo{display:inline-flex;align-items:center;gap:10px;font-size:var(--t-sm);color:var(--blue)}
  .ft2-nav{display:flex;flex-wrap:wrap;gap:8px 28px;font-size:var(--t-sm)}
  .ft2-nav a,.ft2-c a{color:var(--ink)}
  .ft2-nav a:hover,.ft2-c a:hover{color:var(--blue)}
  .ft2-c{display:flex;flex-wrap:wrap;gap:8px 24px;font-size:var(--t-sm)}
  footer.ft2 .legal{border-top:1px solid var(--line);color:var(--muted)}
  @media (max-width:760px){.ft2-row{flex-direction:column;align-items:flex-start}}
  /* ---- usluge kao obični padajući izbornik ---- */
  .dd{position:relative;display:flex}
  body .np{position:absolute;top:calc(100% + 18px);left:-14px;right:auto;width:300px;padding:6px;border:1px solid var(--line);background:#fff;
    box-shadow:0 20px 40px -20px rgba(0,0,0,.25);max-height:none;overflow:visible}
  .dd-list{list-style:none}
  .dd-list a{display:flex;align-items:center;gap:12px;padding:10px 12px;font-size:var(--t-sm);color:var(--ink);transition:background-color .15s ease}
  .dd-list a:hover,.dd-list a[aria-current]{background:var(--grey);color:var(--blue)}
  .dd-list .ic{width:20px;height:20px;color:var(--ink)}
  @media (max-width:760px){body .np{position:fixed;top:72px;left:12px;right:12px;width:auto}}
  /* ---- naslovnica po uzoru na inspo: fotografija s izjavom i brojkama, siva ploha s naslovom ---- */
  .hero{padding-top:calc(76px + 24px) !important;padding-bottom:var(--sec)}
  .hx-img{position:relative;margin:0;overflow:hidden;background:#111}
  .hx-img img{width:100%;height:clamp(420px,62vh,640px);object-fit:cover;display:block}
  .hx-img::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,0,0,0) 35%,rgba(0,0,0,.62) 100%),linear-gradient(0deg,rgba(0,0,0,.35),rgba(0,0,0,0) 40%)}
  .hx-q{position:absolute;z-index:1;top:clamp(28px,4vw,48px);right:clamp(28px,4vw,48px);width:min(420px,40%);color:#fff}
  .hx-q p{font-family:var(--serif);font-size:clamp(20px,1.7vw,26px);line-height:1.25;letter-spacing:-.01em;color:#fff}
  .hx-by{margin-top:18px;display:flex;flex-direction:column;gap:2px;font-size:var(--t-xs)}
  .hx-by b{font-weight:400;color:#fff}
  .hx-by span{color:rgba(255,255,255,.72)}
  .hx-stats{position:absolute;z-index:1;right:clamp(28px,4vw,48px);bottom:clamp(24px,3.5vw,40px);width:min(420px,40%);display:grid;grid-template-columns:1fr 1fr;gap:24px;color:#fff}
  .hx-stats dt{font-family:var(--serif);font-size:clamp(34px,3vw,46px);line-height:1;letter-spacing:-.02em}
  .hx-stats dd{margin-top:8px;font-size:var(--t-xs);color:rgba(255,255,255,.78);max-width:16em}
  .hx-panel{display:grid;grid-template-columns:1.25fr 1fr;gap:var(--gap);align-items:start;background:var(--grey);padding:clamp(28px,3.4vw,48px)}
  body .hero h1{font-size:clamp(32px,3.2vw,52px) !important;line-height:1.08 !important;letter-spacing:-.02em !important;max-width:16ch}
  body .hero .intro{margin-top:0;font-size:var(--t-base) !important;max-width:30em}
  .hx-r .hero-act{margin-top:24px}
  .hx-panel .btn.line{background:#fff !important}
  @media (max-width:900px){.hx-panel{grid-template-columns:1fr}.hx-img img{height:auto;aspect-ratio:4/5}
    .hx-q,.hx-stats{width:auto;left:24px;right:24px}.hx-img::after{background:linear-gradient(180deg,rgba(0,0,0,.6),rgba(0,0,0,.05) 45%,rgba(0,0,0,.6))}}
  /* oznake iznad sekcija: male, verzalom, u okviru (po uzoru na inspo) */
  body .kicker:not(.crumbs),body .cta h2{display:inline-block;font-size:11px !important;letter-spacing:.12em;text-transform:uppercase;font-weight:500;
    padding:5px 8px;border:1px solid currentColor;line-height:1.2;margin-bottom:var(--head)}
  .hx-q .hx-by{font-family:var(--font);font-size:var(--t-xs);line-height:1.4;letter-spacing:0}
  .hx-q .hx-by b{font-size:var(--t-sm)}
  /* polja forme u novoj paleti */
  body .field input,body .field select,body .field textarea{border-color:#D4D4D8 !important;background:#fff !important}
  body .field input:hover,body .field textarea:hover{border-color:#A1A1AA !important}
  body .field input:focus,body .field textarea:focus{border-color:var(--ink) !important;outline:none}
  body .field input::placeholder,body .field textarea::placeholder{color:#9CA3AF}
  body .consent input{border-color:#A1A1AA}
  body .consent input:checked{background:var(--blue);border-color:var(--blue)}
  /* ==== v5: od ruba do ruba, velika tipografija, jedna ljestvica razmaka ==== */
  :root{--wrap:100%;--pad:clamp(20px,5.5vw,120px);--gap:clamp(16px,2vw,40px);
    --sec:clamp(104px,12vw,232px);--block:clamp(64px,7vw,144px);--mid:clamp(40px,4.4vw,88px);--act:clamp(24px,2.4vw,48px);--head:clamp(16px,1.4vw,28px);--kick:clamp(14px,1.1vw,22px);
    --t-xs:clamp(13px,.8vw,15px);--t-sm:clamp(15px,.95vw,18px);--t-base:clamp(17px,1.15vw,22px);--t-md:clamp(20px,1.5vw,28px);--t-lg:clamp(24px,2vw,38px);
    --t-sec:clamp(48px,7.4vw,160px)}
  .wrap{max-width:none !important}
  body header .wrap.nav,body.scrolled header .wrap.nav{max-width:none;padding:0 var(--pad)}
  /* sekcije: isti razmak; sive plohe od ruba do ruba s istim unutarnjim razmakom */
  section.about,section.lawyer,section.team,section.cta{padding:calc(var(--sec) / 2) 0 !important}
  .about > .wrap,.lawyer > .wrap,section.cta > .wrap,.team > .wrap{width:100% !important;max-width:none !important;padding:var(--block) var(--pad) !important}
  .about .block{font-size:clamp(34px,4.6vw,96px) !important;max-width:22ch}
  body .cta .txt p{font-size:clamp(30px,3.8vw,80px) !important;max-width:22ch}
  .lawyer h3,.team h2{font-size:clamp(40px,5.2vw,112px) !important}
  .lawyer .txt p:last-child,.team p{font-size:var(--t-md) !important;line-height:1.45;max-width:32em}
  /* naslovnica: fotografija od ruba do ruba */
  .hero{padding-bottom:calc(var(--sec) / 2) !important}
  .hero > .wrap{padding:0}
  .hx-img img{height:clamp(480px,78vh,880px)}
  .hx-q,.hx-stats{right:var(--pad);width:min(520px,38%)}
  .hx-q{top:var(--mid)}
  .hx-stats{bottom:var(--mid)}
  .hx-q p{font-size:clamp(20px,1.8vw,34px)}
  .hx-stats dt{font-size:clamp(40px,3.6vw,72px)}
  .hx-panel{padding:var(--mid) var(--pad);gap:var(--mid)}
  body .hero h1{font-size:clamp(36px,3.8vw,80px) !important}
  /* pravne usluge: kartice u nizu */
  .services > .wrap{padding:0}
  .svc-head{display:flex !important;justify-content:space-between;align-items:flex-end;gap:var(--gap);padding:0 var(--pad);margin-bottom:var(--mid) !important}
  body .services h3.title{font-size:var(--t-sec);line-height:.95}
  .svc-nav{display:flex;gap:8px}
  .svc-nav button{width:clamp(48px,3.6vw,64px);aspect-ratio:1;display:grid;place-items:center;border:1px solid var(--ink);background:#fff;color:var(--ink);cursor:pointer;transition:background-color .2s,color .2s,border-color .2s,opacity .2s}
  .svc-nav button svg{width:18px;height:18px}
  .svc-nav button:hover{background:var(--blue);border-color:var(--blue);color:#fff}
  .svc-nav button:disabled{opacity:.3;pointer-events:none}
  .svc-row{list-style:none;display:flex;gap:var(--gap);overflow-x:auto;scroll-snap-type:x mandatory;padding:0 var(--pad);scroll-padding:0 var(--pad);scrollbar-width:none}
  .svc-row::-webkit-scrollbar{display:none}
  .svc-row > li{flex:0 0 clamp(280px,29vw,560px);scroll-snap-align:start}
  .svc-card{display:flex;flex-direction:column;height:100%;min-height:clamp(440px,38vw,680px);padding:var(--act);background:var(--grey);color:var(--ink);transition:background-color .3s ease,color .3s ease}
  .svc-card .n{font-size:var(--t-sm);color:var(--blue);font-variant-numeric:tabular-nums}
  .svc-card .ic{width:clamp(44px,3.6vw,68px);height:clamp(44px,3.6vw,68px);margin-top:var(--mid)}
  .svc-card h4{margin-top:auto;font-size:clamp(32px,3vw,60px);line-height:1;letter-spacing:-.02em}
  .svc-card p{margin-top:var(--head);font-size:var(--t-base);line-height:1.45;color:var(--text)}
  .svc-card ul{list-style:none;margin-top:var(--act);border-top:1px solid #DADADF}
  .svc-card ul li{padding:10px 0;border-bottom:1px solid #DADADF;font-size:var(--t-sm)}
  .svc-card .go{margin-top:var(--act);display:inline-flex;align-items:center;gap:10px;font-size:var(--t-sm);color:var(--blue)}
  .svc-card .go svg{width:16px;height:16px;transition:transform .35s cubic-bezier(.16,1,.3,1)}
  .svc-card:hover{background:var(--blue);color:#fff}
  .svc-card:hover h4,.svc-card:hover p,.svc-card:hover .n,.svc-card:hover .go,.svc-card:hover .ic,.svc-card:hover li{color:#fff !important}
  .svc-card:hover .ic .acc{stroke:#fff}
  .svc-card:hover ul,.svc-card:hover ul li{border-color:rgba(255,255,255,.3)}
  .svc-card:hover .go svg{transform:translateX(6px)}
  @media (max-width:640px){.svc-row > li{flex-basis:82vw}.svc-nav{display:none}}
  /* situacije, karta, podnožje: isti bočni razmak */
  .s-news h2{font-size:var(--t-sec) !important;line-height:.95}
  .news-item h3{font-size:clamp(24px,2.4vw,48px) !important}
  .map-frame{aspect-ratio:21/8}
  footer.ft2{padding-top:var(--mid)}
  .ft2-row{padding-bottom:var(--mid)}
  /* podstranice: veće zaglavlje */
  .s-hero{padding-bottom:var(--mid) !important}
  .s-hero h1{font-size:clamp(44px,6.4vw,136px) !important}
  .s-hero .lead{font-size:var(--t-md) !important;max-width:34em}
  /* ==== v6: margine, tekst naslovnice iznad fotografije, kartice usluga koje se slažu ==== */
  :root{--pad:clamp(20px,6vw,140px)}
  .hero > .wrap,.services > .wrap{padding:0 var(--pad) !important}
  .about > .wrap,.lawyer > .wrap,section.cta > .wrap,.team > .wrap{width:auto !important;margin:0 var(--pad) !important;padding:var(--block) var(--mid) !important}
  .hx-head{display:grid;grid-template-columns:1.4fr 1fr;gap:var(--mid);align-items:end;padding:var(--block) 0 var(--mid)}
  body .hero h1{font-size:clamp(44px,6vw,128px) !important;line-height:1 !important;letter-spacing:-.03em !important;max-width:14ch}
  .hx-r .intro{font-size:var(--t-md) !important}
  .hx-img img{height:clamp(440px,70vh,820px)}
  .svc-head{padding:0 !important}
  .svc-stack{border-top:0 !important;display:flex;flex-direction:column;gap:var(--gap)}
  .svc-stack > .svc{position:sticky;top:calc(96px + (var(--i,0) * 14px));grid-template-columns:repeat(12,1fr);background:var(--grey);padding:var(--mid);border:0;
    border-top:1px solid #DADADF;box-shadow:0 -24px 40px -32px rgba(0,0,0,.25);min-height:clamp(360px,42vh,520px);align-content:start}
  .svc-n{position:absolute;top:var(--mid);right:var(--mid);font-size:var(--t-sm);color:var(--blue);font-variant-numeric:tabular-nums}
  .svc-stack .svc-ic .ic{width:clamp(40px,3.2vw,60px);height:clamp(40px,3.2vw,60px)}
  .svc-stack .svc h4{font-size:clamp(34px,3.6vw,76px)}
  .svc-stack .tags{padding-top:12px}
  .svc-stack .tags li:nth-child(-n+2){border-top-color:#DADADF}
  .svc-stack .tags a{border-bottom-color:#DADADF;font-size:var(--t-base)}
  @media (max-width:1000px){.hx-head{grid-template-columns:1fr;align-items:start}.svc-stack > .svc{grid-template-columns:48px 1fr}}
  @media (max-width:640px){.svc-stack > .svc{position:relative;top:auto;grid-template-columns:1fr;padding:var(--act)}.svc-n{top:var(--act);right:var(--act)}
    .about > .wrap,.lawyer > .wrap,section.cta > .wrap,.team > .wrap{margin:0 !important;padding:var(--block) var(--pad) !important}}
  /* bez sjena: odvajanje samo linijama */
  *,*::before,*::after{box-shadow:none !important}
  .svc-stack > .svc{border:1px solid #DADADF}
  /* izjava klijenta: bijela kartica na fotografiji */
  .hx-img::after{display:none}
  .hx-card{position:absolute;right:var(--act);bottom:var(--act);width:min(440px,calc(100% - 2 * var(--act)));background:#fff;color:var(--ink)}
  .hx-quote{padding:var(--act)}
  .hx-quote p{font-family:var(--serif);font-size:clamp(20px,1.6vw,28px);line-height:1.25;letter-spacing:-.01em}
  .hx-quote .hx-who{margin-top:14px;font-family:var(--font);font-size:var(--t-xs);letter-spacing:0;color:var(--muted)}
  .hx-num{display:grid;grid-template-columns:1fr 1fr;border-top:1px solid var(--line)}
  .hx-num div{padding:16px var(--act)}
  .hx-num div + div{border-left:1px solid var(--line)}
  .hx-num dt{font-family:var(--serif);font-size:clamp(28px,2.2vw,40px);line-height:1;color:var(--blue)}
  .hx-num dd{margin-top:6px;font-size:var(--t-xs);color:var(--muted)}
  @media (max-width:640px){.hx-card{position:static;width:auto;background:var(--grey)}}
  /* Newsreader za naslove; bez plavih okvira */
  body h1,body h2,body h3,body h4,body h5,body .about .block,body .cta .txt p,body .news-item h3,body .hx-quote p,body .hx-num dt,body .np3-t{font-weight:500 !important}
  body .cta h2{font-weight:500 !important}
  h1 *,h2 *,h3 *,h4 *{font-weight:inherit}
  body .kicker:not(.crumbs),body .cta h2{border:0 !important;padding:0 !important}
  :focus:not(:focus-visible){outline:none !important}
  :focus-visible{outline:1px solid var(--ink) !important;outline-offset:3px}
  /* ==== izbornik v5: logo lijevo, desno Kontakt i veliki izbornik usluga ==== */
  body header,body.scrolled header{border:0 !important}
  body header .wrap.nav,body.scrolled header .wrap.nav{grid-template-columns:1fr auto !important}
  .nav-end{display:flex;align-items:center;gap:clamp(8px,1vw,14px)}
  .nav-menu{display:inline-flex;align-items:center;gap:14px;height:44px;padding:0 18px;border:0;background:var(--ink);color:#fff;font:inherit;font-size:var(--t-sm);cursor:pointer;transition:background-color .2s}
  .nav-menu:hover{background:var(--blue)}
  .nm-i{position:relative;width:18px;height:10px}
  .nm-i i{position:absolute;left:0;right:0;height:1.5px;background:currentColor;transition:transform .35s cubic-bezier(.16,1,.3,1),top .35s cubic-bezier(.16,1,.3,1)}
  .nm-i i:first-child{top:0}.nm-i i:last-child{top:8.5px}
  .nav-menu[aria-expanded="true"] .nm-i i:first-child{top:4.25px;transform:rotate(45deg)}
  .nav-menu[aria-expanded="true"] .nm-i i:last-child{top:4.25px;transform:rotate(-45deg)}
  .nav-cta{background:var(--blue) !important}
  .mm{position:fixed;top:76px;left:0;right:0;height:calc(100vh - 76px);height:calc(100dvh - 76px);overflow-y:auto;background:#fff;z-index:-1;animation:mmIn .45s cubic-bezier(.16,1,.3,1)}
  @keyframes mmIn{from{opacity:0;transform:translateY(-12px)}to{opacity:1;transform:none}}
  .mm[hidden]{display:none}
  body.mm-open{overflow:hidden}
  body.mm-open header{background:#fff !important}
  .mm-in{display:grid;grid-template-columns:1fr minmax(240px,22%);gap:var(--block);padding:var(--mid) var(--pad) var(--block)}
  .mm-list{list-style:none;display:grid;grid-template-columns:1fr 1fr;column-gap:var(--mid)}
  .mm-list a{display:flex;align-items:baseline;gap:clamp(12px,1.2vw,22px);padding:clamp(8px,.9vw,16px) 0;color:var(--ink);transition:color .2s}
  .mm-list .n{font-size:var(--t-sm);color:var(--blue);font-variant-numeric:tabular-nums;min-width:2ch}
  .mm-list .t{font-family:var(--serif);font-weight:500;font-size:clamp(30px,3.4vw,68px);line-height:1;letter-spacing:-.025em;transition:transform .4s cubic-bezier(.16,1,.3,1)}
  .mm-list a:hover,.mm-list a[aria-current]{color:var(--blue)}
  .mm-list a:hover .t{transform:translateX(10px)}
  .mm-side{display:flex;flex-direction:column;justify-content:space-between;gap:var(--mid);padding-top:clamp(8px,.9vw,16px)}
  .mm-pages{list-style:none;display:flex;flex-direction:column;gap:12px}
  .mm-pages a{font-size:var(--t-md);color:var(--ink)}
  .mm-pages a:hover,.mm-pages a[aria-current]{color:var(--blue)}
  .mm-c{display:flex;flex-direction:column;gap:6px;font-size:var(--t-sm);color:var(--muted)}
  .mm-c a{color:var(--ink)}.mm-c a:hover{color:var(--blue)}
  @media (max-width:1000px){.mm-in{grid-template-columns:1fr}.mm-list{grid-template-columns:1fr}}
  @media (max-width:760px){.mm{top:64px;height:calc(100dvh - 64px)}.nav-menu{padding:0 14px}.nav-cta{padding:0 14px !important}
    body header .wrap.nav,body.scrolled header .wrap.nav{grid-template-columns:1fr auto !important}}
  @media (max-width:420px){.nm-t{display:none}.lg-t{font-size:13px}}
  /* bez dodanih rubova */
  .svc-stack > .svc{border:0 !important}
  .svc-stack > .svc:nth-child(even){background:#EAEAED}
  footer.ft2,footer.ft2 .legal{border-top:0 !important}
  .hx-num{border-top:0}.hx-num div + div{border-left:0}
  body .field input,body .field select,body .field textarea{border:0 !important;background:var(--grey) !important}
  body .field input:focus,body .field textarea:focus{background:#E8E8EC !important}
  /* ==== izbornik v6: plava ploča, jednak razmak od vrha i desnog ruba ==== */
  body header a.logo{gap:12px}
  header .logo .lg-t{font-size:clamp(17px,1.15vw,21px)}
  header .logo-mk{width:24px;height:30px}
  .mm{--g:clamp(10px,1.2vw,20px);position:fixed;z-index:200;top:var(--g);right:calc(var(--g) - var(--sg,0px));bottom:var(--g);width:min(760px,calc(100vw - 2 * var(--g)));height:auto;left:auto;
    display:flex;flex-direction:column;background:var(--blue);color:#fff;overflow-y:auto;padding:0 clamp(24px,2.6vw,48px) clamp(24px,2.6vw,40px);animation:mmIn .5s cubic-bezier(.16,1,.3,1)}
  @keyframes mmIn{from{opacity:0;transform:translateX(24px)}to{opacity:1;transform:none}}
  .mm[hidden]{display:none}
  .mm-bg{position:fixed;inset:0;z-index:199;background:rgba(11,11,12,.35);opacity:0;pointer-events:none;transition:opacity .35s ease}
  body.mm-open .mm-bg{opacity:1;pointer-events:auto}
  body.mm-open header{background:rgba(255,255,255,.86) !important}
  .mm-top{position:sticky;top:0;display:flex;justify-content:space-between;align-items:center;min-height:clamp(64px,5vw,84px);background:var(--blue);z-index:1}
  .mm-h{font-size:var(--t-sm);color:rgba(255,255,255,.7)}
  .mm-x{width:44px;height:44px;display:grid;place-items:center;border:0;background:#fff;color:var(--ink);cursor:pointer;margin-right:-4px}
  .mm-x span{position:relative;width:16px;height:16px}
  .mm-x i{position:absolute;left:0;right:0;top:7.25px;height:1.5px;background:currentColor;transform:rotate(45deg)}
  .mm-x i + i{transform:rotate(-45deg)}
  .mm-list{list-style:none;display:block;margin-top:clamp(8px,1vw,16px)}
  .mm-list a{display:grid;grid-template-columns:2.4em 1fr 20px;grid-template-rows:auto auto;column-gap:clamp(10px,1vw,18px);align-items:baseline;padding:clamp(12px,1.1vw,18px) 0;color:#fff;transition:padding .35s cubic-bezier(.16,1,.3,1)}
  .mm-list .n{grid-row:1 / span 2;font-size:var(--t-xs);color:rgba(255,255,255,.6);font-variant-numeric:tabular-nums}
  .mm-list .t{font-family:var(--serif);font-weight:500;font-size:clamp(26px,2.2vw,40px);line-height:1.05;letter-spacing:-.02em;color:#fff;transition:none}
  .mm-list .d{grid-column:2;margin-top:4px;font-size:var(--t-xs);line-height:1.4;color:rgba(255,255,255,.72)}
  .mm-list svg{grid-column:3;grid-row:1;width:18px;height:18px;align-self:center;opacity:0;transform:translateX(-8px);transition:opacity .2s,transform .35s cubic-bezier(.16,1,.3,1)}
  .mm-list a:hover{padding-left:8px}
  .mm-list a:hover svg,.mm-list a[aria-current] svg{opacity:1;transform:none}
  .mm-list a:hover .t,.mm-list a[aria-current] .t{transform:none;color:#fff}
  .mm-list a[aria-current] .d{color:#fff}
  .mm-foot{margin-top:auto;padding-top:clamp(28px,3vw,48px);display:flex;justify-content:space-between;align-items:flex-end;flex-wrap:wrap;gap:20px 40px}
  .mm-pages{list-style:none;display:flex;flex-wrap:wrap;flex-direction:row;gap:8px 22px}
  .mm-pages a,.mm-c a{font-size:var(--t-sm);color:#fff}
  .mm-pages a:hover,.mm-c a:hover{text-decoration:underline;text-underline-offset:4px}
  .mm-c{display:flex;flex-direction:column;align-items:flex-start;gap:4px;color:#fff}
  @media (max-width:760px){.mm{top:var(--g);width:auto;left:var(--g)}.mm-c{align-items:flex-start}}
  @media (max-width:640px){header .logo .lg-t{font-size:15px}header .logo-mk{width:20px;height:25px}}
  .mm-list a{display:flex !important;align-items:center;gap:clamp(12px,1.2vw,20px);padding:clamp(9px,.8vw,13px) 0}
  .mm-list .n{min-width:2.2em;align-self:flex-start;padding-top:.7em}
  .mm-list .tx{flex:1;display:flex;flex-direction:column;gap:3px}
  .mm-list .t{font-size:clamp(22px,1.7vw,32px);line-height:1.1}
  .mm-list .d{margin-top:0}
  .mm-list svg{flex:none}
  /* ikone usklađene s tipografijom: tanka jednaka linija, oštri spojevi */
  svg.ic{overflow:visible}
  svg.ic *{vector-effect:non-scaling-stroke;stroke-width:1.5px}
  /* fotografija na naslovnici s opisom */
  .hx-img{background:none}
  .hx-cap{margin-top:14px;font-size:var(--t-xs);color:var(--muted)}
  /* ==== v7: jedan ritam razmaka ====
     S = razmak između svih sekcija (svaka ima pola gore, pola dolje)
     B = unutarnji razmak sivih/plavih ploha, jednak sa svih strana
     oznaka -> naslov = --head; naslov -> sadržaj = --mid */
  :root{--S:clamp(120px,11vw,224px);--B:clamp(32px,6vw,128px)}
  main > section{padding:calc(var(--S) / 2) 0 !important;margin:0 !important}
  main > section.hero{padding-top:calc(76px + var(--S) / 3) !important}
  .hx-head{padding:0 0 var(--mid) !important}
  .about > .wrap,.lawyer > .wrap,section.cta > .wrap,.team > .wrap{padding:var(--B) !important}
  footer.ft2{margin-top:0 !important;padding-top:calc(var(--S) / 2) !important}
  .ft2-row{padding-bottom:var(--mid) !important}
  footer.ft2 .legal{padding:var(--act) 0 !important}
  body .kicker:not(.crumbs),body .cta h2,body .about h2.kicker,body .lawyer h2.kicker,body .team h4.kicker{display:block;margin:0 0 var(--head) !important}
  .svc-head{margin-bottom:var(--mid) !important}
  .s-news h2,.map h2,.map h3{margin-bottom:var(--mid) !important}
  .about .block{margin:0 !important}
  .about .block + *,.about .btn{margin-top:var(--act) !important}
  .lawyer h3,.team h2{margin:0 0 var(--act) !important}
  body .cta .txt .btn{margin-top:var(--act) !important}
  body .cta .cinfo{margin-top:var(--mid) !important}
  /* jedna veličina za naslove sekcija, druga za istaknuti tekst u plohama */
  body .services h3.title,body .s-news h2,.map h2{font-size:clamp(44px,6vw,124px) !important;line-height:1 !important}
  .about .block,body .cta .txt p,.lawyer h3,.team h2{font-size:clamp(32px,3.6vw,76px) !important;line-height:1.1 !important}
  .svc-stack{gap:var(--gap)}
  .svc-stack > .svc{padding:var(--B) !important;min-height:0}
  .svc-n{top:var(--B) !important;right:var(--B) !important}
  @media (max-width:640px){.about > .wrap,.lawyer > .wrap,section.cta > .wrap,.team > .wrap{padding:var(--B) var(--pad) !important}
    .svc-stack > .svc{padding:var(--act) !important}.svc-n{top:var(--act) !important;right:var(--act) !important}}
  body .kicker:not(.crumbs),body .cta h2{font-size:clamp(12px,.75vw,14px) !important;letter-spacing:.14em !important;font-family:var(--font) !important;font-weight:400 !important}
  /* ikona u kartici: visine naslova, poravnata s njim */
  .svc-stack .svc-ic .ic{width:clamp(44px,4.6vw,96px) !important;height:clamp(44px,4.6vw,96px) !important;margin-top:calc(-.12 * clamp(44px,4.6vw,96px))}
  .svc-stack .svc-ic .ic *{stroke-width:1.75px}
  /* ==== v8 ==== */
  :root{--hg:clamp(10px,1.2vw,20px);--hb:max(10px,calc(var(--pad) - 28px));--h1:clamp(44px,5.4vw,116px)}
  /* navigacijska traka odmaknuta od ruba; logo ostaje poravnat sa sadržajem */
  body header,body.scrolled header{top:var(--hg) !important;left:var(--hb) !important;right:var(--hb) !important;width:auto !important}
  body header .wrap.nav,body.scrolled header .wrap.nav{padding:0 calc(var(--pad) - var(--hb)) !important}
  body.nav-hide header{transform:translateY(calc(-100% - var(--hg) - 4px))}
  main > section:first-child{padding-top:calc(76px + var(--hg) + var(--S) / 3) !important}
  /* ikone: serifni kontrast debelih i tankih poteza */
  body svg.ic *{vector-effect:none !important;stroke-width:.7 !important}
  body svg.ic .s{stroke-width:1.9 !important}
  /* ikone na prijelaz: iscrtaju se ispočetka, potez po potez */
  @keyframes icDraw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
  .svc:hover .svc-ic .ic,.svc-card:hover .ic{transform:none !important}
  :is(.svc,.svc-card,.side-nav a,.dd-list a,.ft-svc a,.toc a):hover svg.ic *{stroke-dasharray:1 1;animation:icDraw .9s cubic-bezier(.65,0,.35,1) both}
  :is(.svc,.svc-card,.side-nav a,.dd-list a,.ft-svc a):hover svg.ic *:nth-child(2){animation-delay:.12s}
  :is(.svc,.svc-card,.side-nav a,.dd-list a,.ft-svc a):hover svg.ic *:nth-child(3){animation-delay:.24s}
  :is(.svc,.svc-card,.side-nav a,.dd-list a,.ft-svc a):hover svg.ic *:nth-child(n+4){animation-delay:.36s}
  @media (prefers-reduced-motion:reduce){:is(.svc,.svc-card,.side-nav a,.dd-list a,.ft-svc a):hover svg.ic *{animation:none}}
  /* naslovnica: tekst lijevo, fotografija suda desno */
  .hero > .wrap.hz{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:var(--mid);min-height:calc(100svh - 76px - var(--hg) - var(--S) / 3 - var(--mid))}
  .hz-txt{display:flex;flex-direction:column;justify-content:space-between;gap:var(--mid);padding-bottom:4px}
  body .hero h1{font-size:var(--h1) !important;line-height:1 !important;letter-spacing:-.03em !important;max-width:12ch}
  .hz-txt .intro{margin-top:var(--act);font-size:var(--t-md) !important;line-height:1.45;max-width:24em}
  .hz-txt .hero-act{margin-top:var(--act);display:flex;flex-wrap:wrap;gap:10px}
  .hz-facts{display:grid;grid-template-columns:1fr 1fr;gap:var(--gap)}
  .hz-facts dt{font-size:clamp(12px,.75vw,14px);letter-spacing:.14em;text-transform:uppercase;color:var(--blue);margin-bottom:8px}
  .hz-facts dd{font-size:var(--t-sm);line-height:1.45;color:var(--ink)}
  .hz-facts a{color:var(--ink)}.hz-facts a:hover{color:var(--blue)}
  .hz-img{margin:0;display:flex;flex-direction:column;min-height:0}
  .hz-img img{flex:1;min-height:clamp(360px,50vh,640px);width:100%;height:100%;object-fit:cover;display:block}
  .hz-img figcaption{margin-top:14px;font-size:var(--t-xs);color:var(--muted)}
  @media (max-width:1000px){.hero > .wrap.hz{grid-template-columns:1fr;min-height:0}.hz-img img{min-height:0;aspect-ratio:4/3}}
  @media (max-width:640px){.hz-facts{grid-template-columns:1fr}}
  /* situacije: naslovi u duljim redovima */
  body .news-item h3{max-width:32ch !important}
  /* ==== unutarnje stranice po uzoru na naslovnicu ==== */
  .s-hero{padding-bottom:0 !important}
  .s-hero > .wrap{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:var(--act) var(--mid);align-items:end}
  .s-hero .kicker{grid-column:1 / -1;margin:0 !important}
  .s-hero .kicker span + span::before{content:"·";margin:0 10px}
  body .s-hero h1{grid-column:1;font-size:var(--h1) !important;line-height:1 !important;letter-spacing:-.03em !important;margin:0 !important;max-width:14ch}
  body .s-hero .lead{grid-column:2;margin:0 !important;font-size:var(--t-md) !important;line-height:1.45;color:var(--text);max-width:26em;padding-bottom:.4em}
  .s-hero + section,.s-hero + .a-fig{margin-top:0 !important}
  .s-hero + section{padding-top:var(--block) !important}
  .a-hero .a-col{max-width:none !important;margin:0 !important;text-align:left !important}
  .a-hero .kicker{justify-content:flex-start !important}
  .a-fig{max-width:none !important;padding:0 var(--pad) !important;margin-top:var(--block) !important}
  .a-fig img{width:100%;height:clamp(320px,62vh,760px);object-fit:cover;display:block}
  .a-body{padding-top:var(--block) !important}
  .a-text{font-size:var(--t-base);line-height:1.65}
  .a-text h2{font-size:var(--t-lg) !important;margin:var(--mid) 0 var(--head) !important}
  .a-more h2{font-size:clamp(44px,6vw,124px) !important;line-height:1 !important;margin-bottom:var(--mid) !important}
  /* stranice usluga: bočna navigacija, sadržaj i odjeljci u istom ritmu */
  .s-body > .wrap.grid{column-gap:var(--block) !important}
  .side-nav a{font-size:var(--t-sm);padding:9px 0;gap:12px}
  .side-nav a .ic{width:22px !important;height:22px !important}
  .s-body .content > p{font-size:var(--t-base);line-height:1.65;max-width:40em}
  .s-body .c-img img{width:100%;aspect-ratio:16/9;object-fit:cover}
  .s-body .c-img{margin-bottom:var(--mid) !important}
  .toc{background:var(--grey) !important;border:0 !important;padding:var(--B) !important;margin:var(--mid) 0 !important}
  .toc-h{font-size:clamp(12px,.75vw,14px) !important;letter-spacing:.14em;text-transform:uppercase;color:var(--blue) !important;margin-bottom:var(--head) !important}
  .toc a{font-family:var(--serif);font-weight:500;font-size:var(--t-md) !important}
  .svc-sec{padding-top:var(--mid) !important;margin-top:var(--mid) !important;border-top:0 !important}
  .svc-sec h3{font-size:var(--t-lg) !important;line-height:1.1 !important;margin-bottom:var(--head) !important}
  .svc-sec p,.svc-sec li{font-size:var(--t-base);line-height:1.65}
  .svc-sec-n{color:var(--blue) !important;font-size:var(--t-sm) !important}
  /* kontakt */
  .k-page h1{font-size:var(--h1) !important;line-height:1 !important;letter-spacing:-.03em !important}
  .k-panel{padding:var(--B) !important;border:0 !important}
  body header,body.scrolled header,body.mm-open header{background:rgba(243,243,245,.82) !important}
  body .hz-txt .intro{margin-top:var(--act) !important}
  body .news-item h3{max-width:40ch !important}
  body .s-hero + .a-fig{margin-top:var(--block) !important}
  body .a-hero,body .a-hero *{text-align:left !important}
  body .a-hero .kicker{display:flex !important;justify-content:flex-start !important}
  body .a-hero .lead{margin:0 !important}
  body .k-panel h2{font-size:clamp(32px,3.6vw,76px) !important;line-height:1.05 !important;margin-bottom:var(--head) !important}
  body .k-page > .wrap.grid{row-gap:var(--block) !important}
  /* ==== v9 ==== */
  /* traka bez pozadine */
  body header,body.scrolled header,body.mm-open header{background:transparent !important}
  /* nazivi sekcija: obična slova, plavo */
  body .kicker:not(.crumbs),body .cta h2,body .toc-h,.hz-facts dt{text-transform:none !important;letter-spacing:0 !important;font-size:var(--t-sm) !important;color:var(--blue) !important}
  /* plave sekcije */
  .about > .wrap,.team > .wrap{background:var(--blue) !important;color:#fff}
  .about > .wrap *,.team > .wrap *{color:#fff !important}
  .about .kicker,.team .kicker{color:rgba(255,255,255,.75) !important}
  .about .btn,.team .btn{background:#fff !important;color:var(--blue) !important}
  .about .btn *,.team .btn *{color:var(--blue) !important}
  /* hero: naslov, uvod i gumbi, ispod fotografija s opisom */
  .hx-img img{height:clamp(440px,70vh,820px)}
  /* kontakt: jedan naslov, uvod desno, forma ispod */
  body .k-page > .wrap.grid{display:grid !important;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr) !important;align-items:end;column-gap:var(--mid) !important;row-gap:var(--block) !important}
  body .k-page h1{grid-column:1 !important;margin:0 !important}
  body .k-page .txt{grid-column:2 !important;margin:0 !important}
  body .k-page .txt p{font-size:var(--t-md);line-height:1.45;color:var(--text);padding-bottom:.4em}
  body .k-page .k-panel{grid-column:1 / -1 !important;padding:0 !important;background:none !important}
  /* mobitel */
  @media (max-width:1000px){.s-hero > .wrap,body .k-page > .wrap.grid{grid-template-columns:1fr !important}
    body .s-hero .lead,body .k-page .txt{grid-column:1 !important}body .k-page h1{grid-column:1 !important}}
  @media (max-width:1000px){body .s-body > .wrap.grid{grid-template-columns:minmax(0,1fr) !important;column-gap:0 !important;row-gap:var(--mid) !important}}
  body section.about .kicker,body section.team .kicker,body section.cta h2{color:rgba(255,255,255,.78) !important}
  /* ==== v10 ==== */
  /* ikone: jednostavna jednaka linija */
  body svg.ic *,body svg.ic .s{vector-effect:non-scaling-stroke !important;stroke-width:1.5px !important}
  body .svc-stack .svc-ic .ic *{stroke-width:1.5px !important}
  /* plavo zaglavlje unutarnjih stranica */
  body .s-hero > .wrap{background:var(--blue);color:#fff;width:auto !important;margin:0 var(--pad) !important;padding:var(--B) !important;max-width:none !important}
  body .s-hero > .wrap *{color:#fff !important}
  body .s-hero .lead{color:rgba(255,255,255,.85) !important}
  body .s-hero .kicker,body .s-hero .kicker *{color:rgba(255,255,255,.78) !important}
  @media (max-width:640px){body .s-hero > .wrap{margin:0 !important;padding:var(--block) var(--pad) !important}}
  /* stranice usluga: izbornik područja kao traka pri dnu ekrana */
  body .s-body > .wrap.grid{display:block !important}
  body .s-body .content{max-width:none !important;width:auto !important}
  body .s-body .aside{position:fixed !important;z-index:90;top:auto !important;left:var(--hb);right:var(--hb);bottom:var(--hg);width:auto !important;height:auto !important;margin:0 !important;
    display:flex !important;align-items:center;gap:12px;padding:8px 8px 8px calc(var(--pad) - var(--hb) - 12px) !important;background:rgba(255,255,255,.88);
    -webkit-backdrop-filter:blur(16px) saturate(1.5);backdrop-filter:blur(16px) saturate(1.5)}
  body .s-body .side-nav{flex:1;min-width:0;overflow-x:auto;scrollbar-width:none;margin:0 !important;padding:0 !important;border:0 !important}
  body .s-body .side-nav::-webkit-scrollbar{display:none}
  body .s-body .side-nav ul{display:flex !important;gap:2px;list-style:none;margin:0;padding:0;border:0 !important}
  body .s-body .side-nav li{border:0 !important;flex:none}
  body .s-body .side-nav a{display:flex !important;align-items:center;gap:8px;white-space:nowrap;padding:10px 12px !important;font-size:var(--t-sm);color:var(--ink) !important;border:0 !important;transition:background-color .2s,color .2s}
  body .s-body .side-nav a .ic{width:18px !important;height:18px !important}
  body .s-body .side-nav a:hover{background:var(--grey)}
  body .s-body .side-nav a[aria-current]{background:var(--grey);color:var(--blue) !important}
  body .s-body .side-nav a[aria-current] .ic{color:var(--blue) !important}
  body .s-body .aside .btn{flex:none;margin:0 !important;width:auto !important;height:44px;display:inline-flex;align-items:center;padding:0 20px !important}
  body:has(.s-body .aside) footer{padding-bottom:96px}
  @media (max-width:760px){body .s-body .aside .btn{display:none !important}body .s-body .aside{padding:6px !important}}
  /* naslovnica: situacije u sivom bloku */
  body section.s-news > .wrap{background:var(--grey);width:auto !important;margin:0 var(--pad) !important;padding:var(--B) !important}
  @media (max-width:640px){body section.s-news > .wrap{margin:0 !important;padding:var(--block) var(--pad) !important}}
  /* bez animacije ikona i bez zamućenja */
  body svg.ic,body svg.ic *{animation:none !important;stroke-dasharray:none !important;transition:none !important;transform:none !important}
  *,*::before,*::after{-webkit-backdrop-filter:none !important;backdrop-filter:none !important}
  body .s-body .aside{background:#fff !important}
  .mm-bg{background:rgba(11,11,12,.35)}
  /* ==== stranice usluga v2: uvod, pregled tema, tekst sa sadržajem, ostala područja ==== */
  .sp-hero > .wrap{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:var(--block);align-items:center}
  .sp-cat{display:inline-flex;align-items:center;gap:10px;font-size:var(--t-sm);color:var(--blue);margin:0 0 var(--head)}
  .sp-cat .ic{width:22px;height:22px;color:var(--ink)}
  body .sp-hero h1{font-size:clamp(40px,4.6vw,96px) !important;line-height:1.02 !important;letter-spacing:-.03em !important;max-width:12ch;margin:0}
  body .sp-hero .sp-lead{margin-top:var(--act);font-size:var(--t-md);line-height:1.45;max-width:28em;color:var(--text)}
  .sp-act{margin-top:var(--mid);display:flex;flex-wrap:wrap;gap:10px}
  .sp-img{margin:0}
  .sp-img img{width:100%;aspect-ratio:4/3;object-fit:cover;display:block}
  .sp-over > .wrap,.sp-more > .wrap{width:auto !important;margin:0 var(--pad) !important;padding:var(--B) !important;background:var(--grey)}
  .sp-more > .wrap{background:none;padding:0 !important}
  .sp-over h2,.sp-more h2{font-size:clamp(30px,3.2vw,64px) !important;line-height:1.05 !important;margin:0 0 var(--mid) !important}
  .sp-cards{list-style:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:var(--gap)}
  .sp-cards a{display:flex;flex-direction:column;height:100%;padding:var(--act);background:#fff;color:var(--ink);transition:background-color .2s,color .2s}
  .sp-cards .n{font-size:var(--t-sm);color:var(--blue)}
  .sp-cards h3{margin-top:var(--head);font-size:clamp(22px,1.6vw,32px) !important;line-height:1.15 !important}
  .sp-cards p{margin-top:10px;font-size:var(--t-sm);line-height:1.5;color:var(--text)}
  .sp-cards .go{margin-top:auto;padding-top:var(--act);display:inline-flex;align-items:center;gap:8px;font-size:var(--t-sm);color:var(--blue)}
  .sp-cards .go svg{width:14px;height:14px}
  .sp-cards a:hover{background:var(--blue)}
  .sp-cards a:hover *{color:#fff !important}
  .sp-grid{display:grid;grid-template-columns:minmax(200px,1fr) minmax(0,2.4fr);gap:var(--block);align-items:start}
  .sp-toc{position:sticky;top:calc(76px + var(--hg) + 32px)}
  .sp-toc > p{font-size:var(--t-sm);color:var(--blue);margin-bottom:var(--head)}
  .sp-toc ol{list-style:none}
  .sp-toc a{display:block;padding:9px 0;font-size:var(--t-sm);color:var(--muted);transition:color .2s}
  .sp-toc a:hover,.sp-toc a.on{color:var(--ink)}
  .sp-toc a.on{font-weight:500}
  body .sp-toc .btn{margin-top:var(--act);display:inline-flex;width:auto !important}
  .sp-text{max-width:46em}
  .sp-intro p{font-size:var(--t-md);line-height:1.5;color:var(--ink)}
  .sp-intro p + p{margin-top:1em}
  .sp-sec{padding-top:var(--block);scroll-margin-top:calc(76px + var(--hg) + 24px)}
  .sp-n{font-size:var(--t-sm);color:var(--blue)}
  body .sp-sec h2{margin:var(--head) 0 var(--act);font-size:clamp(28px,2.4vw,48px) !important;line-height:1.1 !important}
  .sp-sec p,.sp-sec li{font-size:var(--t-base);line-height:1.7;color:var(--text)}
  .sp-sec p + p,.sp-sec ul + p,.sp-sec p + ul{margin-top:1em}
  .sp-sec strong{color:var(--ink);font-weight:500}
  .sp-sec ul{list-style:none}
  .sp-sec li{position:relative;padding-left:28px}
  .sp-sec li + li{margin-top:.6em}
  .sp-sec li::before{content:"";position:absolute;left:0;top:.85em;width:14px;height:1px;background:var(--blue)}
  .sp-sec a,.sp-intro a{color:var(--blue);text-decoration:underline;text-underline-offset:3px}
  .sp-areas{list-style:none;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:var(--gap)}
  .sp-areas a{display:flex;align-items:center;gap:14px;padding:var(--act);background:var(--grey);font-size:var(--t-base);color:var(--ink);transition:background-color .2s,color .2s}
  .sp-areas .ic{width:26px;height:26px;flex:none}
  .sp-areas a:hover{background:var(--blue);color:#fff}
  .sp-areas a:hover .ic,.sp-areas a:hover .ic .acc{color:#fff;stroke:#fff}
  @media (max-width:1000px){.sp-hero > .wrap,.sp-grid{grid-template-columns:minmax(0,1fr);gap:var(--mid)}.sp-toc{display:none}}
  @media (max-width:640px){.sp-over > .wrap{margin:0 !important;padding:var(--block) var(--pad) !important}}
  /* bez numeracije; veći razmak između oznake i naslova */
  .mm-list a{padding-left:0 !important}
  .sp-cards h3{margin-top:0 !important}
  body .sp-sec h2{margin-top:0 !important}
  body .kicker:not(.crumbs),body .cta h2,body .about h2.kicker,body .lawyer h2.kicker,body .team h4.kicker{margin-bottom:var(--act) !important}
  /* bočni izbornik: uz rub, 40 % širine, na mobitelu cijela širina */
  body .mm{top:0 !important;right:calc(0px - var(--sg,0px)) !important;bottom:0 !important;left:auto !important;width:40vw !important;min-width:420px}
  @media (max-width:760px){body .mm{left:0 !important;width:100% !important;min-width:0}}
  /* naslovnica: tekst i slika niže */
  body main > section.hero:first-child{padding-top:calc(76px + var(--hg) + var(--S) * .75) !important}
  /* stranice usluga: manji razmak među odlomcima */
  .sp-intro p + p{margin-top:.6em !important}
  .sp-sec p + p,.sp-sec ul + p,.sp-sec p + ul{margin-top:.6em !important}
  .sp-sec li + li{margin-top:.35em !important}
  /* kartice usluga: veći razmak među stavkama */
  body .svc-stack .tags a{padding:clamp(14px,1.1vw,22px) 0 !important}
  /* bočni izbornik: više zraka */
  body .mm{padding:0 clamp(32px,4vw,80px) clamp(32px,4vw,80px) !important}
  body .mm-top{min-height:clamp(88px,7vw,128px)}
  body .mm-list{margin-top:clamp(16px,2vw,40px)}
  body .mm-list a{padding:clamp(12px,1vw,18px) 0 !important}
  body .mm-list .tx{gap:6px}
  /* okrugli gumbi */
  body .btn,body a.btn,body button.btn,body .nav-cta,body .nav-menu,body .mm-x,body .filters button{border-radius:999px !important}
  body .nav-cta,body .nav-menu{padding-left:22px !important;padding-right:22px !important}
  body .mm-x{width:48px;height:48px}
  /* razdjelnici u izborniku */
  body .mm-list li + li{border-top:1px solid rgba(255,255,255,.22)}
  /* zaglavlje stranice usluge: naslov lijevo, uvod i gumbi desno, široka fotografija ispod */
  body .sp-hero > .wrap{display:block !important}
  .sp-head{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:var(--mid);align-items:end;padding-bottom:var(--mid)}
  body .sp-hero h1{font-size:var(--h1) !important;line-height:1 !important;max-width:14ch}
  body .sp-hero .sp-lead{margin-top:0}
  body .sp-hero .sp-act{margin-top:var(--act)}
  body .sp-img img{aspect-ratio:auto;height:clamp(320px,56vh,720px)}
  @media (max-width:1000px){.sp-head{grid-template-columns:minmax(0,1fr);align-items:start}body .sp-img img{height:auto;aspect-ratio:4/3}}
  /* kontakt: naslov lijevo, uvod i uspravna forma desno do pola širine */
  body .k-page > .wrap.grid{grid-template-columns:minmax(0,1fr) minmax(0,1fr) !important;align-items:start !important;row-gap:var(--act) !important}
  body .k-page h1{grid-column:1 !important;grid-row:1 / span 2 !important}
  body .k-page .txt{grid-column:2 !important;grid-row:1 !important}
  body .k-page .k-panel{grid-column:2 !important;grid-row:2 !important}
  body .k-page .k-form form{grid-template-columns:minmax(0,1fr) !important;row-gap:12px !important}
  body .k-page .k-form textarea{min-height:200px}
  @media (max-width:1000px){body .k-page > .wrap.grid{grid-template-columns:minmax(0,1fr) !important}
    body .k-page h1,body .k-page .txt,body .k-page .k-panel{grid-column:1 !important;grid-row:auto !important}}
  /* ikone u izborniku */
  body .mm-list a{align-items:flex-start !important}
  body .mm-list a > .ic{flex:none;width:clamp(24px,1.8vw,32px) !important;height:clamp(24px,1.8vw,32px) !important;margin-top:2px;color:#fff !important}
  body .mm-list a > .ic .acc{stroke:rgba(255,255,255,.6)}
  /* WhatsApp: okrugli gumb dolje desno */
  .wa{position:fixed;z-index:150;right:clamp(16px,2vw,32px);bottom:clamp(16px,2vw,32px);width:60px;height:60px;border-radius:50% !important;display:grid;place-items:center;
    background:#25D366;color:#fff;transition:transform .25s cubic-bezier(.16,1,.3,1),background-color .2s}
  .wa svg{width:30px;height:30px}
  .wa:hover{transform:scale(1.06);background:#1EBE5A}
  body.mm-open .wa{display:none}
  @media (max-width:640px){.wa{width:54px;height:54px}.wa svg{width:27px;height:27px}}
  body .mm-list a > svg.ic{opacity:1 !important;transform:none !important;align-self:flex-start !important}
  /* gumbi: veći gornji i donji razmak */
  body .btn,body a.btn,body button.btn{height:auto !important;min-height:0 !important;padding:clamp(16px,1.2vw,22px) clamp(26px,1.8vw,34px) !important;line-height:1.2 !important}
  body .nav-cta,body .nav-menu,body.scrolled .nav-cta{height:auto !important;padding-top:14px !important;padding-bottom:14px !important;line-height:1.2}
  /* navigacijska traka izlazi iz containera: bliže rubovima ekrana */
  body header,body.scrolled header{left:0 !important;right:0 !important}
  body header .wrap.nav,body.scrolled header .wrap.nav{padding:0 clamp(16px,2vw,40px) !important}
  /* stranice usluga: manji razmaci u tekstu */
  body .sp-text .sp-sec{padding:var(--mid) 0 0 !important;margin:0 !important}
  body .sp-text .sp-sec h2{margin:0 0 var(--head) !important}
  /* gumb s telefonom lijevo od Kontakta */
  .nav-phone{display:inline-flex;align-items:center;gap:10px;padding:14px 22px;border-radius:999px !important;background:var(--grey);color:var(--ink);font-size:var(--t-sm);line-height:1.2;white-space:nowrap;transition:background-color .2s,color .2s}
  .nav-phone svg{width:16px;height:16px;flex:none}
  .nav-phone:hover{background:var(--blue);color:#fff}
  @media (max-width:760px){.nav-phone{padding:13px}.nav-phone span{display:none}}
  @media (max-width:480px){.nav-end{gap:6px !important}body .nav-cta,body.scrolled .nav-cta{padding-left:16px !important;padding-right:16px !important}
    body .nav-menu{padding-left:15px !important;padding-right:15px !important}.nav-phone{padding:12px}}
  /* zaglavlja svih stranica dalje od navigacijske trake */
  body main > section:first-child{padding-top:calc(76px + var(--hg) + var(--S) * .9) !important}
  body main > section.hero:first-child{padding-top:calc(76px + var(--hg) + var(--S) * .9) !important}
  /* sadržaj stranice usluge: stavke s razdjelnicima kao popisi na naslovnici */
  body .sp-toc ol{border-top:1px solid var(--line)}
  body .sp-toc ol a{padding:clamp(12px,.9vw,16px) 0 !important;border-bottom:1px solid var(--line)}
  body .sp-toc ol a:hover,body .sp-toc ol a.on{color:var(--blue) !important}
  /* numeracija popisa usluga u karticama (naslovnica) i na stranicama usluga */
  body .svc-stack .tags{counter-reset:tg}
  body .svc-stack .tags li{counter-increment:tg}
  body .svc-stack .tags a{justify-content:flex-start !important}
  body .svc-stack .tags a::before{content:counter(tg,decimal-leading-zero);flex:none;min-width:2.2em;font-size:var(--t-xs);color:var(--blue);font-variant-numeric:tabular-nums}
  body .svc-stack .tags a > span{flex:1}
  body .sp-cards{counter-reset:sc}
  body .sp-cards > li{counter-increment:sc}
  body .sp-cards a::before{content:counter(sc,decimal-leading-zero);display:block;margin-bottom:var(--head);font-size:var(--t-sm);color:var(--blue);font-variant-numeric:tabular-nums}
  body .sp-cards a:hover::before{color:#fff}
  body .sp-toc ol{counter-reset:tc}
  body .sp-toc ol li{counter-increment:tc}
  body .sp-toc ol a{display:flex !important;gap:0}
  body .sp-toc ol a::before{content:counter(tc,decimal-leading-zero);flex:none;min-width:2.4em;color:var(--blue);font-variant-numeric:tabular-nums}
  /* veći bočni razmak od ruba ekrana */
  :root{--pad:clamp(24px,9vw,240px)}
  body header .wrap.nav,body.scrolled header .wrap.nav{padding:0 clamp(20px,3.2vw,72px) !important}
  body .wa{right:clamp(20px,3.2vw,72px);bottom:clamp(20px,3.2vw,48px)}
  /* izbornik usluga: panel klizi s desna, stavke ulaze jedna za drugom, zatvaranje u obrnutom smjeru */
  @keyframes mmSlide{from{transform:translateX(100%)}to{transform:none}}
  @keyframes mmSlideOut{from{transform:none}to{transform:translateX(100%)}}
  @keyframes mmRise{from{opacity:0;transform:translateX(40px)}to{opacity:1;transform:none}}
  @keyframes mmFade{from{opacity:0}to{opacity:1}}
  body .mm:not([hidden]){animation:mmSlide .7s cubic-bezier(.16,1,.3,1) both !important}
  body .mm.out{animation:mmSlideOut .46s cubic-bezier(.7,0,.84,0) both !important}
  body .mm:not([hidden]) .mm-top{animation:mmFade .6s .1s ease both}
  body .mm:not([hidden]) .mm-list li{animation:mmRise .8s cubic-bezier(.16,1,.3,1) both}
  body .mm:not([hidden]) .mm-list li:nth-child(1){animation-delay:0.140s}body .mm:not([hidden]) .mm-list li:nth-child(2){animation-delay:0.185s}body .mm:not([hidden]) .mm-list li:nth-child(3){animation-delay:0.230s}body .mm:not([hidden]) .mm-list li:nth-child(4){animation-delay:0.275s}body .mm:not([hidden]) .mm-list li:nth-child(5){animation-delay:0.320s}body .mm:not([hidden]) .mm-list li:nth-child(6){animation-delay:0.365s}body .mm:not([hidden]) .mm-list li:nth-child(7){animation-delay:0.410s}body .mm:not([hidden]) .mm-list li:nth-child(8){animation-delay:0.455s}body .mm:not([hidden]) .mm-list li:nth-child(9){animation-delay:0.500s}body .mm:not([hidden]) .mm-list li:nth-child(10){animation-delay:0.545s}body .mm:not([hidden]) .mm-list li:nth-child(11){animation-delay:0.590s}body .mm:not([hidden]) .mm-list li:nth-child(12){animation-delay:0.635s}
  body .mm.out .mm-list li,body .mm.out .mm-top{animation:none}
  body .mm-bg{transition:opacity .5s ease !important}
  @media (prefers-reduced-motion:reduce){body .mm:not([hidden]),body .mm.out,body .mm:not([hidden]) .mm-list li,body .mm:not([hidden]) .mm-top{animation:none !important}}
  /* veći razmak među stavkama izbornika */
  body .mm-list{flex:1 0 auto;display:flex;flex-direction:column}
  body .mm-list li{flex:1 0 auto;display:flex}
  body .mm-list a{width:100%;align-items:center !important;padding:clamp(12px,.9vw,18px) 0 !important}
  body .mm-list a > svg.ic{align-self:center !important;margin-top:0}
  /* razmak između kartica koje se slažu jedna preko druge */
  body .svc-stack > .svc{top:calc(96px + var(--i,0) * clamp(22px,2vw,40px)) !important}
  body .svc-stack{gap:clamp(48px,4vw,80px) !important}
  /* malo veći tekući tekst */
  :root{--t-base:clamp(18px,1.3vw,24px)}
  /* ulazak sadržaja pri pomicanju stranice */
  .rv{opacity:0;transform:translateY(28px);transition:opacity .9s cubic-bezier(.16,1,.3,1) var(--rd,0ms),transform 1s cubic-bezier(.16,1,.3,1) var(--rd,0ms)}
  .rv.in2{opacity:1;transform:none}
  figure.rv{transform:none;clip-path:inset(12% 0 0 0);transition:opacity .9s ease,clip-path 1.2s cubic-bezier(.16,1,.3,1)}
  figure.rv img{transform:scale(1.08);transition:transform 1.6s cubic-bezier(.16,1,.3,1)}
  figure.rv.in2{clip-path:inset(0 0 0 0)}
  figure.rv.in2 img{transform:none}
  .reveal{transition-duration:.9s !important}
  /* padajući izbornik usluga uz naslov */
  .sp-over-h{display:flex;justify-content:space-between;align-items:flex-end;gap:var(--head) var(--mid);flex-wrap:wrap;margin-bottom:var(--mid)}
  body .sp-over-h h2{margin:0 !important}
  .sp-pick{position:relative;display:inline-flex;align-items:center}
  .sp-pick select{appearance:none;-webkit-appearance:none;border:0;border-radius:999px !important;background:var(--blue);color:#fff;font:inherit;font-size:var(--t-base);line-height:1.2;padding:clamp(16px,1.2vw,22px) 60px clamp(16px,1.2vw,22px) clamp(24px,1.8vw,32px);cursor:pointer;transition:background-color .2s}
  .sp-pick select:hover{background:#261A14}
  .sp-pick select:focus-visible{outline:2px solid var(--ink);outline-offset:3px}
  .sp-pick select option{background:#fff;color:var(--ink)}
  .sp-pick svg{position:absolute;right:24px;width:18px;height:18px;color:#fff;pointer-events:none}
  .vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
  /* odabir usluge kao dio naslova, ne kao gumb */
  body .sp-over-h{display:block}
  body .sp-over-h h2{max-width:none !important}
  .sp-u{color:var(--ink)}
  body .sp-pick{display:inline-flex;align-items:baseline;gap:.15em;color:var(--blue);white-space:nowrap}
  body .sp-pick select{field-sizing:content;font:inherit;font-size:inherit;line-height:inherit;letter-spacing:inherit;color:var(--blue);background:none !important;padding:0 0 .04em !important;border:0;border-bottom:2px solid currentColor;border-radius:0 !important;cursor:pointer}
  body .sp-pick select:hover{background:none !important;color:var(--ink);border-bottom-color:var(--ink)}
  body .sp-pick:hover svg{color:var(--ink)}
  body .sp-pick select option{font-family:var(--sans,inherit);font-size:16px}
  body .sp-pick svg{position:static;width:.6em;height:.6em;color:var(--blue);align-self:center;transform:translateY(.08em)}
  body .sp-pick{max-width:100%}
  body .sp-pick select{min-width:0;max-width:calc(100% - .75em);text-overflow:ellipsis;overflow:hidden}
  @media (max-width:640px){body .sp-pick select{font-size:.82em}}
  /* broj telefona u sekciji Tko smo */
  body .about-tel{display:inline-flex !important;align-items:center;gap:12px}
  body .about-tel svg{width:18px;height:18px;flex:none}
  /* izbornik: prekidač Pravne usluge / Situacije */
  .mm-sw{display:inline-flex;padding:4px;border-radius:999px !important;background:rgba(255,255,255,.14)}
  .mm-sw button{border:0;background:none;color:#fff;font:inherit;font-size:var(--t-sm);padding:12px 20px;border-radius:999px !important;cursor:pointer;transition:background-color .25s,color .25s}
  .mm-sw button[aria-selected="true"]{background:#fff;color:var(--blue)}
  .mm-sw button:not([aria-selected="true"]):hover{background:rgba(255,255,255,.12)}
  .mm-sw button:focus-visible{outline:2px solid #fff;outline-offset:2px}
  body .mm-list[hidden],.mm-sit[hidden]{display:none !important}
  .mm-sit{flex:1 0 auto;display:flex;flex-direction:column;margin-top:clamp(16px,2vw,40px)}
  .mm-news{list-style:none;margin:0;padding:0}
  .mm-news li + li{border-top:1px solid rgba(255,255,255,.22)}
  .mm-news a{display:flex;flex-direction:column;gap:8px;padding:clamp(16px,1.3vw,24px) 0;color:#fff;transition:padding .35s cubic-bezier(.16,1,.3,1)}
  .mm-news a:hover{padding-left:8px}
  .mm-news .dt{font-size:var(--t-xs);color:rgba(255,255,255,.7)}
  .mm-news .t{font-family:var(--serif,'Newsreader',serif);font-weight:500;font-size:clamp(20px,1.45vw,28px);line-height:1.2}
  .mm-all{display:inline-flex;align-items:center;gap:10px;margin-top:auto;padding-top:var(--act);color:#fff;font-size:var(--t-sm)}
  .mm-all svg{width:16px;height:16px}
  .mm-all:hover{text-decoration:underline;text-underline-offset:4px}
  body .mm:not([hidden]) .mm-news li,body .mm-sit:not([hidden]) .mm-news li,body .mm-list:not([hidden]) li{animation:mmRise .8s cubic-bezier(.16,1,.3,1) both}
  body .mm-news li:nth-child(1){animation-delay:0.06s}body .mm-news li:nth-child(2){animation-delay:0.11s}body .mm-news li:nth-child(3){animation-delay:0.16s}body .mm-news li:nth-child(4){animation-delay:0.21s}body .mm-news li:nth-child(5){animation-delay:0.26s}body .mm-news li:nth-child(6){animation-delay:0.31s}
  /* navigacija poravnata s containerom, na scroll se širi prema rubovima */
  body header .wrap.nav{padding:0 var(--pad) !important;transition:padding .7s cubic-bezier(.16,1,.3,1)}
  body.scrolled header .wrap.nav{padding:0 clamp(20px,3.2vw,72px) !important}
  /* paleta smeđih nijansi: od tamne kave do toplog pijeska */
  :root{--b9:#1F1611;--b8:#3A2A21;--b7:#54402F;--b6:#7A5A44;--b4:#B39A84;--b3:#DCCFBF;--b2:#EDE4D8;--b1:#F6F1EA;
    --blue:#7A5A44;--blue-d:#3A2A21;--gold:#7A5A44;--gold-d:#7A5A44;--grey:#F6F1EA;--tint:#F6F1EA;--line:#E6DCCF;--muted:#7D6E62}
  body .btn,body .cta .btn,body .aside .btn,body .nav-cta{background:var(--b8) !important}
  body .btn:hover,body .btn:not(.line):hover,body .cta .btn:hover,body .nav-cta:hover{background:var(--b6) !important;color:#fff !important}
  body .btn.line{background:var(--b2) !important;color:var(--b8) !important}
  body .btn.line:hover{background:var(--b3) !important;color:var(--b9) !important}
  body .nav-phone{background:var(--b2);color:var(--b8)}
  body .nav-phone:hover{background:var(--b3);color:var(--b9)}
  body .nav-menu{background:var(--b9) !important}
  body .nav-menu:hover{background:var(--b7) !important}
  body .about > .wrap{background:var(--b8) !important}
  body .team > .wrap{background:var(--b7) !important}
  body section.cta > .wrap{background:var(--b9) !important}
  body .about .about-tel{background:var(--b1) !important;color:var(--b8) !important}
  body .mm,body .mm-top{background:var(--b8) !important}
  body .mm-sw button[aria-selected="true"]{color:var(--b8)}
  body .svc-stack > .svc{background:var(--b1) !important}
  body .svc-stack > .svc:nth-child(even){background:var(--b2) !important}
  body .svc-stack .tags li,body .svc-stack .tags a{border-color:var(--b3) !important}
  body .sp-over > .wrap{background:var(--b1) !important}
  body .sp-cards a:hover{background:var(--b8) !important}
  body .field input,body .field textarea,body .field select{background:var(--b1) !important}
  body .ic .acc{stroke:var(--b4)}
  body .mm-list a > .ic .acc{stroke:var(--b4)}
  ::selection{background:var(--b3);color:var(--b9)}
  body .wa{background:#25D366}
  /* navigacija ostaje vidljiva pri pomicanju; dobiva toplu bijelu podlogu kad je ispod nje sadržaj */
  body.nav-hide header{transform:none !important}
  body header{transition:background-color .4s ease !important}
  body.scrolled header{background:transparent !important}
  body.mm-open header{background:transparent !important}
  body section.cta .btn,body .about .btn,body .team .btn{background:var(--b2) !important;color:var(--b9) !important}
  body section.cta .btn:hover,body .about .btn:hover,body .team .btn:hover{background:#fff !important;color:var(--b9) !important}
  /* situacije kao članak: uski stupac teksta na sredini, manja slika */
  body .a-hero > .wrap.a-col,body .a-body > .wrap.a-col{width:auto !important;max-width:min(760px,calc(100% - 2 * var(--pad))) !important;margin-left:auto !important;margin-right:auto !important;padding-left:0 !important;padding-right:0 !important;display:block !important}
  body .a-hero > .wrap.a-col{text-align:center}
  body .a-hero .kicker{display:flex !important;justify-content:center;gap:8px 20px;flex-wrap:wrap;margin-bottom:var(--head) !important}
  body .a-hero h1{font-size:clamp(36px,3.4vw,64px) !important;line-height:1.08 !important;max-width:none !important;margin:0 auto !important}
  body .a-hero .lead{max-width:none !important;margin:var(--head) auto 0 !important;font-size:var(--t-md) !important;color:var(--muted) !important}
  body .a-fig{max-width:min(960px,calc(100% - 2 * var(--pad))) !important;margin:var(--mid) auto 0 !important;padding:0 !important}
  body .a-fig img{height:auto !important;aspect-ratio:16/9;object-fit:cover}
  body section.a-body{padding-top:var(--mid) !important}
  body .a-text p{max-width:none !important}
  body .a-text p:first-child{font-size:var(--t-md)}
  /* članak: zaglavlje bez obojenog bloka, centrirano */
  body .a-hero > .wrap.a-col{background:none !important;color:var(--ink) !important;padding-top:0 !important;padding-bottom:0 !important}
  body .a-hero h1,body .a-hero h1 *{color:var(--ink) !important}
  body .a-hero .kicker,body .a-hero .kicker span{color:var(--muted) !important}
  body .a-hero h1,body .a-hero .lead{text-align:center !important}
  /* veće ikone u izborniku */
  body .mm-list a > .ic{width:clamp(30px,2.4vw,42px) !important;height:clamp(30px,2.4vw,42px) !important}
  body .mm-list a{gap:clamp(16px,1.4vw,24px) !important}
  body section.a-hero > .wrap.a-col h1,body section.a-hero > .wrap.a-col h1 *{color:var(--ink) !important}
  body section.a-hero > .wrap.a-col .lead{color:var(--muted) !important}
  body section.a-hero > .wrap.a-col .kicker,body section.a-hero > .wrap.a-col .kicker *{color:var(--blue) !important}
  /* kontakt: sekcija O nama */
  body .k-about > .wrap.grid{display:grid !important;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr) !important;gap:var(--mid) !important;align-items:center !important}
  body .k-about .txt,body .k-about .img{grid-column:auto !important;grid-row:auto !important;max-width:none !important;width:auto !important}
  body .k-about h3{font-size:clamp(36px,3.6vw,72px) !important;line-height:1.05 !important;margin:0 0 var(--head) !important}
  body .k-about .role{color:var(--muted);margin:0 0 var(--act) !important}
  body .k-about .txt p:not(.role){max-width:36em;margin:0 0 1em !important}
  body .k-about .img img{width:100% !important;height:auto !important;aspect-ratio:4/5;object-fit:cover;display:block}
  @media (max-width:1000px){body .k-about > .wrap.grid{grid-template-columns:minmax(0,1fr) !important}body .k-about .img{max-width:420px !important}}
  /* izbornik: još veće ikone i razmaci; panel se pomiče ako ne stane */
  body .mm-list a > .ic{width:clamp(34px,2.8vw,48px) !important;height:clamp(34px,2.8vw,48px) !important}
  body .mm-list a{gap:clamp(18px,1.6vw,28px) !important;padding:clamp(20px,1.7vw,32px) 0 !important}
  body .mm-news a{padding:clamp(20px,1.7vw,32px) 0 !important}
  /* zatvaranje izbornika: tekst "Zatvori" s tankim križićem, bez kruga */
  body .mm-x{width:auto !important;height:auto !important;display:inline-flex !important;align-items:center;gap:14px;padding:10px 0 !important;margin:0 !important;background:none !important;color:#fff !important;border-radius:0 !important;font:inherit;font-size:var(--t-sm)}
  body .mm-x .mx-i{position:relative;width:22px;height:22px;transition:transform .5s cubic-bezier(.16,1,.3,1)}
  body .mm-x .mx-i i{position:absolute;left:0;right:0;top:10.5px;height:1px;background:currentColor;transform:rotate(45deg)}
  body .mm-x .mx-i i + i{transform:rotate(-45deg)}
  body .mm-x:hover .mx-i{transform:rotate(90deg)}
  body .mm-x:hover .mx-t{text-decoration:underline;text-underline-offset:4px}
  body .mm-x:focus-visible{outline:2px solid #fff;outline-offset:4px}
  /* članak: nadnaslov centriran; O nama: ujednačen tekst */
  body section.a-hero .kicker{width:100%;justify-content:center !important}
  body .k-about .txt p:not(.role){font-size:var(--t-base) !important;line-height:1.6}
  body .mm-x .mx-t{position:static !important;width:auto !important;height:auto !important;white-space:nowrap}
  body .mm-x .mx-i{flex:none}
  body .mm-x:focus:not(:focus-visible){outline:0}
  body .mm-x:focus{outline:none !important;box-shadow:none !important}
  body .mm-x:focus-visible{outline:1px solid rgba(255,255,255,.5) !important;outline-offset:6px}
  /* mobitel */
  @media (max-width:760px){
    /* traka čitljiva iznad sadržaja */
    body.scrolled header{background:rgba(246,241,234,.97) !important}
    body header .wrap.nav,body.scrolled header .wrap.nav{height:64px !important;padding:0 16px !important;column-gap:10px !important}
    /* kartice usluga kraće: prve 4 stavke, ostalo na stranici usluge */
    body .svc-stack .tags li:nth-child(n+5){display:none}
    body .svc-stack .tags{grid-template-columns:minmax(0,1fr) !important}
    body .svc-stack .tags li:nth-child(-n+2){border-top-color:transparent}
    body .svc-stack .tags li:first-child{border-top-color:var(--b3) !important}
    body .svc-stack{gap:16px !important}
    body .svc-stack > .svc{padding:28px 24px !important}
    body .svc-stack .svc h4{font-size:32px !important}
    /* manji razmaci između sekcija */
    :root{--S:clamp(72px,18vw,96px);--B:28px;--mid:40px;--act:28px;--head:20px}
    /* izbornik */
    body .mm{padding:0 24px 32px !important}
    body .mm-list a{padding:18px 0 !important}
    body .mm-list a > .ic{width:30px !important;height:30px !important}
    body .mm-sw button{padding:10px 14px}
    body .mm-x .mx-t{display:none}
    /* tekst */
    body .a-hero h1{font-size:34px !important}
    body .k-about .img{max-width:none !important}
    body .wa{width:52px;height:52px;right:16px;bottom:16px}
  }
  /* splash screen u smeđoj paleti */
  body .splash{z-index:1000 !important;background:var(--b8) !important;color:#fff !important}
  .sp-mk{display:block;width:clamp(48px,5vw,80px);aspect-ratio:90/114;margin-bottom:var(--act);background:var(--b3);-webkit-mask:var(--mk) center/contain no-repeat;mask:var(--mk) center/contain no-repeat;
    opacity:0;transform:translateY(16px);animation:spMark .8s cubic-bezier(.16,1,.3,1) .1s forwards}
  body .sp-line span{font-family:'Newsreader',Georgia,serif !important;font-weight:500 !important;letter-spacing:-.02em !important;color:#fff}
  body .splash img.sp-mark{display:none !important}
  body .sp-line span{color:#fff !important}
  body .sp-line + .sp-line span{color:var(--b3) !important}
  body .sp-city{color:rgba(255,255,255,.6) !important}
  body .splash > .wrap{padding:0 var(--pad) !important}
  @media (prefers-reduced-motion:reduce){.sp-mk{animation:none;opacity:1;transform:none}}
  /* Zatvori: bez pomicanja */
  body .mm-x .mx-i,body .mm-x:hover .mx-i{transform:none !important;transition:none !important}
  body .mm:not([hidden]) .mm-top{animation:none !important}
  /* prekidač u izborniku: dva naslova, aktivni bijeli i podvučen */
  body .mm-sw{display:flex;gap:clamp(20px,2vw,36px);padding:0;background:none;border-radius:0 !important}
  body .mm-sw button{padding:6px 0 !important;background:none !important;border-radius:0 !important;color:rgba(255,255,255,.5) !important;
    font-family:'Newsreader',Georgia,serif;font-weight:500;font-size:clamp(22px,1.7vw,30px);line-height:1.1;
    background-image:linear-gradient(currentColor,currentColor) !important;background-repeat:no-repeat !important;background-position:0 100% !important;background-size:0 1px !important;
    transition:color .25s,background-size .45s cubic-bezier(.16,1,.3,1) !important}
  body .mm-sw button[aria-selected="true"]{color:#fff !important;background-size:100% 1px !important}
  body .mm-sw button:not([aria-selected="true"]):hover{color:rgba(255,255,255,.85) !important}
  @media (max-width:760px){body .mm-sw button{font-size:22px}}
  /* ikone: malo deblja linija */
  body svg.ic *,body svg.ic .s,body .svc-stack .svc-ic .ic *{stroke-width:1.9px !important}
  /* članak: Slične situacije u svijetlom bloku */
  body .a-more > .wrap{width:auto !important;max-width:none !important;margin:0 var(--pad) !important;padding:var(--B) !important;background:var(--b1)}
  body .a-more h2{margin:0 0 var(--mid) !important}
  @media (max-width:640px){body .a-more > .wrap{margin:0 !important;padding:var(--S) var(--pad) !important}}
  /* izbornik: kartica English kao poveznica na zasebni članak */
  body .mm-en{padding:6px 0;color:rgba(255,255,255,.5);font-family:'Newsreader',Georgia,serif;font-weight:500;font-size:clamp(22px,1.7vw,30px);line-height:1.1;
    background:linear-gradient(currentColor,currentColor) 0 100% / 0 1px no-repeat;transition:color .25s,background-size .45s cubic-bezier(.16,1,.3,1)}
  body .mm-en:hover,body .mm-en[aria-current]{color:#fff;background-size:100% 1px}
  @media (max-width:760px){body .mm-en{font-size:22px}body .mm-sw{gap:18px !important}}
  /* stranica na engleskom */
  .en-areas,.en-contact{list-style:none;margin:0 0 var(--act);padding:0;border-top:1px solid var(--line)}
  .en-areas li,.en-contact li{border-bottom:1px solid var(--line)}
  .en-areas a{display:flex;flex-direction:column;gap:4px;padding:18px 0;color:var(--ink)}
  .en-areas a:hover strong{color:var(--blue)}
  .en-areas strong{font-family:'Newsreader',Georgia,serif;font-weight:500;font-size:var(--t-md)}
  .en-areas span{color:var(--muted)}
  .en-contact li{display:grid;grid-template-columns:8em 1fr;gap:16px;padding:16px 0}
  .en-contact span{color:var(--muted)}
  .en-note{font-size:var(--t-sm);color:var(--muted)}
  /* splash: prvo "Odvjetnički ured", zatim "Ninčević.", pa grad */
  body .sp-line:first-of-type span{animation-delay:.3s !important}
  body .sp-line + .sp-line span{animation-delay:.95s !important}
  body .sp-city{animation-delay:1.5s !important}
  /* prekidač na mobitelu: u jednom retku, bez okvira fokusa */
  body .mm-sw button,body .mm-en{white-space:nowrap}
  body .mm-sw button:focus:not(:focus-visible){outline:none !important}
  body .mm-sw button:focus-visible,body .mm-en:focus-visible{outline:1px solid rgba(255,255,255,.5) !important;outline-offset:4px}
  @media (max-width:760px){body .mm-sw{gap:14px !important}body .mm-sw button,body .mm-en{font-size:18px !important}}
  body .mm:focus{outline:none !important}
  /* ikone na karticama naslovnice: deblja linija jer su veće */
  body .svc-stack .svc-ic .ic *{stroke-width:2.4px !important}
  @media (max-width:760px){body .svc-stack .svc-ic .ic *{stroke-width:2px !important}}
  /* naziv uz logo nestaje kad se traka proširi (pri pomicanju), ostaje samo znak */
  body header .logo .lg-t{display:inline-block;max-width:24em;overflow:hidden;white-space:nowrap;vertical-align:middle;transition:max-width .7s cubic-bezier(.16,1,.3,1),opacity .35s ease}
  body.scrolled header .logo .lg-t{max-width:0;opacity:0}
  body.scrolled header .logo{gap:0 !important}
  @media (max-width:760px){body header .logo .lg-t{white-space:normal}body.scrolled header .logo .lg-t{white-space:nowrap}}
  /* izbornik: bez vidljive klizne trake, da se sadržaj (i "Zatvori") ne pomiče kad popis preraste ekran */
  body .mm{scrollbar-width:none;-ms-overflow-style:none}
  body .mm::-webkit-scrollbar{display:none}
  /* @kraj-teme */
"""
# ---------------------------------------------------------------- dijelovi stranice
OLD_MENU_JS = re.compile(r"  // overlay izbornik\n  \(\(\)=>\{const ov=document\.getElementById\('overlay'\).*?\}\)\(\);\n", re.S)

def footer_html(p):
    home = f"{p}index.html"
    return f'''<footer class="ft ft2">
  <div class="wrap">
    <div class="ft2-row">
      <a class="ft2-logo" href="{home}"><span class="logo-mk" aria-hidden="true" style="-webkit-mask-image:url({p}img/znak.svg);mask-image:url({p}img/znak.svg)"></span>Odvjetnički ured Ninčević.</a>
      <nav class="ft2-nav" aria-label="Podnožje"><a href="{home}#usluge">Usluge</a><a href="{p}situacije.html">Situacije</a><a href="{home}#ured">O uredu</a><a href="{p}kontakt.html">Kontakt</a></nav>
      <p class="ft2-c"><a href="tel:+38521481011">+385 21 481 011</a><a href="mailto:ured.nincevic@gmail.com">ured.nincevic@gmail.com</a></p>
    </div>
    <div class="legal"><span>© 2023 Odvjetnicki Ured Nincevic. All Rights Reserved.</span><span>Trg Hrvatske bratske zajednice 3A, 21000 Split</span></div>
  </div>
</footer>'''

def header_html(p, here=None, back="index.html", home=False):
    """p = prefiks do korijena mockupa ('' ili '../'); here = 'situacije' | 'kontakt' | slug usluge"""
    cur = lambda k: ' aria-current="page"' if here == k else ""
    hp = "" if home else f"{p}index.html"
    pages = [("Početna", hp + "#top", "home"), ("Pravne usluge", hp + "#usluge", None), ("O uredu", hp + "#ured", None),
             ("Odvjetnica", hp + "#odvjetnica", None), ("Situacije", f"{p}situacije.html", "situacije"),
             ("Lokacija", hp + "#lokacija", None), ("Kontakt", f"{p}kontakt.html", "kontakt")]
    # glavna navigacija, uvijek vidljiva na računalu
    main_nav = [("Usluge", hp + "#usluge", "usluge"), ("Situacije", f"{p}situacije.html", "situacije"), ("O uredu", hp + "#ured", None)]
    in_services = here in NAME
    mark = lambda k: cur(k) if k != "usluge" else (' aria-current="page"' if in_services else "")
    CHEV = '<svg class="pm" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.3" aria-hidden="true"><path d="M6 1.5v9M1.5 6h9"/></svg>'
    dd_list = "".join(f'          <li><a href="{p}usluge/{c}.html"{cur(c)}>{icon(c)}<span>{e(n)}</span></a></li>\n' for c, n, _ in SERVICES)
    sit_first = here == "situacije"
    mm_news = "".join(f'      <li><a href="{p}situacije/{n[0]}.html"><span class="dt">{hrdate(n[1])}</span><span class="t">{e(n[3])}</span></a></li>\n' for n in NEWS[:6])
    mm_list = "".join(f'        <li><a href="{p}usluge/{c}.html"{cur(c)}>{icon(c)}<span class="tx"><span class="t">{e(n)}</span><span class="d">{SUMMARY[c]}</span></span>{ARROW}</a></li>\n' for i, (c, n, _) in enumerate(SERVICES, 1))
    mlinks = "".join(
        (f'<div class="dd"><button type="button" class="nav-k nav-dd" aria-expanded="false" aria-controls="navPanel"{mark(k)}>{n}{CHEV}</button>'
         f'<div class="np" id="navPanel" hidden><ul class="dd-list">\n{dd_list}        </ul></div></div>' if k == "usluge"
         else f'<a class="nav-k" href="{h}"{mark(k) if k else ""}>{n}</a>') for n, h, k in main_nav)
    logo_href = "#top" if home else f"{p}index.html"
    banner = "" if True else f'''<aside class="cta-bar" id="ctaBar" aria-label="Kontakt" hidden>
  <div class="wrap cta-bar-in">
    <div class="cta-bar-txt"><p>Kontaktirajte nas već danas.</p><p class="cta-bar-sub">Pravovremeni savjet čuva rokove i ostavlja više mogućnosti za dobro rješenje.</p></div>
    <a class="cta-bar-btn" href="{p}kontakt.html"><span><span class="cta-long">Kontaktirajte nas i z</span><span class="cta-short">Z</span>akažite sastanak</span></a>
    <button class="cta-bar-x" type="button" aria-label="Zatvori obavijest"><i aria-hidden="true"></i></button>
  </div>
</aside>
<script>
  // banner za kontakt: pojavljuje se nakon prvog ekrana, skriva se uz tamnu kontakt sekciju i podnožje
  (()=>{{const b=document.getElementById('ctaBar');if(!b)return;b.hidden=false;let off=false;
    const upd=()=>{{const cta=document.querySelector('section.cta');const vh=innerHeight;
      const ctaIn=cta?cta.getBoundingClientRect().top<vh*.85:false;
      b.classList.toggle('on',!off&&scrollY>Math.min(400,vh*.4)&&!ctaIn)}};
    addEventListener('scroll',upd,{{passive:true}});addEventListener('resize',upd);addEventListener('load',upd);
    if('ResizeObserver' in window)new ResizeObserver(upd).observe(document.documentElement);
    document.addEventListener('DOMContentLoaded',upd);upd();
    b.querySelector('.cta-bar-x').addEventListener('click',()=>{{off=true;upd()}});}})();
</script>

'''
    return f'''<header>
  <div class="wrap nav">
    <a href="{logo_href}" class="logo"><span class="logo-mk" aria-hidden="true" style="-webkit-mask-image:url({p}img/znak.svg);mask-image:url({p}img/znak.svg)"></span><span class="lg-t"><span>Odvjetnički ured</span> <span>Ninčević.</span></span></a>
    <div class="nav-end">
      <a class="nav-phone" href="tel:+38521481011" aria-label="Nazovite nas: +385 21 481 011"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" aria-hidden="true"><path d="M5 3.5h3.5l1.5 4.5-2.2 1.4a11 11 0 0 0 6.8 6.8l1.4-2.2 4.5 1.5V19a1.5 1.5 0 0 1-1.6 1.5A16.5 16.5 0 0 1 3.5 5.1 1.5 1.5 0 0 1 5 3.5z"/></svg><span>+385 21 481 011</span></a>
      <a class="nav-cta" href="{p}kontakt.html"{cur("kontakt")}>Kontakt</a>
      <button type="button" class="nav-menu" aria-expanded="false" aria-controls="navPanel"><span class="nm-t">Pravne usluge</span><span class="nm-i" aria-hidden="true"><i></i><i></i></span></button>
    </div>
  </div>
</header>
<div class="mm" id="navPanel" hidden>
  <div class="mm-top"><div class="mm-sw" role="tablist" aria-label="Izbornik"><button type="button" role="tab" id="mmTabU" aria-controls="mmUsl" aria-selected="{"false" if sit_first else "true"}">Pravne usluge</button><button type="button" role="tab" id="mmTabS" aria-controls="mmSit" aria-selected="{"true" if sit_first else "false"}">Situacije</button><a class="mm-en" href="{p}en.html" lang="en"{' aria-current="page"' if here == "en" else ""}>English</a></div><button type="button" class="mm-x" aria-label="Zatvori izbornik"><span class="mx-t">Zatvori</span><span class="mx-i" aria-hidden="true"><i></i><i></i></span></button></div>
  <ol class="mm-list" id="mmUsl" role="tabpanel" aria-labelledby="mmTabU"{" hidden" if sit_first else ""}>
{mm_list}  </ol>
  <div class="mm-sit" id="mmSit" role="tabpanel" aria-labelledby="mmTabS"{"" if sit_first else " hidden"}>
    <ol class="mm-news">
{mm_news}    </ol>
    <a class="mm-all" href="{p}situacije.html">Sve situacije {ARROW}</a>
  </div>
</div>
<div class="mm-bg" aria-hidden="true"></div>
<a class="wa" href="https://wa.me/385989614520" target="_blank" rel="noopener" aria-label="Pišite nam na WhatsApp"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M12 3.2a8.8 8.8 0 0 0-7.6 13.2L3.2 20.8l4.5-1.2A8.8 8.8 0 1 0 12 3.2z"/><path d="M9.2 8.4c.3-.3.8-.3 1 .1l.7 1.5c.1.3 0 .6-.2.8l-.5.5c.6 1.3 1.6 2.3 2.9 2.9l.5-.5c.2-.2.5-.3.8-.2l1.5.7c.4.2.4.7.1 1-.6.7-1.5 1-2.4.7a7.6 7.6 0 0 1-4.9-4.9c-.3-.9 0-1.8.5-2.6z"/></svg></a>
<script>
  // padajući izbornik: "Pravne usluge" na računalu, "Izbornik" na mobitelu
  (()=>{{const pn=document.getElementById('navPanel'),hd=document.querySelector('header'),bs=[...document.querySelectorAll('[aria-controls="navPanel"]')];let last=null,tm=0;
    const set=(v,b)=>{{clearTimeout(tm);if(v){{pn.classList.remove('out');pn.hidden=false}}else if(!pn.hidden){{pn.classList.add('out');tm=setTimeout(()=>{{pn.hidden=true;pn.classList.remove('out')}},matchMedia('(prefers-reduced-motion: reduce)').matches?0:460)}}hd.classList.toggle('np-open',v);document.body.classList.toggle('mm-open',v);bs.forEach(x=>x.setAttribute('aria-expanded',v&&x===b));
      if(v){{last=b;const pr=document.createElement('i');pr.style.cssText='position:fixed;top:0;right:0;width:1px;height:1px;visibility:hidden';document.body.append(pr);const sg=innerWidth-pr.getBoundingClientRect().right;pr.remove();pn.style.setProperty('--sg',sg+'px');pn.setAttribute('tabindex','-1');pn.focus({{preventScroll:true}})}}else if(last){{last.focus({{preventScroll:true}});last=null}}}};
    bs.forEach(b=>b.addEventListener('click',()=>set(pn.hidden||b.getAttribute('aria-expanded')!=='true',b)));
    pn.addEventListener('click',e=>{{if(e.target.closest('a,.mm-x'))set(false)}});
    addEventListener('keydown',e=>{{if(e.key==='Escape'&&!pn.hidden)set(false)}});
    document.addEventListener('click',e=>{{if(!pn.hidden&&!hd.contains(e.target)&&!pn.contains(e.target))set(false)}});
    const ctr=()=>{{const sc=document.querySelector('.side-nav a[aria-current]');if(!sc)return;const n=sc.closest('.side-nav');n.scrollLeft=sc.offsetLeft-n.offsetLeft-n.clientWidth/2+sc.offsetWidth/2}};addEventListener('load',ctr);
    document.addEventListener('DOMContentLoaded',()=>{{if(matchMedia('(prefers-reduced-motion: reduce)').matches||!('IntersectionObserver' in window))return;
      const io=new IntersectionObserver(es=>es.forEach(x=>{{if(x.isIntersecting){{x.target.classList.add('in2');io.unobserve(x.target)}}}}),{{rootMargin:'0px 0px -6% 0px'}});
      const els=[...document.querySelectorAll('main figure,main li,main form .field,main form .check,main form .btn,main blockquote,main .sp-toc')].filter(el=>!el.closest('.hero,.svc-n')&&!el.classList.contains('svc')&&!el.parentElement.closest('main li'));
      els.forEach(el=>{{el.querySelectorAll('.reveal').forEach(r=>r.classList.remove('reveal'));el.classList.add('rv');const sib=[...el.parentElement.children].filter(c=>els.includes(c));el.style.setProperty('--rd',Math.min(sib.indexOf(el),8)*70+'ms');io.observe(el)}})}});
    const tabs=[...pn.querySelectorAll('[role=tab]')];tabs.forEach(t=>t.addEventListener('click',()=>{{tabs.forEach(x=>{{const on=x===t;x.setAttribute('aria-selected',on);document.getElementById(x.getAttribute('aria-controls')).hidden=!on}})}}));
    let ly=scrollY;addEventListener('scroll',()=>{{const y=scrollY;document.body.classList.toggle('nav-hide',y>ly&&y>240&&pn.hidden);ly=y}},{{passive:true}});}})();
</script>

{banner}<main id="top">
'''

def cta_html(p):
    return f'''  <section data-bg="#3A2A21" data-dark class="cta" id="kontakt">
    <div class="wrap grid">
      <h2>Javite nam se</h2>
      <div class="txt">
        <p>Opišite nam svoj slučaj. Javit ćemo Vam se i dogovoriti sljedeće korake.</p>
        <a class="btn" href="{p}kontakt.html">Pošaljite upit</a>
      </div>
      <div class="cinfo">
        <a href="tel:+38521481011"><small>Telefon ureda</small>+385 21 481 011</a>
        <a href="tel:+385989614520"><small>Nazovite nas</small>+385989614520</a>
        <a href="mailto:ured.nincevic@gmail.com"><small>Pošaljite nam e-poštu</small>ured.nincevic@gmail.com</a>
        <div><small>Adresa ureda</small>Trg Hrvatske bratske zajednice 3A, 21000, Split, Croatia</div>
      </div>
    </div>
  </section>
'''

ARROW = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.3" aria-hidden="true"><path d="M2 8h12M9 3l5 5-5 5"/></svg>'

def news_card(n, p, tag_level="h3"):
    slug, d, tags, title, ex, _ = n
    meta = f'<time datetime="{d}">{hrdate(d)}</time>'
    img = IMG[tags[0]]
    return (f'        <a class="news-item" href="{p}situacije/{slug}.html" data-tags="{" ".join(tags)}">'
            f'<span class="im"><img src="{p}img/original/{img}" alt="" loading="lazy"></span>'
            f'<span><span class="meta">{meta}</span><{tag_level}>{e(title)}</{tag_level}></span>'
            f'<span class="arr">{ARROW}</span></a>\n')

def news_section(items, p, kicker, title, all_href):
    cards = "".join(news_card(n, p) for n in items)
    return f'''  <section data-bg="#FFFFFF" class="s-news">
    <div class="wrap">
      <div class="head">
        <div><p class="kicker">{e(kicker)}</p><h2>{e(title)}</h2></div>
        <a class="more" href="{all_href}">Sve situacije {ARROW}</a>
      </div>
      <div class="news-grid">
{cards}      </div>
    </div>
  </section>

'''

def side_nav(p, current=None):
    cur = ' aria-current="page"'
    lis = "".join(
        f'          <li><a href="{p}usluge/{s}.html"{cur if s == current else ""}>{icon(s)}<span>{e(n)}</span></a></li>\n'
        for s, n, _ in SERVICES)
    return f'''        <nav class="side-nav" aria-label="Pravne usluge">
          <ul>
{lis}          </ul>
        </nav>
'''

# ---------------------------------------------------------------- 1) stranice usluga
def patch_css(t):
    reps = [
        ("height:2px;background:var(--ink);opacity:.14", "height:1px;background:var(--ink);opacity:.14"),
        (".s-body .content{grid-column:1 / span 8}", ".s-body .content{grid-column:5 / -1}"),
        (".s-body .aside{grid-column:10 / -1;", ".s-body .aside{grid-column:1 / span 3;"),
        (".s-body .aside{margin-top:var(--block)}}", ".s-body .aside{order:2;margin-top:var(--block)}}"),
    ]
    for a, b in reps:
        assert t.count(a) == 1, a
        t = t.replace(a, b)
    return t.replace("</style>", EXTRA_CSS + "</style>", 1)

HEAD_RE = re.compile(r"<header>.*?<main id=\"top\">\n", re.S)
CTA_RE = re.compile(r"  <section data-bg=\"#3A2A21\" data-dark class=\"cta\" id=\"kontakt\">.*?</section>\n", re.S)

RASTER_JS = "<script>\n  // raster efekt na slikama usluga: slika postaje mreža točaka koje plutaju prema mišu\n  (()=>{if(!matchMedia('(hover:hover) and (pointer:fine)').matches||matchMedia('(prefers-reduced-motion: reduce)').matches)return;\n    const BG=[243,236,227],STEP=9,SIGMA=110,PULL=.32;\n    const setup=box=>{const img=box.querySelector('img');if(!img||box.dataset.raster)return;box.dataset.raster='1';\n      if(getComputedStyle(box).position==='static')box.style.position='relative';\n      const cv=document.createElement('canvas');cv.className='raster';cv.setAttribute('aria-hidden','true');box.appendChild(cv);\n      const ctx=cv.getContext('2d');let dots=null,W=0,H=0,dpr=1,raf=0,on=false,mx=-1e4,my=-1e4,alive=0;\n      const build=()=>{const r=box.getBoundingClientRect();W=Math.round(r.width);H=Math.round(r.height);if(!W||!H||!img.naturalWidth)return false;\n        dpr=Math.min(2,devicePixelRatio||1);cv.width=W*dpr;cv.height=H*dpr;\n        // uzorkovanje slike uz object-fit:cover\n        const off=document.createElement('canvas');off.width=W;off.height=H;const o=off.getContext('2d');\n        const s=Math.max(W/img.naturalWidth,H/img.naturalHeight),dw=img.naturalWidth*s,dh=img.naturalHeight*s;\n        o.drawImage(img,(W-dw)/2,(H-dh)/2,dw,dh);let px;try{px=o.getImageData(0,0,W,H).data}catch(e){return false}\n        dots=[];for(let y=STEP/2;y<H;y+=STEP)for(let x=STEP/2;x<W;x+=STEP){const i=((y|0)*W+(x|0))*4,R=px[i],G=px[i+1],B=px[i+2];\n          const lum=(.299*R+.587*G+.114*B)/255;dots.push({hx:x,hy:y,x,y,vx:0,vy:0,r:STEP*.5*(.28+.72*Math.pow(1-lum,.85))+.6,c:`rgb(${R},${G},${B})`})}\n        return true};\n      const frame=()=>{ctx.setTransform(dpr,0,0,dpr,0,0);ctx.fillStyle=`rgb(${BG})`;ctx.fillRect(0,0,W,H);let moving=0;\n        for(const d of dots){let tx=d.hx,ty=d.hy;if(on){const dx=mx-d.hx,dy=my-d.hy,f=Math.exp(-(dx*dx+dy*dy)/(2*SIGMA*SIGMA));tx+=dx*PULL*f;ty+=dy*PULL*f}\n          d.vx=(d.vx+(tx-d.x)*.12)*.78;d.vy=(d.vy+(ty-d.y)*.12)*.78;d.x+=d.vx;d.y+=d.vy;if(Math.abs(d.vx)+Math.abs(d.vy)>.02)moving=1;\n          ctx.fillStyle=d.c;ctx.beginPath();ctx.arc(d.x,d.y,d.r,0,6.2832);ctx.fill()}\n        if(on||moving||alive>0){alive--;raf=requestAnimationFrame(frame)}else raf=0};\n      const kick=()=>{if(!raf)raf=requestAnimationFrame(frame)};\n      box.addEventListener('pointerenter',e=>{if(box.classList.contains('tone')&&!box.classList.contains('in'))return;\n        if(!dots||Math.round(box.getBoundingClientRect().width)!==W){if(!build())return}\n        const r=box.getBoundingClientRect();mx=e.clientX-r.left;my=e.clientY-r.top;on=true;box.classList.add('rastered');alive=2;if(!raf)frame()});\n      box.addEventListener('pointermove',e=>{if(!on)return;const r=box.getBoundingClientRect();mx=e.clientX-r.left;my=e.clientY-r.top;kick()});\n      box.addEventListener('pointerleave',()=>{if(!on)return;on=false;box.classList.remove('rastered');alive=30;kick()});\n      addEventListener('resize',()=>{dots=null})};\n    const init=()=>document.querySelectorAll('.cards .card .tone, .ov-services .im').forEach(setup);\n    if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();})();\n</script>\n"

TITLE_JS = "  // naslov: riječi izranjaju iz maske, podnaslov slijedi\n  (()=>{const h=document.querySelector('main h1');if(!h)return;h.setAttribute('aria-label',h.textContent.trim());h.classList.add('hero-title');\n    const wrap=node=>{[...node.childNodes].forEach(n=>{if(n.nodeType===3){const f=document.createDocumentFragment();\n        n.textContent.split(/(\\s+)/).forEach(t=>{if(!t)return;if(/^\\s+$/.test(t)){f.append(t);return}\n          const w=document.createElement('span');w.className='w';w.setAttribute('aria-hidden','true');const i=document.createElement('i');i.textContent=t;w.append(i);f.append(w)});\n        n.replaceWith(f)}else if(n.nodeType===1)wrap(n)})};\n    wrap(h);h.querySelectorAll('.w > i').forEach((x,k)=>x.style.transitionDelay=(k*60)+'ms');\n    const sub=h.nextElementSibling;if(sub&&sub.tagName==='P'){sub.classList.remove('reveal');sub.classList.add('t-sub')}\n    requestAnimationFrame(()=>requestAnimationFrame(()=>h.classList.add('go')));})();\n"
import json
WPC = json.loads((Path(__file__).parent / "wpcontent.json").read_text())
SUBS = {}   # kategorija -> (uvod, [(slug, kratki naziv, puni naziv, blokovi)])
for slug_, _, _ in SERVICES:
    intro_, secs_ = split_sections(WPC[slug_])
    assert len(secs_) == len(SHORT[slug_]), slug_
    SUBS[slug_] = (intro_, [(slugify(sh), sh, full, bl) for sh, (full, bl) in zip(SHORT[slug_], secs_)])
SP_JS = "  // sadržaj stranice usluge: ističe dio koji se trenutno čita\n  (()=>{const ls=[...document.querySelectorAll('.sp-toc ol a')];if(!ls.length)return;const ss=ls.map(a=>document.querySelector(a.getAttribute('href')));\n    const upd=()=>{let k=0;ss.forEach((x,i)=>{if(x&&x.getBoundingClientRect().top<innerHeight*.35)k=i});ls.forEach((a,i)=>a.classList.toggle('on',i===k))};\n    addEventListener('scroll',upd,{passive:true});upd();})();\n"
for slug, name, img in SERVICES:
    pick_opts = "".join(f'<option value="{c}.html"{" selected" if c == slug else ""}>{e(n)}</option>' for c, n, _ in SERVICES)
    t = (ORIG / f"{slug}.html").read_text()
    t = patch_css(t)
    t = HEAD_RE.sub(lambda m: header_html("../", slug, "index.html#usluge"), t, count=1)
    t = t.replace('      <p class="kicker"><a href="../index.html#usluge">Pravne usluge</a></p>\n', "")
    t = t.replace("</style>", OVERLAY_CSS + "</style>", 1)
    i_ = t.rfind("</script>"); t = t[:i_] + TITLE_JS + t[i_:]
    t = re.sub(r"<h1>Odvjetnik za (.+?)</h1>", r'<h1>Odvjetnik za <span class="serif">\1</span></h1>', t, count=1)
    # nova stranica usluge: uvod sa slikom, pregled tema, tekst sa sadržajem, ostala područja
    lead = plain(re.search(r'<p class="lead">(.*?)</p>', t, re.S).group(1)).rstrip(".") + "."
    h1_txt = plain(re.search(r'<h1>(.*?)</h1>', t, re.S).group(1))
    img_tag = re.search(r'<div class="wrap s-img">.*?(<img [^>]+>)', t, re.S).group(1)
    intro, subs = SUBS[slug]
    cards = "".join(
        f'          <li><a href="#{ss}"><h3>{e(sh)}</h3><p>{e(excerpt(" ".join(bl), 120))}</p><span class="go">Pročitajte više {ARROW}</span></a></li>\n'
        for i, (ss, sh, _, bl) in enumerate(subs, 1))
    toc = "".join(f'          <li><a href="#{ss}">{e(sh)}</a></li>\n' for ss, sh, _, _ in subs)
    secs = "".join(
        f'        <section class="sp-sec" id="{ss}"><h2>{e(full)}</h2>\n'
        + "".join(f"          {b}\n" for b in bl) + '        </section>\n'
        for i, (ss, sh, full, bl) in enumerate(subs, 1))
    body = f"""  <section data-bg="#FFFFFF" class="sp-hero">
    <div class="wrap">
      <div class="sp-head">
        <div class="sp-hero-t">
          <h1>{e(h1_txt)}</h1>
        </div>
        <div class="sp-hero-r">
          <p class="sp-lead">{e(lead)}</p>
        </div>
      </div>
      <figure class="sp-img">{img_tag}</figure>
    </div>
  </section>

  <section data-bg="#FFFFFF" class="sp-over">
    <div class="wrap">
      <div class="sp-over-h">
        <h2>S čime Vam možemo pomoći <span class="sp-u">u području</span> <label class="sp-pick"><span class="vh">Odaberite pravnu uslugu</span><select onchange="if(this.value)location.href=this.value">{pick_opts}</select><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true"><path d="M5 9l7 7 7-7"/></svg></label></h2>
      </div>
      <ol class="sp-cards">
{cards}      </ol>
    </div>
  </section>

  <section data-bg="#FFFFFF" class="sp-body">
    <div class="wrap sp-grid">
      <aside class="sp-toc">
        <p>Sadržaj</p>
        <ol>
{toc}        </ol>
      </aside>
      <article class="sp-text">
        <div class="sp-intro">
""" + "".join(f"          {b}\n" for b in intro) + f"""        </div>
{secs}      </article>
    </div>
  </section>

"""
    a_ = t.index('  <section data-bg="#FFFFFF" class="s-hero">') if '<section data-bg="#FFFFFF" class="s-hero">' in t else re.search(r'  <section [^>]*class="s-hero">', t).start()
    b_ = CTA_RE.search(t).start()
    t = t[:a_] + body + t[b_:]
    t = t.replace("</script>\n</body>", SP_JS + "</script>\n</body>", 1) if "</script>\n</body>" in t else t
    t = CTA_RE.sub(lambda m: cta_html("../"), t, count=1)
    (MOCK / "usluge" / f"{slug}.html").write_text(t)

# ---------------------------------------------------------------- zajednički dijelovi za nove stranice
base = (MOCK / "usluge" / "ugovori.html").read_text()
STYLE_HEAD = base[:base.index("</head>")]
SCRIPT = base[base.index("<script>", base.index("</footer>")):]   # samo skripte iza podnožja

def page(title, p, here, main, extra_css="", body_attr="", extra_js="", back="index.html"):
    head = re.sub(r"<title>.*?</title>", f"<title>{e(title)}</title>", STYLE_HEAD)
    if extra_css:
        head = head.replace("</style>", extra_css + "</style>", 1)
    footer = '''</main>

<footer>
  <div class="wrap">
    <div class="legal">
      <span>© 2023 Odvjetnicki Ured Nincevic. All Rights Reserved.</span>
    </div>
  </div>
</footer>

'''
    script = SCRIPT.replace("</script>", extra_js + "</script>", 1) if extra_js else SCRIPT
    return head + "</head>\n<body" + body_attr + ">\n\n" + header_html(p, here, back) + main + footer + script

# ---------------------------------------------------------------- 2) novosti.html
filters = '<button type="button" data-f="" aria-pressed="true">Sve</button>' + "".join(
    f'<button type="button" data-f="{s}" aria-pressed="false">{e(n)}</button>' for s, n, _ in SERVICES)
main = f'''
  <section data-bg="#FFFFFF" class="s-hero">
    <div class="wrap">
      <h1>Situacije</h1>
      <p class="lead">Česte pravne situacije iz svakodnevnog života i poslovanja, i što u njima učiniti.</p>
    </div>
  </section>

  <section data-bg="#FFFFFF" class="n-list">
    <div class="wrap">
      <div class="news-grid" id="newsGrid">
{"".join(news_card(n, "") for n in NEWS)}      </div>
    </div>
  </section>

''' + cta_html("")
FILTER_JS = r"""  // filtriranje novosti po području (i preko ?usluga=)
  (()=>{const bs=[...document.querySelectorAll('.filters button')],items=[...document.querySelectorAll('#newsGrid .news-item')];
    const set=f=>{bs.forEach(b=>b.setAttribute('aria-pressed',b.dataset.f===f));
      items.forEach(it=>it.hidden=!!f&&!it.dataset.tags.split(' ').includes(f));
      const u=new URL(location);f?u.searchParams.set('usluga',f):u.searchParams.delete('usluga');history.replaceState(null,'',u)};
    bs.forEach(b=>b.addEventListener('click',()=>set(b.dataset.f)));
    const q=new URLSearchParams(location.search).get('usluga');if(q&&bs.some(b=>b.dataset.f===q))set(q);})();
"""
(MOCK / "situacije.html").write_text(page("Situacije – Odvjetnički ured Ninčević", "", "situacije", main))

# ---------------------------------------------------------------- 3) novosti/<slug>.html
(MOCK / "situacije").mkdir(exist_ok=True)
for n in NEWS:
    slug, d, tags, title, ex, body = n
    related = [m for m in NEWS if m is not n and set(m[2]) & set(tags)]
    related += [m for m in NEWS if m is not n and m not in related]
    tag_links = "".join(f'<li><a href="../usluge/{t}.html">{e(NAME[t])}</a></li>' for t in tags)
    paras = "".join(f"        <p>{e(x)}</p>\n" for x in body)
    main = f'''
  <section data-bg="#FFFFFF" class="s-hero a-hero">
    <div class="wrap a-col">
      <p class="kicker"><span>{hrdate(d)}</span><span>{", ".join(e(NAME[x]) for x in tags)}</span></p>
      <h1>{e(title)}</h1>
      <p class="lead">{e(ex)}</p>
    </div>
  </section>

  <div class="wrap a-fig"><span class="tone"><img src="../img/original/{IMG[tags[0]]}" alt=""></span></div>

  <section data-bg="#FFFFFF" class="a-body">
    <div class="wrap a-col">
      <article class="a-text">
{paras}      </article>
    </div>
  </section>

  <section data-bg="#FFFFFF" class="a-more">
    <div class="wrap">
      <h2>Slične situacije</h2>
      <div class="news-grid">
{"".join(news_card(m, "../") for m in related[:3])}      </div>
    </div>
  </section>

''' + cta_html("../")
    (MOCK / "situacije" / f"{slug}.html").write_text(page(f"{title} – Odvjetnički ured Ninčević", "../", None, main, back="situacije.html"))

# ---------------------------------------------------------------- 4) kontakt.html
main = f'''
  <section data-bg="#FFFFFF" class="k-page" id="kontakt">
    <div class="wrap grid">
      <h1>Kontaktirajte <span class="serif">nas</span></h1>
      <div class="txt">
        <p>Ukratko nam opišite o čemu se radi i ostavite kontakt na koji Vam se možemo javiti.</p>
      </div>
      <div class="k-panel k-form" id="kForm">
        <form novalidate>
          <div class="field"><label for="f-ime">Ime i prezime</label><input id="f-ime" name="ime" autocomplete="name" required><span class="err-msg">Upišite ime i prezime.</span></div>
          <div class="field"><label for="f-mail">E-pošta</label><input id="f-mail" name="email" type="email" autocomplete="email" required><span class="err-msg">Upišite ispravnu adresu e-pošte.</span></div>
          <div class="field full"><label for="f-tel">Telefon <span class="opt">(neobavezno)</span></label><input id="f-tel" name="telefon" type="tel" autocomplete="tel"></div>
          <div class="field full"><label for="f-msg">Kako Vam možemo pomoći?</label><textarea id="f-msg" name="poruka" rows="5" placeholder="Ukratko opišite svoj slučaj" required></textarea><span class="err-msg">Napišite nam nekoliko riječi o svom slučaju.</span></div>
          <label class="consent"><input type="checkbox" name="privola" required><span>Pristajem da se moji podaci koriste isključivo kako bi mi ured odgovorio na upit.</span></label>
          <div class="k-actions"><button class="btn" type="submit">Pošaljite upit {ARROW}</button></div>
        </form>
        <div class="k-done" role="status" aria-live="polite">
          <h3>Hvala na poruci.</h3>
          <p>Vaš upit je zaprimljen. Javit ćemo Vam se u najkraćem mogućem roku.</p>
        </div>
      </div>
    </div>
  </section>

  <section data-bg="#FFFFFF" class="k-direct">
    <div class="wrap">
      <p class="kicker">Izravni kontakt</p>
      <div class="k-info">
        <a href="tel:+38521481011"><small>Telefon ureda</small>+385 21 481 011</a>
        <a href="tel:+385989614520"><small>Nazovite nas</small>+385989614520</a>
        <a href="mailto:ured.nincevic@gmail.com"><small>Pošaljite nam e-poštu</small>ured.nincevic@gmail.com</a>
        <div><small>Adresa ureda</small>Trg Hrvatske bratske zajednice 3A, 21000, Split, Croatia</div>
      </div>
    </div>
  </section>

  <section data-bg="#FFFFFF" class="lawyer k-about" id="o-nama">
    <div class="wrap grid">
      <div class="txt">
        <h2 class="kicker">O nama</h2>
        <h3>Odvjetnički ured Ninčević</h3>
        <p class="role">Lola Ninčević Ive, odvjetnica, mag. iur.</p>
        <p>Pružamo pravnu pomoć građanima i tvrtkama u Splitu. Iskustvo smo stjecali u odvjetničkim uredima, na predmetima iz različitih pravnih područja, a danas svaki predmet osobno pratimo od prvog razgovora do rješenja.</p>
        <p>Na složenim predmetima surađujemo s iskusnim samostalnim odvjetnicima, a Vaš slučaj i dalje vodi jedna osoba koja ga dobro poznaje.</p>
      </div>
      <figure class="img"><span class="tone"><img class="photo" src="img/original/odvjetnica.jpg" alt="Lola Ninčević Ive"></span></figure>
    </div>
  </section>

  <section data-bg="#FFFFFF" class="map" id="lokacija">
    <div class="wrap">
      <div class="map-frame">
        <iframe title="Karta: Odvjetnički ured Ninčević, Trg Hrvatske bratske zajednice 3A, Split" src="https://maps.google.com/maps?q=Trg%20Hrvatske%20bratske%20zajednice%203A%2C%2021000%20Split&z=16&output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
      </div>
      <div class="map-cap">
        <span>Trg Hrvatske bratske zajednice 3A, 21000 Split</span>
        <a class="ul" href="https://www.google.com/maps/search/?api=1&query=Trg+Hrvatske+bratske+zajednice+3A,+21000+Split" target="_blank" rel="noopener">Otvori u Google Mapsu</a>
      </div>
    </div>
  </section>
'''
FORM_JS = r"""  // kontakt forma (mockup: ne šalje se nikamo, samo prikazuje potvrdu)
  (()=>{const box=document.getElementById('kForm'),f=box.querySelector('form');
    const ok=el=>el.type==='checkbox'?el.checked:el.type==='email'?/^\S+@\S+\.\S+$/.test(el.value.trim()):!!el.value.trim();
    const mark=el=>{const w=el.closest('.field,.consent');w.classList.toggle('err',!ok(el));return ok(el)};
    f.querySelectorAll('[required]').forEach(el=>el.addEventListener(el.type==='checkbox'?'change':'input',()=>{if(el.closest('.err'))mark(el)}));
    f.addEventListener('submit',ev=>{ev.preventDefault();const bad=[...f.querySelectorAll('[required]')].filter(el=>!mark(el));
      if(bad.length){bad[0].focus();return}box.classList.add('sent');box.querySelector('.k-done').focus?.()});})();
"""
(MOCK / "kontakt.html").write_text(page("Kontakt – Odvjetnički ured Ninčević", "", "kontakt", main,
    extra_css=CONTACT_CSS, extra_js=FORM_JS))
# ---------------------------------------------------------------- 5) en.html (članak na engleskom)
EN_AREAS = [("ugovori","Contracts","Drafting, reviewing and negotiating contracts."),
  ("nekretnine","Real estate","Purchase and sale, lease, land registry and title registration."),
  ("naknada-stete","Damages","Compensation after traffic accidents, workplace injuries or property damage."),
  ("nasljedno-pravo","Inheritance","Wills, probate proceedings and inheritance disputes."),
  ("poslovno-pravno-savjetovanje","Business law","Company formation, business contracts and regulatory compliance."),
  ("radno-pravo","Employment law","Dismissals, employment contracts, disputes and work permits for foreign workers."),
  ("brak","Family law","Divorce, marital agreements and matrimonial property."),
  ("prekrsaj","Misdemeanours","Representation in misdemeanour proceedings and appeals against penalty notices."),
  ("ovrha","Enforcement","Enforcement on salary, bank accounts and real estate, and objections to enforcement orders.")]
en_list = "".join(f'          <li><a href="usluge/{c}.html"><strong>{e(t)}</strong> <span>{e(d)}</span></a></li>\n' for c, t, d in EN_AREAS)
main = f'''
  <section data-bg="#FFFFFF" class="s-hero a-hero" lang="en">
    <div class="wrap a-col">
      <p class="kicker"><span>Odvjetnički ured Ninčević</span><span>Split, Croatia</span></p>
      <h1>Legal help in Split, in English</h1>
      <p class="lead">A law office in Split advising individuals and companies, from the first conversation to the final resolution.</p>
    </div>
  </section>

  <div class="wrap a-fig"><span class="tone"><img src="img/original/Landing-page-main-photo-1-e1732635970987.jpg" alt="Court building in Split"></span></div>

  <section data-bg="#FFFFFF" class="a-body" lang="en">
    <div class="wrap a-col">
      <article class="a-text">
        <p>Whether you live in Croatia, own property here or run a business in the country, dealing with a legal matter in a foreign language can be difficult. We explain your situation clearly, in English, and guide you through every step of the process.</p>
        <p>The office is led by attorney Lola Ninčević Ive, who personally handles each case from the first meeting to its resolution. On more complex matters we work together with experienced independent attorneys, while your case remains with one person who knows it well.</p>
        <h2>Areas of practice</h2>
        <ul class="en-areas">
{en_list}        </ul>
        <p class="en-note">Detailed descriptions of each area are available in Croatian.</p>
        <h2>Get in touch</h2>
        <p>Briefly describe your situation and we will get back to you to discuss the next steps.</p>
        <ul class="en-contact">
          <li><span>Phone</span><a href="tel:+38521481011">+385 21 481 011</a></li>
          <li><span>Mobile</span><a href="tel:+385989614520">+385 98 961 4520</a></li>
          <li><span>Email</span><a href="mailto:ured.nincevic@gmail.com">ured.nincevic@gmail.com</a></li>
          <li><span>Address</span>Trg Hrvatske bratske zajednice 3A, 21000 Split, Croatia</li>
        </ul>
      </article>
    </div>
  </section>
'''
(MOCK / "en.html").write_text(page("Lawyer in Split – Odvjetnički ured Ninčević", "", "en", main).replace('<html lang="hr">', '<html lang="en">', 1))

home_p = MOCK / "index.html"
h = home_p.read_text()
h = re.sub(r"\n  /\* @izbornik \*/.*?/\* @kraj-izbornika \*/\n", "\n", h, flags=re.S)
h = h.replace("</style>", OVERLAY_CSS + "</style>", 1)
# naslovnica: vlastiti stilovi (lista usluga, odvjetnica, pregled situacija)
NEWS_CSS = EXTRA_CSS[EXTRA_CSS.index("  /* novosti: kartice bez slike"):EXTRA_CSS.index("  .news-item[hidden]")]
HOME_CSS = "  /* @naslovnica */\n" + NEWS_CSS + r"""
  /* hero: samo naslov i široka fotografija ureda */
  body .hero .img{grid-column:1 / -1}
  body .hero .img img{aspect-ratio:21/9}
  @media (max-width:640px){body .hero .img img{aspect-ratio:4/3}}
  /* pravne usluge: ikona, naziv i opis lijevo, pojedine usluge desno u dva stupca */
  .svc-head{display:grid;grid-template-columns:repeat(12,1fr);gap:var(--gap);align-items:end;margin-bottom:var(--block)}
  body .svc-head .title{grid-column:1 / span 6;margin-bottom:0}
  .svc-list{list-style:none;border-top:1px solid var(--line)}
  .svc{position:relative;display:grid;grid-template-columns:repeat(12,1fr);gap:var(--gap);align-items:start;padding:var(--mid) 0;border-bottom:1px solid var(--line)}
  .svc-ic{grid-column:1 / span 1;color:var(--ink)}
  .svc-ic .ic{display:block;width:40px;height:40px;transition:transform .5s cubic-bezier(.16,1,.3,1)}
  .svc:hover .svc-ic .ic{transform:translateY(-3px)}
  .svc-main{grid-column:2 / span 5;display:flex;flex-direction:column;gap:var(--head)}
  .svc h4{font-size:clamp(28px,2.8vw,42px);letter-spacing:-.02em;line-height:1.05}
  .svc-link::after{content:"";position:absolute;inset:0}
  .svc-main p{font-size:var(--t-base);line-height:1.5;color:var(--text);max-width:34em}
  .svc-all{display:inline-flex;align-items:center;gap:8px;font-size:var(--t-sm);color:var(--blue)}
  .svc-all svg{width:14px;height:14px;transition:transform .35s cubic-bezier(.16,1,.3,1)}
  .svc:hover .svc-all svg{transform:translateX(4px)}
  .svc:hover h4{color:var(--blue)}
  .tags{grid-column:7 / -1;list-style:none;display:grid;grid-template-columns:1fr 1fr;column-gap:var(--gap);align-content:start;padding-top:6px}
  .tags li:nth-child(-n+2){border-top:1px solid var(--line)}
  .tags a{position:relative;z-index:1;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:11px 0;border-bottom:1px solid var(--line);font-size:var(--t-sm);line-height:1.3;color:var(--ink);transition:color .2s ease,padding .3s cubic-bezier(.16,1,.3,1)}
  .tags a svg{flex:none;width:12px;height:12px;color:var(--blue);opacity:0;transform:translateX(-6px);transition:opacity .2s ease,transform .3s cubic-bezier(.16,1,.3,1)}
  .tags a:hover{color:var(--blue);padding-left:6px}
  .tags a:hover svg{opacity:1;transform:none}
  @media (max-width:1000px){.svc-head{grid-template-columns:1fr}body .svc-head .title{grid-column:1 / -1}
    .svc{grid-template-columns:48px 1fr;gap:var(--act) var(--gap)}.svc-ic{grid-column:1}.svc-ic .ic{width:32px;height:32px}.svc-main{grid-column:2}.tags{grid-column:2}}
  @media (max-width:640px){.svc{grid-template-columns:1fr}.svc-main,.tags{grid-column:1}.tags{grid-template-columns:1fr}.tags li:nth-child(2){border-top:0}.tags a svg{opacity:1;transform:none}}
  /* odvjetnica: tekst lijevo, portret desno */
  .lawyer .grid{align-items:start}
  .lawyer .txt{grid-column:1 / span 6}
  .lawyer .img{grid-column:8 / span 4}
  .lawyer .img img{width:100%;aspect-ratio:4/5;object-fit:cover;object-position:50% 18%}
  .lawyer h3{font-size:var(--t-sec);letter-spacing:-.04em;line-height:1}
  .lawyer .role{margin:var(--head) 0 var(--act);font-size:var(--t-md);color:var(--muted)}
  .lawyer .txt p:last-child{max-width:34em}
  @media (max-width:1000px){.lawyer .txt,.lawyer .img{grid-column:1 / -1}.lawyer .grid{row-gap:var(--block)}}
  /* @kraj-naslovnice */
"""
h = re.sub(r"\n  /\* @naslovnica \*/.*?/\* @kraj-naslovnice \*/\n", "\n", h, flags=re.S)
h = h.replace("</style>", HOME_CSS + "</style>", 1)
# pregled situacija na naslovnici: tri najnovije
sit = news_section(NEWS[:3], "", "Iz svakodnevne prakse", "Česte pravne situacije", "situacije.html").replace('class="s-news"', 'class="s-news" id="situacije"', 1)
h = re.sub(r"<!-- @situacije -->\n.*?<!-- @kraj-situacija -->\n", lambda m: "<!-- @situacije -->\n" + sit + "<!-- @kraj-situacija -->\n", h, count=1, flags=re.S)
# pravne usluge na naslovnici: ikona, naziv kategorije, opis i oznake koje vode na pojedine usluge
svc_cards = "".join(
    f'        <li class="svc" style="--i:{i - 1}"><span class="svc-ic">{icon(c)}</span><div class="svc-main"><h4><a class="svc-link" href="usluge/{c}.html">{e(n)}</a></h4>'
    f'<p>{SUMMARY[c]}</p><span class="svc-all">Sve o području {ARROW}</span></div><ul class="tags" aria-label="Usluge: {e(n)}">'
    + "".join(f'<li><a href="usluge/{c}.html#{ss}"><span>{e(sh)}</span>{ARROW}</a></li>' for ss, sh, _, _ in SUBS[c][1]) +
    '</ul></li>\n'
    for i, (c, n, _) in enumerate(SERVICES, 1))
svc_block = ('      <div class="svc-head">\n        <h3 class="title">Pravne usluge</h3>\n      </div>\n'
             '      <ol class="svc-list svc-stack">\n' + svc_cards + '      </ol>\n')
h = re.sub(r'      <div class="svc-head">\n.*?</ol>\n', lambda m: svc_block, h, count=1, flags=re.S)
h = h.replace("Oznake uz svaku uslugu pokazuju s čime nam se klijenti najčešće obraćaju.", "Oznake ispod svakog područja vode izravno na pojedinu uslugu.")
h = h.replace("Pravna jasnoća uz osobni pristup.", "Pravna jasnoća &amp; osobni pristup.")
h = h.replace('<a href="#top" class="logo swap" aria-label="Odvjetnički ured Ninčević"><span class="n1">Odvjetnički ured Ninčević</span><span class="n2" aria-hidden="true">Odvjetnica Ninčević</span></a>',
              '<a href="#top" class="logo">Odvjetnički ured Ninčević</a>')
if 'class="ov-head' not in h:
    h = h.replace('<nav class="ov-services" aria-label="Pravne usluge">', '<p class="ov-head ov-anim">Pravne usluge</p>\n    <nav class="ov-services" aria-label="Pravne usluge">', 1)
h = h.replace('<p class="ov-head ov-anim">Odaberite uslugu</p>', '<p class="ov-head ov-anim">Pravne usluge</p>')
h = h.replace('<a href="#top" class="logo">Odvjetnički ured Ninčević</a>', '<a href="#top" class="logo">Odvjetnički ured Ninčević</a>')
h = h.replace('<a href="#top" class="logo">Odvjetnički ured&nbsp;<b class="serif">Ninčević</b></a>', '<a href="#top" class="logo">Odvjetnički ured Ninčević</a>')
h = h.replace('<div class="sp-line"><span><b class="serif">Ninčević.</b></span></div>', '<div class="sp-line"><span>Ninčević.</span></div>')
for f_ in (OLD_FONT, FONT_PREV, FONT_CORM):
    h = h.replace(f_ + "\n", "")
h = h.replace(FONT_HEDVIG, SANS_OLD)
for a_, b_ in [
    ('aria-label="Pravna jasnoća &amp; osobni pristup.">Pravna jasnoća &amp; osobni pristup.</h1>',
     'aria-label="Pravna jasnoća &amp; osobni pristup.">Pravna jasnoća &amp; <span class="serif">osobni pristup.</span></h1>'),
    ('<h3 class="title">Pravne usluge</h3>', '<h3 class="title">Pravne <span class="serif">usluge</span></h3>'),
    ('<h2>Najviša razina pravne podrške</h2>', '<h2>Najviša razina <span class="serif">pravne podrške</span></h2>'),
    ('<h2>Kontaktirajte nas</h2>', '<h2>Javite nam se</h2>'),
]:
    h = h.replace(a_, b_)
h = h.replace('<a href="#top" class="logo">Odvjetnički ured Ninčević</a>', '<a href="#top" class="logo">Odvjetnički ured Ninčević.</a>')
h = re.sub(r'<a href="#top" class="logo[^"]*"[^>]*>.*?</a>', lambda m: '<a href="#top" class="logo">Odvjetnički ured Ninčević.</a>', h, count=1, flags=re.S)
h = re.sub(r'<header>.*?<main id="top">\n', lambda m: header_html("", home=True), h, count=1, flags=re.S)
h = h.replace('<b class="bold">Pravna rješenja</b> s osobnim pristupom</h1>', 'Pravna rješenja s osobnim pristupom</h1>')
h = h.replace('aria-label="Pravna rješenja s osobnim pristupom">Pravna rješenja s osobnim pristupom</h1>', 'aria-label="Pravna rješenja s osobnim pristupom"><span class="acc">Pravna rješenja</span> s osobnim pristupom</h1>')
if 'class="sp-mark"' not in h:
    h = h.replace('  <div class="wrap sp-main">\n', '  <div class="wrap sp-main">\n    <img class="sp-mark" src="img/original/znak.png" alt="" width="90" height="114">\n', 1)
h = re.sub(r"\n\n+(?=  /\* @izbornik \*/)", "\n", h)  # bez nakupljanja praznih redaka
home_p.write_text(h)
for f_ in [MOCK / "index.html", MOCK / "kontakt.html", MOCK / "situacije.html", MOCK / "en.html", *(MOCK / "usluge").glob("**/*.html"), *(MOCK / "situacije").glob("*.html")]:
    s_ = f_.read_text()
    s2_ = re.sub(r'data-bg="#[0-9A-Fa-f]{6}"', 'data-bg="#FFFFFF"', s_).replace(" data-dark", "")
    s2_ = s2_.replace(SANS_OLD, FONT_HEDVIG).replace(FONT_COMM, FONT_HEDVIG).replace(FONT_INTER, FONT_HEDVIG)
    s2_ = re.sub(r'<link href="https://fonts\.googleapis\.com/css2\?[^"]*" rel="stylesheet">', lambda m: FONT_HEDVIG, s2_)
    s2_ = re.sub(r"  /\* @tema.*?/\* @kraj-teme \*/\n", "", s2_, flags=re.S).replace("</style>", THEME_CSS + "</style>", 1)
    s2_ = OLD_MENU_JS.sub("", s2_)
    pre_ = "../" * (len(f_.relative_to(MOCK).parts) - 1)
    s2_ = re.sub(r'<footer(?: class="ft[^"]*")?>.*?</footer>', lambda m: footer_html(pre_), s2_, count=1, flags=re.S)
    if s2_ != s_:
        f_.write_text(s2_)
print("ok", len(NEWS), "situacija")
