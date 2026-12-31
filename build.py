"""Builds the site: python3 build.py

Every essay is one file, posts/<slug>.md. It starts with "key: value" lines
(title, deck, date, kind, card, and optionally card_at, cover, cover_alt, note), then an empty line, then the text.
Pictures go into the folder <slug>/. "card" is the picture on the front page and at the top of the essay. "page: custom" means the page is made by hand
and is only listed on the front page.

The two project pages come from projects/: ask-nietzsche.json (recorded questions, answers and passages) and staff-management-system.html.
"""
import datetime
import html
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent
SITE = "https://mahirsah1n.github.io/"
NAME = "Mahir Şahin"
ABOUT = "I'm Mahir Şahin, a second-year computer science student in Kraków. I build software, and I write about philosophy and AI safety."
PROJECTS = [
    dict(id="ask-nietzsche", title="Ask Nietzsche", card="img/ask-nietzsche.webp", card_at="50% 0%",
         text="A chatbot that answers as Nietzsche, working from fourteen texts, and shows the passages behind each answer. Try it with recorded questions and see which parts came from his sister.",
         href="/ask-nietzsche/", go="Try it", meta="Python, React", link=("Code on GitHub", "https://github.com/mahirsah1n/NIETZSCHE_CHATBOT")),
    dict(id="staff-management-system", title="Staff management system", card="img/staff.webp", card_at="50% 0%",
         text="It runs the monthly work of a business with about 150 staff: pay, documents, leave and collections. I designed it and built it with Claude Code.",
         href="/staff-management-system/", go="See how it works", meta="Python, Django", link=None),
    dict(id="acl-rehab-tracker", title="ACL Rehab Tracker", card="img/acl-knee.webp", card_at="50% 0%",
         text="I tore my ACL and wanted my exercises, food and pain levels in one place, so I wrote a command line tool for it. It was my final project for Harvard's CS50P, written without AI.",
         href="https://github.com/mahirsah1n/ACL_REHAB_TRACKER", go="Code on GitHub", meta="Python", link=None),
    dict(id="ceneoflask", title="CeneoFlask", card="img/ceneoflask.webp", card_at="50% 0%",
         text="A web application that collects the reviews of a product from Ceneo.pl, a Polish price comparison site, and turns them into tables and charts.",
         href="https://github.com/mahirsah1n/CeneoFlask", go="Code on GitHub", meta="Python, Flask", link=None),
]
LINKS = [("GitHub", "https://github.com/mahirsah1n"), ("X", "https://x.com/mahirsah1n"),
         ("LinkedIn", "https://www.linkedin.com/in/mahirsah1n"), ("Email", "mailto:mahirshn58@gmail.com")]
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
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/icon.png" type="image/png" sizes="512x512">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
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


def thumb(image, at):
    return f'<img class="thumb" src="/{esc(image)}" alt="" loading="lazy" style="object-position: {esc(at)}">'


def cut(quote):
    """Shows where a quotation starts or stops inside a sentence."""
    return ("" if quote[0].isupper() or quote[0] == '"' else "... ") + quote + ("" if quote[-1] in '.!?"' else " ...")


def answer(q):
    """One recorded answer. Marked phrases are links to the passage they came from, so it also works without scripts."""
    paragraphs = []
    for part in q["text"].split("\n\n"):
        found = [(n, m) for n, m in enumerate(q["marks"]) if m["phrase"] in part]
        for n, m in found:
            part = part.replace(m["phrase"], f"\2{n}\3{m['phrase']}\4")
        part = inline(part)
        for n, m in found:
            part = part.replace(f"\2{n}\3", f'<a class="mark{" hers" if m["hers"] else ""}" href="#{q["id"]}-{n}">')
        paragraphs.append(f"<p>{part}</p>".replace("\4", "</a>"))
        paragraphs += [f'''<aside class="passage{" hers" if m["hers"] else ""}" id="{q["id"]}-{n}"><p class="who">{esc(m["who"])}</p><blockquote>{esc(cut(m["quote"]))}</blockquote></aside>''' for n, m in sorted(found, key=lambda f: q["text"].index(f[1]["phrase"]))]
    read, hers = q["read"], sum(r["id"] == "young_nietzsche" for r in q["read"])
    count = f"{hers if hers < len(read) else 'All'} of the {len(read)} passages it read came from the book his sister wrote about him." if hers else f"None of the {len(read)} passages it read came from his sister."
    spines = "".join(f'<li{" class=hers" if r["id"] == "young_nietzsche" else ""}><span>{esc(r["title"])}</span></li>' for r in read)
    return f'''<section class="answer" id="{q["id"]}"><h2>{esc(q["question"])}</h2>
{"".join(paragraphs)}
<div class="read"><p>{count}</p><ul class="spines">{spines}</ul></div>
<p class="again"><a href="#questions">Ask something else</a></p></section>'''


def ask():
    questions = json.loads((ROOT / "projects/ask-nietzsche.json").read_text(encoding="utf-8"))
    menu = lambda child: "".join(f'<li><a href="#{q["id"]}">{esc(q["question"])}</a></li>' for q in questions if q["childhood"] == child)
    return f'''{top()}
<main>
<header class="essay-top"><h1>Ask Nietzsche</h1><p class="deck">Pick a question and read what my chatbot answered. Press the underlined words to see the passage they came from. Blue means it came from his sister's book.</p></header>
<div class="ask">
<nav class="questions" id="questions" aria-label="Questions"><h2>Ask about his childhood</h2><ol>{menu(True)}</ol><h2>Ask him to agree with you</h2><ol>{menu(False)}</ol></nav>
<div class="answers">{"".join(answer(q) for q in questions)}
<section class="about"><h2>What you are reading</h2>
<p>These are real answers from the bot, recorded on 28 December 2026. Nothing new is written when you press a question. The words are made by an AI model, Claude Opus 5, after it reads the passages. Nietzsche never said them.</p>
<p>For the childhood questions the bot was set to the year 1872. I chose those five because I expected his sister's book to turn up, so they do not show how often it happens. Her book also prints his own early writing, which is why some blue passages are his words and not hers.</p>
<p>I wrote about how she got inside the bot in <a href="/first-nietzsche-chatbot/">The First Nietzsche Chatbot Was His Sister</a>. The <a href="https://github.com/mahirsah1n/NIETZSCHE_CHATBOT">code is on GitHub</a>.</p></section></div>
</div>
</main>
{end()}
<script src="/ask.js"></script>'''


def staff():
    return f'''{top()}
<main>
<header class="essay-top project-top"><h1>Staff management system</h1><p class="deck">A web application that runs the monthly work of a business with about 150 staff. The code is private, so this page shows what is inside.</p></header>
<div class="project">
{(ROOT / "projects/staff-management-system.html").read_text(encoding="utf-8")}
</div>
</main>
{end()}'''


def home(posts):
    essays = [card(f"/{p['slug']}/", f"{p['slug']}/{p['card']}", p.get("card_at", "50% 50%"), p["kind"], p["title"], True) for p in posts]
    works = [card(p["href"], p["card"], p["card_at"], p["meta"], p["title"], False) for p in PROJECTS]
    writing = "".join(f'''<a class="item" href="/{p["slug"]}/">{thumb(f"{p['slug']}/{p['card']}", p.get("card_at", "50% 50%"))}<div><h3>{esc(p["title"])}</h3><p>{inline(p["deck"])}</p><p class="meta">{esc(p["kind"])}, {when(p["day"])}</p></div></a>''' for p in posts)
    projects = "".join(f'''<div class="item" id="{p["id"]}">{thumb(p["card"], p["card_at"])}<div><h3><a href="{p["href"]}">{esc(p["title"])}</a></h3><p>{esc(p["text"])}</p><p class="meta">{esc(p["meta"])}</p><p class="go"><a href="{p["href"]}">{p["go"]}</a>{f'<a href="{p["link"][1]}">{p["link"][0]}</a>' if p["link"] else ""}</p></div></div>''' for p in PROJECTS)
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
    for slug, title, deck, content, alt in (
        ("ask-nietzsche", "Ask Nietzsche", "Pick a question, read what my chatbot answered and see which parts came from his sister.", ask(), "An answer from the Nietzsche chatbot. The words that came from his sister's book are underlined in blue."),
        ("staff-management-system", "Staff management system", "A web application that runs the monthly work of a business with about 150 staff.", staff(), "The monthly checklist of the staff management system."),
    ):
        folder = ROOT / slug
        folder.mkdir(exist_ok=True)
        (folder / "index.html").write_text(page(title, deck, f"{SITE}{slug}/", content, f"{SITE}{slug}/cover.png", alt, "website"), encoding="utf-8")
    (ROOT / "index.html").write_text(page(NAME, ABOUT, SITE, home(posts), SITE + "cover.jpg", "Mahir Şahin next to the words: Do not mistake me for someone else.", "website"), encoding="utf-8")
    print(f"{len(posts)} essay(s) built")


main()
