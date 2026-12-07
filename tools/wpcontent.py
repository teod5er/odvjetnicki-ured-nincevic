#!/usr/bin/env python3
# Izvlači sadržaj stranica usluga s lokalnog WordPressa (Divi) uz zadržano oblikovanje:
# odlomci, naslovi, liste, <strong>/<em> i poveznice (preusmjerene na mockup stranice).
import json, re, sys
from html.parser import HTMLParser
from html import escape
from pathlib import Path

WP = Path(sys.argv[1])          # mapa s preuzetim WP stranicama
OUT = Path(sys.argv[2])         # json izlaz

PAGES = {  # mockup slug -> datoteka
    "ugovori": "ugovore.html", "nekretnine": "nekretnine.html", "naknada-stete": "naknadu-stete.html",
    "nasljedno-pravo": "nasljedno-pravo.html", "poslovno-pravno-savjetovanje": "pps.html",
    "radno-pravo": "radno-pravo.html", "brak": "brak.html", "prekrsaj": "prekrsaje.html", "ovrha": "ovrhe.html",
}
LINKS = {  # WP putanja -> mockup (relativno iz usluge/)
    "ugovor": "ugovori.html", "odvjetnik-za-ugovore": "ugovori.html",
    "nekretnine": "nekretnine.html", "odvjetnik-za-nekretnine": "nekretnine.html",
    "naknada-stete": "naknada-stete.html", "odvjetnik-za-naknadu-stete": "naknada-stete.html",
    "nasljedno-pravo": "nasljedno-pravo.html", "odvjetnik-za-nasljedno-pravo": "nasljedno-pravo.html",
    "poslovno-pravno-savjetovanje": "poslovno-pravno-savjetovanje.html",
    "radno-pravo": "radno-pravo.html", "odvjetnik-za-radno-pravo": "radno-pravo.html",
    "brak": "brak.html", "odvjetnik-za-brak": "brak.html",
    "prekrsaj": "prekrsaj.html", "odvjetnik-za-prekrsaje": "prekrsaj.html",
    "ovrha": "ovrha.html", "odvjetnik-za-ovrhe": "ovrha.html",
    "kontakt": "../kontakt.html",
    "odvjetnik-za-ugovore-sastavljanje-i-pregled-ugovora": "ugovori.html",
}
VOID = {"br", "img", "hr", "input", "meta", "link", "source", "wbr"}

class Node:
    def __init__(s, tag, attrs, parent):
        s.tag, s.attrs, s.parent, s.kids = tag, dict(attrs), parent, []
    def cls(s): return s.attrs.get("class") or ""

class P(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True)
        s.root = Node("root", [], None); s.cur = s.root
    def handle_starttag(s, tag, attrs):
        n = Node(tag, attrs, s.cur); s.cur.kids.append(n)
        if tag not in VOID: s.cur = n
    def handle_endtag(s, tag):
        c = s.cur
        while c is not None and c.tag != tag: c = c.parent
        if c is not None and c.parent is not None: s.cur = c.parent
    def handle_data(s, d): s.cur.kids.append(d)

def walk(n):
    yield n
    for k in n.kids:
        if isinstance(k, Node): yield from walk(k)

def text(n):
    return "".join(k if isinstance(k, str) else text(k) for k in n.kids)

unknown = set()
def link(href):
    m = re.match(r"https?://localhost:8080/(?:hr/)?([^/?#]+)/?", href or "")
    if not m: return href or "#"
    slug = m.group(1)
    if slug in LINKS: return LINKS[slug]
    unknown.add(href); return "#"

def inline(n):
    out = []
    for k in n.kids:
        if isinstance(k, str): out.append(escape(k, quote=False)); continue
        t = k.tag
        if t in ("strong", "b"): out.append(f"<strong>{inline(k)}</strong>")
        elif t in ("em", "i"): out.append(f"<em>{inline(k)}</em>")
        elif t == "a":
            h = link(k.attrs.get("href"))
            ext = ' target="_blank" rel="noopener"' if h.startswith("http") else ""
            out.append(f'<a href="{escape(h)}"{ext}>{inline(k)}</a>')
        elif t == "br": out.append("<br>")
        else: out.append(inline(k))
    return re.sub(r"\s+", " ", "".join(out))

def blocks(n, out):
    for k in n.kids:
        if not isinstance(k, Node): continue
        t = k.tag
        if t == "p":
            h = inline(k).strip()
            if not h or h == "&nbsp;": continue
            # odlomak s prijelomima i kvačicama (✔) -> oznaka + lista
            parts = [x.strip() for x in re.split(r"<br>", h)]
            if len(parts) > 1 and sum(1 for x in parts[1:] if x.startswith("✔")) >= 2:
                head = parts[0]; items = [re.sub(r"^✔\s*", "", x) for x in parts[1:] if x]
                hp = re.sub(r"<[^>]+>", "", head).strip()
                if hp: out.append(f'<p class="label">{head}</p>' if re.fullmatch(r"Ključn\w+ uslug\w*:?", hp) else f"<p>{head}</p>")
                out.append("<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>")
                continue
            plain = re.sub(r"<[^>]+>", "", h).strip()
            if re.fullmatch(r"Ključn\w+ uslug\w*:?", plain): out.append(f'<p class="label">{h}</p>')
            else: out.append(f"<p>{h}</p>")
        elif t in ("ul", "ol"):
            lis = "".join(f"<li>{inline(li).strip()}</li>" for li in k.kids if isinstance(li, Node) and li.tag == "li")
            out.append(f"<{t}>{lis}</{t}>")
        elif re.fullmatch(r"h[1-6]", t):
            lvl = "h2" if t in ("h1", "h2") else "h3"
            out.append(f"<{lvl}>{inline(k).strip()}</{lvl}>")
        else:
            blocks(k, out)

result = {}
for slug, fn in PAGES.items():
    p = P(); p.feed((WP / fn).read_text())
    area = next(n for n in walk(p.root) if n.attrs.get("id") == "et-main-area")
    out, seen = [], set()
    h2_skipped = False
    for n in walk(area):
        c = n.cls()
        if "et_pb_text_inner" in c:
            # samo tekstualni moduli s odlomcima (ne gumbi/hero)
            tmp = []; blocks(n, tmp)
            if not any(b.startswith(("<p", "<ul", "<ol")) for b in tmp): continue
            if any("All Rights Reserved" in b for b in tmp): continue
            # prvi h2 je podnaslov (već je u heroju)
            if not h2_skipped and tmp and tmp[0].startswith("<h2"):
                tmp = tmp[1:]; h2_skipped = True
            out += tmp
        elif "et_pb_toggle " in c + " " and "et_pb_module" in c:
            title = next((x for x in walk(n) if "et_pb_toggle_title" in x.cls()), None)
            body = next((x for x in walk(n) if "et_pb_toggle_content" in x.cls()), None)
            if not title or not body: continue
            tmp = []; blocks(body, tmp)
            key = (text(title).strip(), "".join(tmp))
            if key in seen: continue          # izvorna stranica ima ponovljene stavke
            seen.add(key)
            out.append(f"<h3>{inline(title).strip()}</h3>"); out += tmp
    # tekstualni moduli unutar toggleova bi se dvaput pojavili – toggle sadržaj nema et_pb_text_inner, pa nema duplikata
    result[slug] = out

OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1))
print("ok", {k: len(v) for k, v in result.items()})
if unknown: print("nepoznate poveznice:", *sorted(unknown), sep="\n  ")
