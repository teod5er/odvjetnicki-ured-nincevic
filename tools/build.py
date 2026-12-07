#!/usr/bin/env python3
# Generira: lijevu navigaciju + novosti na stranicama usluga, novosti.html, novosti/*.html, kontakt.html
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
FONT_HEDVIG = '<link href="https://fonts.googleapis.com/css2?family=Hedvig+Letters+Sans&family=Hedvig+Letters+Serif:opsz@12..24&display=swap" rel="stylesheet">'
FONT = FONT_CORM
FONT_COMM = '<link href="https://fonts.googleapis.com/css2?family=Commissioner:wght@300..900&display=swap" rel="stylesheet">'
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
  /* @kraj-izbornika */
"""

# ---------------------------------------------------------------- dijelovi stranice
def header_html(p, here=None, back="original-uljepsan.html", home=False):
    """p = prefiks do korijena mockupa ('' ili '../'); here = 'novosti' | 'kontakt' | slug usluge"""
    cur = lambda k: ' aria-current="page"' if here == k else ""
    hp = "" if home else f"{p}original-uljepsan.html"
    links = "".join(
        f'      <a class="ov-link" href="{p}usluge/{s}.html"{cur(s)}><span class="im"><img src="{p}img/original/{img}" alt="" loading="lazy"></span><span class="t">{e(n)}</span></a>\n'
        for s, n, img in SERVICES)
    pages = [("Početna", hp + "#top", "home"), ("O uredu", hp + "#ured", None), ("Lokacija", hp + "#lokacija", None),
             ("Novosti", f"{p}novosti.html", "novosti"), ("Kontakt", f"{p}kontakt.html", "kontakt")]
    plinks = "".join(f'      <a class="ov-link ov-anim" href="{h}"{cur(k) if k else ""}>{n}</a>\n' for n, h, k in pages)
    logo_href = "#top" if home else f"{p}original-uljepsan.html"
    banner = "" if here == "kontakt" else f'''<aside class="cta-bar" id="ctaBar" aria-label="Kontakt" hidden>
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
    <a href="{logo_href}" class="logo"><img class="logo-mark" src="{p}img/original/znak.png" alt="" width="90" height="114">Odvjetnički ured Ninčević.</a>
    <button class="menu-btn" id="menuBtn" aria-label="Otvori izbornik" aria-expanded="false" aria-controls="overlay"><i aria-hidden="true"></i></button>
    <div class="nav-r"><a class="nav-k" href="{p}novosti.html"{cur("novosti")}>Novosti</a><a class="nav-contact nav-k" href="{p}kontakt.html"{cur("kontakt")}>Kontakt</a></div>
  </div>
</header>

<div class="overlay" id="overlay" aria-hidden="true" role="dialog" aria-label="Izbornik">
  <div class="wrap ov-top">
    <a href="{logo_href}" class="logo ov-link"><img class="logo-mark" src="{p}img/original/znak.png" alt="" width="90" height="114">Odvjetnički ured Ninčević.</a>
    <button class="menu-btn close" id="closeBtn" aria-label="Zatvori izbornik"><i aria-hidden="true"></i></button>
    <div class="nav-r"><a class="nav-k ov-link" href="{p}novosti.html">Novosti</a><a class="nav-contact nav-k ov-link" href="{p}kontakt.html">Kontakt</a></div>
  </div>
  <div class="wrap ov-body">
    <div class="ov-side">
      <nav class="ov-pages" aria-label="Stranice">
{plinks}      </nav>
      <div class="ov-info ov-anim">
        <a href="tel:+38521481011">+385 21 481 011</a>
        <a href="mailto:ured.nincevic@gmail.com">ured.nincevic@gmail.com</a>
        <span>Trg Hrvatske bratske zajednice 3A, Split</span>
      </div>
      <div class="ov-lang ov-anim" aria-label="Jezik"><a href="#" lang="hr" hreflang="hr" aria-current="true">HR</a><span aria-hidden="true">/</span><a href="#" lang="en" hreflang="en">EN</a></div>
    </div>
    <div class="ov-main">
      <p class="ov-head ov-anim">Pravne usluge</p>
      <nav class="ov-services" aria-label="Pravne usluge">
{links}      </nav>
    </div>
  </div>
</div>

{banner}<main id="top">
'''

def cta_html(p):
    return f'''  <section data-bg="#3A2A21" data-dark class="cta" id="kontakt">
    <div class="wrap grid">
      <h2>Kontaktirajte <span class="serif">nas</span></h2>
      <div class="txt">
        <p>Kontaktirajte naš odvjetnički ured već danas i dopustite nam da budemo vaš pouzdani partner u pronalaženju pravih pravnih rješenja za vaš mir. Ovdje smo kako bismo zaštitili vaše interese i pružili stručno vodstvo za sve vaše pravne potrebe.</p>
        <a class="btn" href="{p}kontakt.html">Javite se</a>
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
    return (f'        <a class="news-item" href="{p}novosti/{slug}.html" data-tags="{" ".join(tags)}">'
            f'<span class="im"><img src="{p}img/original/{img}" alt="" loading="lazy"></span>'
            f'<span><span class="meta">{meta}</span><{tag_level}>{e(title)}</{tag_level}></span>'
            f'<span class="arr">{ARROW}</span></a>\n')

def news_section(items, p, kicker, title, all_href):
    cards = "".join(news_card(n, p) for n in items)
    return f'''  <section data-bg="#FFFFFF" class="s-news">
    <div class="wrap">
      <div class="head">
        <div><p class="kicker">{e(kicker)}</p><h2>{e(title)}</h2></div>
        <a class="more" href="{all_href}">Sve novosti {ARROW}</a>
      </div>
      <div class="news-grid">
{cards}      </div>
    </div>
  </section>

'''

def side_nav(p, current=None):
    cur = ' aria-current="page"'
    lis = "".join(
        f'          <li><a href="{p}usluge/{s}.html"{cur if s == current else ""}>{e(n)}</a></li>\n'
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
for slug, name, img in SERVICES:
    t = (ORIG / f"{slug}.html").read_text()
    t = patch_css(t)
    t = HEAD_RE.sub(lambda m: header_html("../", slug, "original-uljepsan.html#usluge"), t, count=1)
    t = t.replace('      <p class="kicker"><a href="../original-uljepsan.html#usluge">Pravne usluge</a></p>\n', "")
    t = t.replace("</style>", OVERLAY_CSS + "</style>", 1)
    i_ = t.rfind("</script>"); t = t[:i_] + TITLE_JS + t[i_:]
    t = re.sub(r"<h1>Odvjetnik za (.+?)</h1>", r'<h1>Odvjetnik za <span class="serif">\1</span></h1>', t, count=1)
    art = re.search(r"      <article class=\"content\">.*?</article>\n", t, re.S).group(0)
    aside_old = re.search(r"      <aside class=\"aside\">.*?</aside>\n", t, re.S).group(0)
    aside_new = ('      <aside class="aside">\n' + side_nav("../", slug) +
                 f'        <a class="btn" href="../kontakt.html?usluga={slug}">Obratite nam se</a>\n      </aside>\n')
    # slika usluge ide u stupac s tekstom, ne preko cijele širine
    m_img = re.search(r'\n  <div class="wrap s-img">(.*?)</div>\n', t, re.S)
    fig = f'        <figure class="c-img">{m_img.group(1)}</figure>\n'
    t = t.replace(m_img.group(0), "\n", 1)
    # bez oznaka "Ključne usluge"
    body = [b for b in WPC[slug] if not b.startswith('<p class="label"')]
    art_new = '      <article class="content">\n' + fig + "".join(f"        {b}\n" for b in body) + '      </article>\n'
    t = t.replace(art + aside_old, aside_new + art_new)
    assert aside_new in t, slug
    t = CTA_RE.sub(lambda m: cta_html("../"), t, count=1)
    (MOCK / "usluge" / f"{slug}.html").write_text(t)

# ---------------------------------------------------------------- zajednički dijelovi za nove stranice
base = (MOCK / "usluge" / "ugovori.html").read_text()
STYLE_HEAD = base[:base.index("</head>")]
SCRIPT = base[base.index("<script>"):]

def page(title, p, here, main, extra_css="", body_attr="", extra_js="", back="original-uljepsan.html"):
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
      <h1>Novosti</h1>
      <p class="lead">Pravne teme, praktični savjeti i obavijesti iz područja u kojima radimo.</p>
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
(MOCK / "novosti.html").write_text(page("Novosti – Odvjetnički ured Ninčević", "", "novosti", main))

# ---------------------------------------------------------------- 3) novosti/<slug>.html
(MOCK / "novosti").mkdir(exist_ok=True)
for n in NEWS:
    slug, d, tags, title, ex, body = n
    related = [m for m in NEWS if m is not n and set(m[2]) & set(tags)]
    related += [m for m in NEWS if m is not n and m not in related]
    tag_links = "".join(f'<li><a href="../usluge/{t}.html">{e(NAME[t])}</a></li>' for t in tags)
    paras = "".join(f"        <p>{e(x)}</p>\n" for x in body)
    main = f'''
  <section data-bg="#FFFFFF" class="s-hero a-hero">
    <div class="wrap a-col">
      <p class="kicker"><a href="../novosti.html">Novosti</a><span>{hrdate(d)}</span><span>{", ".join(e(NAME[x]) for x in tags)}</span></p>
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
      <h2>Još vijesti</h2>
      <div class="news-grid">
{"".join(news_card(m, "../") for m in related[:3])}      </div>
    </div>
  </section>

''' + cta_html("../")
    (MOCK / "novosti" / f"{slug}.html").write_text(page(f"{title} – Odvjetnički ured Ninčević", "../", None, main, back="novosti.html"))

# ---------------------------------------------------------------- 4) kontakt.html
opts = '<option value="" selected>Odaberite područje</option>' + "".join(
    f'<option value="{s}">{e(n)}</option>' for s, n, _ in SERVICES) + '<option value="ostalo">Nešto drugo</option>'
main = f'''
  <section data-bg="#FFFFFF" class="k-page" id="kontakt">
    <div class="wrap grid">
      <h1>Kontaktirajte <span class="serif">nas</span></h1>
      <div class="txt">
        <p>Kontaktirajte naš odvjetnički ured već danas i dopustite nam da budemo vaš pouzdani partner u pronalaženju pravih pravnih rješenja za vaš mir. Ovdje smo kako bismo zaštitili vaše interese i pružili stručno vodstvo za sve vaše pravne potrebe.</p>
      </div>
      <div class="k-panel k-form" id="kForm">
        <h2>Pošaljite <span class="serif">upit</span></h2>
        <p class="k-lead">Ukratko nam opišite o čemu se radi i ostavite kontakt na koji Vam se možemo javiti.</p>
        <form novalidate>
          <div class="field"><label for="f-ime">Ime i prezime</label><input id="f-ime" name="ime" autocomplete="name" required><span class="err-msg">Upišite ime i prezime.</span></div>
          <div class="field"><label for="f-mail">E-pošta</label><input id="f-mail" name="email" type="email" autocomplete="email" required><span class="err-msg">Upišite ispravnu adresu e-pošte.</span></div>
          <div class="field"><label for="f-tel">Telefon <span class="opt">(neobavezno)</span></label><input id="f-tel" name="telefon" type="tel" autocomplete="tel"></div>
          <div class="field"><label for="f-usl">Područje <span class="opt">(neobavezno)</span></label><select id="f-usl" name="usluga">{opts}</select></div>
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
  (()=>{const box=document.getElementById('kForm'),f=box.querySelector('form'),sel=f.usluga;
    const q=new URLSearchParams(location.search).get('usluga');if(q&&[...sel.options].some(o=>o.value===q))sel.value=q;
    const ok=el=>el.type==='checkbox'?el.checked:el.type==='email'?/^\S+@\S+\.\S+$/.test(el.value.trim()):!!el.value.trim();
    const mark=el=>{const w=el.closest('.field,.consent');w.classList.toggle('err',!ok(el));return ok(el)};
    f.querySelectorAll('[required]').forEach(el=>el.addEventListener(el.type==='checkbox'?'change':'input',()=>{if(el.closest('.err'))mark(el)}));
    f.addEventListener('submit',ev=>{ev.preventDefault();const bad=[...f.querySelectorAll('[required]')].filter(el=>!mark(el));
      if(bad.length){bad[0].focus();return}box.classList.add('sent');box.querySelector('.k-done').focus?.()});})();
"""
(MOCK / "kontakt.html").write_text(page("Kontakt – Odvjetnički ured Ninčević", "", "kontakt", main,
    extra_css=CONTACT_CSS, extra_js=FORM_JS))
home_p = MOCK / "original-uljepsan.html"
h = home_p.read_text()
h = re.sub(r"\n  /\* @izbornik \*/.*?/\* @kraj-izbornika \*/\n", "\n", h, flags=re.S)
h = h.replace("</style>", OVERLAY_CSS + "</style>", 1)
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
    ('<h2>Kontaktirajte nas</h2>', '<h2>Kontaktirajte <span class="serif">nas</span></h2>'),
]:
    h = h.replace(a_, b_)
h = h.replace('<a href="#top" class="logo">Odvjetnički ured Ninčević</a>', '<a href="#top" class="logo">Odvjetnički ured Ninčević.</a>')
h = re.sub(r'<a href="#top" class="logo[^"]*"[^>]*>.*?</a>', lambda m: '<a href="#top" class="logo">Odvjetnički ured Ninčević.</a>', h, count=1, flags=re.S)
h = re.sub(r'<header>.*?<main id="top">\n', lambda m: header_html("", home=True), h, count=1, flags=re.S)
h = h.replace('<b class="bold">Pravna rješenja</b> s osobnim pristupom</h1>', 'Pravna rješenja s osobnim pristupom</h1>')
h = h.replace('aria-label="Pravna rješenja s osobnim pristupom">Pravna rješenja s osobnim pristupom</h1>', 'aria-label="Pravna rješenja s osobnim pristupom"><span class="acc">Pravna rješenja</span> s osobnim pristupom</h1>')
if 'class="sp-mark"' not in h:
    h = h.replace('  <div class="wrap sp-main">\n', '  <div class="wrap sp-main">\n    <img class="sp-mark" src="img/original/znak.png" alt="" width="90" height="114">\n', 1)
home_p.write_text(h)
for f_ in [MOCK / "original-uljepsan.html", MOCK / "kontakt.html", MOCK / "novosti.html", *(MOCK / "usluge").glob("*.html"), *(MOCK / "novosti").glob("*.html")]:
    s_ = f_.read_text()
    s2_ = s_.replace('data-bg="#FFFFFF"', 'data-bg="#F3ECE3"').replace(SANS_OLD, FONT_COMM)
    if s2_ != s_:
        f_.write_text(s2_)
print("ok", len(NEWS), "novosti")
