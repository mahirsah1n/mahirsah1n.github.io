"""Builds the site: python3 build.py

Every essay is one file, posts/<slug>.md. It starts with "key: value" lines
(title, deck, date, and optionally cover, cover_alt, note), then an empty line, then the text.
Pictures go into the folder <slug>/. "page: custom" means the page is made by hand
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
ABOUT = "I study computer science in Kraków. I build things, and I write about what I find inside them."
LINKS = [("GitHub", "https://github.com/mahirsah1n"), ("X", "https://x.com/mahirsah1n"),
         ("LinkedIn", "https://www.linkedin.com/in/mahirsah1n")]
FONTS = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=League+Gothic&family=STIX+Two+Text:ital,wght@0,400..700;1,400..700&display=swap">"""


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
    missing = [k for k in ("title", "deck", "date") if not post.get(k)]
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


def main():
    posts = sorted((read(p) for p in (ROOT / "posts").glob("*.md")), key=lambda p: p["day"], reverse=True)
    entries = []
    for i, p in enumerate(posts):
        url = f"{SITE}{p['slug']}/"
        cover, alt = p.get("cover", ""), p.get("cover_alt", "")
        if p.get("page") != "custom":
            note = f"<p>{inline(p['note'])}</p>" if p.get("note") else ""
            content = f'''<main class="post">
<nav class="home"><a href="/">All writing</a></nav>
<article>
<header><h1>{esc(p["title"])}</h1><p class="deck">{inline(p["deck"])}</p>{note}{when(p["day"])}</header>
{body(p["text"])}
<p class="signed-by">{NAME}</p>
</article>
</main>'''
            folder = ROOT / p["slug"]
            folder.mkdir(exist_ok=True)
            (folder / "index.html").write_text(page(p["title"], p["deck"], url, content, url + cover if cover else "", alt), encoding="utf-8")
        picture = f'<img src="/{p["slug"]}/{esc(cover)}" alt="{esc(alt)}">' if cover and i == 0 else ""
        entries.append(f'<article class="entry"><a href="/{p["slug"]}/">{picture}<h2>{esc(p["title"])}</h2><p>{inline(p["deck"])}</p>{when(p["day"])}</a></article>')
    links = "".join(f'<a href="{u}">{n}</a>' for n, u in LINKS)
    content = f'''<main class="index">
<h1>{NAME}</h1>
<p class="about">{ABOUT}</p>
<nav class="links" aria-label="Elsewhere">{links}</nav>
{chr(10).join(entries)}
</main>'''
    (ROOT / "index.html").write_text(page(NAME, ABOUT, SITE, content, kind="website"), encoding="utf-8")
    print(f"{len(posts)} essay(s) built")


main()
