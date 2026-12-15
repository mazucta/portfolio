#!/usr/bin/env python3
"""Build site/index.html, site/en/, site/et/ from template.html + strings.py.

  python3 build.py            # build
Self-checks run on every build: same keys in every language, no {{placeholder}} left.
"""
import html, json, os, re, time
from strings import LANGS

BASE = os.environ.get("BASE_URL", "https://portfolio-3qug.onrender.com").rstrip("/")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "site")
PATHS = {"ru": "/", "en": "/en/", "et": "/et/"}
LOCALE = {"ru": "ru_RU", "en": "en_US", "et": "et_EE"}
NAMES = {"ru": "RU", "en": "EN", "et": "ET"}

# Hero graph: projects (filled) and the services they really talk to.
NODES = {  # id: (x, y, label, kind); {key} labels come from strings
    "p1": (210, 150, "{p1_name}", "p"), "p2": (140, 300, "{p2_name}", "p"),
    "p3": (520, 140, "{p3_name}", "p"), "p4": (600, 305, "{p4_name}", "p"),
    "p5": (400, 230, "{p5_name}", "p"), "p6": (330, 345, "{p6_name}", "p"),
    "tg": (370, 50, "Telegram", "s"), "cal": (120, 50, "Google Calendar", "s"),
    "web": (55, 195, "{n_sites}", "s"), "ig": (70, 425, "Instagram", "s"),
    "gem": (205, 445, "Gemini", "s"), "pl": (440, 445, "Google Places", "s"),
    "mail": (575, 435, "SMTP/IMAP", "s"), "cl": (705, 405, "Claude", "s"),
    "pg": (665, 50, "Postgres", "s"), "pb": (705, 165, "postback", "s"),
    "doc": (700, 232, ".docx/.pdf", "s"),
}
EDGES = [("p1", "tg"), ("p1", "cal"), ("p1", "web"), ("p2", "ig"), ("p2", "gem"), ("p2", "p1"),
         ("p3", "tg"), ("p3", "pg"), ("p3", "pb"), ("p4", "cl"), ("p4", "doc"),
         ("p5", "pl"), ("p5", "cl"), ("p5", "mail"), ("p5", "tg"),
         ("p6", "p1"), ("p6", "p2"), ("p6", "p5"), ("p6", "p3")]
PACKETS = {0: 0, 5: 1.1, 6: 2.0, 9: .6, 11: 1.6, 13: 2.6, 4: 2.9, 1: 1.9, 15: .9, 17: 2.3, 18: 1.4}  # edge index -> begin offset


def graph(t):
    out = []
    for i, (a, b) in enumerate(EDGES):
        (x1, y1, *_), (x2, y2, *_) = NODES[a], NODES[b]
        mx, my, dx, dy = (x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1
        cx, cy = mx - dy * .12, my + dx * .12
        out.append(f'<path id="e{i}" class="e e-{a} e-{b}" d="M{x1} {y1} Q{cx:.0f} {cy:.0f} {x2} {y2}"/>')
    for i, d in PACKETS.items():
        out.append(f'<circle class="pk" r="3.2"><animateMotion dur="3.4s" begin="-{d}s" repeatCount="indefinite"><mpath href="#e{i}"/></animateMotion></circle>')
    for k, (x, y, label, kind) in NODES.items():
        label = html.escape(re.sub(r"\{(\w+)\}", lambda m: t[m[1]], label))
        w = len(label) * 7.6 + 26
        out.append(f'<g class="n n-{kind} n-{k}"><rect x="{x - w / 2:.0f}" y="{y - 14}" width="{w:.0f}" height="28" rx="14"/>'
                   f'<text x="{x}" y="{y + 4.5}" text-anchor="middle">{label}</text></g>')
    return (f'<svg viewBox="0 0 760 480" role="img" aria-label="{html.escape(t["graph_label"])}">'
            + "".join(out) + "</svg>")


def page(lang, t, tpl, ver):
    url = BASE + PATHS[lang]
    hreflang = "\n".join(f'<link rel="alternate" hreflang="{l}" href="{BASE + p}">' for l, p in PATHS.items())
    hreflang += f'\n<link rel="alternate" hreflang="x-default" href="{BASE}/">'
    langlinks = "".join(
        f'<li><a href="{p}" hreflang="{l}" lang="{l}"' + (' aria-current="page"' if l == lang else "") + f'>{NAMES[l]}</a></li>'
        for l, p in PATHS.items())
    jsonld = json.dumps({
        "@context": "https://schema.org", "@type": "ProfilePage", "inLanguage": lang, "url": url,
        "name": t["meta_title"], "description": t["meta_desc"],
        "mainEntity": {"@type": "Person", "name": "mazucta", "url": url,
                       "sameAs": ["https://github.com/mazucta"],
                       "knowsAbout": ["Telegram bots", "Google Calendar API", "LLM integration", "FastAPI", "Node.js"]},
        "hasPart": [{"@type": "SoftwareSourceCode", "name": n, "codeRepository": r}
                    for n, r in [("Booking Hub", "https://github.com/mazucta/Telegram-sign-up-bot"),
                                 ("uurimistöö", "https://github.com/mazucta/uurimistoo")]],
    }, ensure_ascii=False).replace("</", "<\\/")
    vals = dict(t, lang=lang, url=url, hreflang=hreflang, langlinks=langlinks, jsonld=jsonld,
                og_locale=LOCALE[lang], home=PATHS[lang], ver=ver, graph=graph(t))
    attr = {"meta_title", "meta_desc"}  # go into attributes / <title>: escape
    out = re.sub(r"\{\{(\w+)\}\}", lambda m: html.escape(vals[m[1]]) if m[1] in attr else vals[m[1]], tpl)
    assert "{{" not in out, f"unfilled placeholder in {lang}"
    return out


def main():
    keys = set(LANGS["ru"])
    for l, t in LANGS.items():
        assert set(t) == keys, f"{l}: missing {keys - set(t)}, extra {set(t) - keys}"
    tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    ver = str(int(time.time()))
    for lang, t in LANGS.items():
        d = os.path.join(OUT, PATHS[lang].strip("/"))
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page(lang, t, tpl, ver))
    urls = "".join(f"<url><loc>{BASE + p}</loc>" + "".join(
        f'<xhtml:link rel="alternate" hreflang="{l}" href="{BASE + q}"/>' for l, q in PATHS.items()) + "</url>"
        for p in PATHS.values())
    open(os.path.join(OUT, "sitemap.xml"), "w").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        f'xmlns:xhtml="http://www.w3.org/1999/xhtml">{urls}</urlset>\n')
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    print("built", ", ".join(PATHS.values()), "base", BASE)


if __name__ == "__main__":
    main()
