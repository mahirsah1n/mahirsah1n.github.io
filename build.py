"""Builds the site: python3 build.py

Every essay is one file, posts/<slug>.md. It starts with "key: value" lines
(title, deck, date, kind, card, and optionally card_at, cover, cover_alt, note), then an empty line, then the text.
Pictures go into the folder <slug>/. "card" is the picture on the front page and at the top of the essay. "page: custom" means the page is made by hand
and is only listed on the front page.
"""
import datetime
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent
SITE = "https://mahirsah1n.github.io/"
NAME = "Mahir Şahin"
ABOUT = "I'm Mahir Şahin, a second-year computer science student in Kraków. I build software, and I write about philosophy and AI safety."
PROJECTS = [
    dict(id="ask-nietzsche", title="Ask Nietzsche", card="img/ask-nietzsche.webp", card_at="50% 0%",
         text="A chatbot that answers as Nietzsche, working from fourteen texts, and shows the passages behind each answer. My first essay is about what I found inside it.",
         meta="Python, React", link=("Code on GitHub", "https://github.com/mahirsah1n/NIETZSCHE_CHATBOT")),
    dict(id="staff-system", title="Staff management system", card="img/staff.webp", card_at="50% 0%",
         text="A Django application that keeps a company's staff records in one place. I designed it, built it and look after it.",
         meta="Python, Django. The code is private.", link=None),
    dict(id="acl-rehab-tracker", title="ACL Rehab Tracker", card="img/acl-knee.webp", card_at="50% 0%",
         text="I tore my ACL and wanted my exercises, food and pain levels in one place, so I wrote a command line tool for it. It was my final project for Harvard's CS50P, written without AI.",
         meta="Python", link=("Code on GitHub", "https://github.com/mahirsah1n/ACL_REHAB_TRACKER")),
    dict(id="ceneoflask", title="CeneoFlask", card="img/ceneoflask.webp", card_at="50% 0%",
         text="A web application that collects the reviews of a product from Ceneo.pl, a Polish price comparison site, and turns them into tables and charts.",
         meta="Python, Flask", link=("Code on GitHub", "https://github.com/mahirsah1n/CeneoFlask")),
]
LINKS = [("GitHub", "https://github.com/mahirsah1n"), ("X", "https://x.com/mahirsah1n"),
         ("LinkedIn", "https://www.linkedin.com/in/mahirsah1n")]
FONTS = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gloock&family=Hanken+Grotesk:wght@400..600&family=Source+Serif+4:ital,opsz,wght@0,8..60,400..700;1,8..60,400..700&display=swap">"""


def esc(s):
    return html.escape(s, quote=True)


def inline(s):
    codes = []

    def keep(m):
        codes.append(f"<code>{esc(m.group(1))}</code>")
        return f"\0{len(codes) - 1}\0"

    s = esc(re.sub(r"`([^`]+)`", keep, s))
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', s)
    # Emphasis must not touch link addresses, so tags are skipped.
    parts = re.split(r"(<[^>]+>)", s)
    text = "\1".join(parts[::2])
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    pieces = text.split("\1")
    s = "".join(p + (parts[2 * i + 1] if 2 * i + 1 < len(parts) else "") for i, p in enumerate(pieces))
    return re.sub(r"\0(\d+)\0", lambda m: codes[int(m.group(1))], s)


def body(text):
    out = []
    for chunk in re.split(r"(```.*?```)", text, flags=re.S):
        if chunk.startswith("```"):
            code = chunk[3:-3].split("\n", 1)[-1].rstrip()
            out.append(f"<pre><code>{esc(code)}</code></pre>")
            continue
        for b in re.split(r"\n\s*\n", chunk):
            b = b.strip()
            if not b:
                continue
            lines = b.split("\n")
            picture = re.fullmatch(r"!\[([^\]]*)\]\((\S+?)(?:\s+\"(.*)\")?\)", b)
            heading = re.fullmatch(r"(##|###) (.+)", b)
            if picture:
                alt, src, cap = picture.groups()
                caption = f"<figcaption>{inline(cap)}</figcaption>" if cap else ""
                out.append(f'<figure><img src="{esc(src)}" alt="{esc(alt)}">{caption}</figure>')
            elif heading:
                tag = f"h{len(heading.group(1))}"
                out.append(f"<{tag}>{inline(heading.group(2))}</{tag}>")
            elif all(l.startswith(">") for l in lines):
                inner = "\n".join(l[1:].strip() for l in lines)
                out.append("<blockquote>" + "".join(f"<p>{inline(' '.join(p.split()))}</p>" for p in inner.split("\n\n")) + "</blockquote>")
            elif all(l.startswith("- ") for l in lines):
                out.append("<ul>" + "".join(f"<li>{inline(l[2:])}</li>" for l in lines) + "</ul>")
            elif all(re.match(r"\d+\. ", l) for l in lines):
                out.append("<ol>" + "".join(f"<li>{inline(l.split('. ', 1)[1])}</li>" for l in lines) + "</ol>")
            else:
                out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(out)


def read(path):
    head, _, text = path.read_text(encoding="utf-8").strip().partition("\n\n")
    post = {k.strip(): v.strip() for k, v in (l.split(":", 1) for l in head.split("\n"))}
    missing = [k for k in ("title", "deck", "date", "kind", "card") if not post.get(k)]
    if missing:
        sys.exit(f"{path.name}: missing {', '.join(missing)}")
    post["day"] = datetime.date.fromisoformat(post["date"])
    post.update(slug=path.stem, text=text)
    if post.get("cover") and not (ROOT / path.stem / post["cover"]).exists():
        sys.exit(f"{path.name}: no picture at {path.stem}/{post['cover']}")
    return post


def when(d):
    return f'<time datetime="{d}">{d.day} {d:%B %Y}</time>'


def page(title, deck, url, content, image="", image_alt="", kind="article"):
    card = f'''<meta property="og:image" content="{esc(image)}">
<meta property="og:image:alt" content="{esc(image_alt)}">
''' if image else ""
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(deck)}">
<meta name="author" content="{NAME}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{kind}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(deck)}">
<meta property="og:url" content="{url}">
{card}<meta name="twitter:card" content="{'summary_large_image' if image else 'summary'}">
{FONTS}
<link rel="stylesheet" href="/site.css">
</head>
<body>
{content}
</body>
</html>
'''


def top():
    return f'<header class="top"><a class="me" href="/">{NAME}</a><nav aria-label="Site"><a href="/#writing">Writing</a><a href="/#projects">Projects</a><a href="/cv.pdf">CV</a></nav></header>'


def links():
    return "".join(f'<a href="{u}">{n}</a>' for n, u in LINKS)


def end():
    return f'<footer class="end"><p>{NAME}</p><nav aria-label="Elsewhere">{links()}</nav></footer>'


def card(href, image, at, kind, title, is_page):
    flag = ' data-page="1"' if is_page else ""
    return (f'<li><a class="card" href="{href}"{flag}><img src="/{esc(image)}" alt="" style="object-position: {esc(at)}">'
            f"<span>{esc(kind)}<b>{esc(title)}</b></span></a></li>")


def home(posts):
    essays = [card(f"/{p['slug']}/", f"{p['slug']}/{p['card']}", p.get("card_at", "50% 50%"), p["kind"], p["title"], True) for p in posts]
    works = [card(f"#{p['id']}", p["card"], p["card_at"], p["meta"].split(".")[0], p["title"], False) for p in PROJECTS]
    writing = "".join(f'''<a class="item" href="/{p["slug"]}/"><h3>{esc(p["title"])}</h3><p>{inline(p["deck"])}</p><p class="meta">{esc(p["kind"])}, {when(p["day"])}</p></a>''' for p in posts)
    projects = "".join(f'''<div class="item" id="{p["id"]}"><h3>{esc(p["title"])}</h3><p>{esc(p["text"])}</p><p class="meta">{esc(p["meta"])}{f'. <a href="{p["link"][1]}">{p["link"][0]}</a>' if p["link"] else ""}</p></div>''' for p in PROJECTS)
    shelf = lambda name, row: f'''<section class="shelf" aria-label="{name}"><div class="shelf-top"><h2>{name}</h2><div class="move" hidden><button type="button" aria-label="Previous">{arrow.format("M11.5 3.5 6 9l5.5 5.5")}</button><button type="button" aria-label="Next">{arrow.format("M6.5 3.5 12 9l-5.5 5.5")}</button></div></div><ul class="cards">{"".join(row)}</ul></section>'''
    arrow = '<svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="{}"/></svg>'
    return f'''<main>
<section class="hero">
{top()}
<div class="scene">
<div class="layer back"><img src="/img/hall.webp" width="2800" height="2100" alt=""></div>
<div class="veil"></div>
<h1><span>Do not </span><span>mistake me </span><span>for someone </span><span>else.</span></h1>
<div class="layer front"><img src="/img/me.webp" width="2800" height="2100" alt="Mahir Şahin with folded arms, looking to the side, in a bright hall with a glass roof."></div>
</div>
<div class="intro"><p class="from">Nietzsche, <cite>Ecce Homo</cite></p><p class="who">{ABOUT}</p><nav class="links" aria-label="Elsewhere">{links()}</nav></div>
<div class="shelves">{shelf("Projects", works)}{shelf("Writing", essays)}</div>
</section>
<section class="block" id="writing"><h2>Writing</h2><div>{writing}</div></section>
<section class="block" id="projects"><h2>Projects</h2><div>{projects}</div></section>
</main>
{end()}
<script src="/home.js"></script>'''


def main():
    posts = sorted((read(p) for p in (ROOT / "posts").glob("*.md")), key=lambda p: p["day"], reverse=True)
    for p in posts:
        if p.get("page") == "custom":
            continue
        url = f"{SITE}{p['slug']}/"
        cover, alt = p.get("cover", ""), p.get("cover_alt", "")
        note = f" {inline(p['note'])}" if p.get("note") else ""
        content = f'''{top()}
<main><article>
<header class="essay-top"><h1>{esc(p["title"])}</h1><p class="deck">{inline(p["deck"])}</p><p class="by">By <b>{NAME}</b>, {when(p["day"])}.{note}</p></header>
<figure class="lead"><img src="{esc(p["card"])}" alt="{esc(p.get("card_alt", ""))}" style="width: 100%; view-transition-name: lead"></figure>
<div class="body">
{body(p["text"])}
<p class="signed-by">{NAME}</p>
</div>
</article></main>
{end()}'''
        folder = ROOT / p["slug"]
        folder.mkdir(exist_ok=True)
        (folder / "index.html").write_text(page(p["title"], p["deck"], url, content, url + cover if cover else "", alt), encoding="utf-8")
    (ROOT / "index.html").write_text(page(NAME, ABOUT, SITE, home(posts), kind="website"), encoding="utf-8")
    print(f"{len(posts)} essay(s) built")


main()
