#!/usr/bin/env python3
"""Build the blog from Markdown posts.

    .venv/bin/python build.py            # build published posts
    .venv/bin/python build.py --drafts   # also build drafts, for local preview only

Posts live in posts/ as  YYYY-MM-DD-some-slug.md  and start with front matter:

    ---
    title: My post title
    description: One sentence shown in the post list and in search results.
    draft: true        # optional; drafts are skipped unless --drafts is given
    ---

Math: write LaTeX between $...$ (inline) or $$...$$ (display); it is rendered with KaTeX.

Writes: blog/<slug>/index.html, blog/index.html, feed.xml, sitemap.xml, and the
"Blog" block in index.html (between the BLOG:START / BLOG:END markers).
"""
import datetime as dt
import html
import re
import shutil
import sys
from pathlib import Path

import markdown

SITE = "https://ziermensch.github.io"
AUTHOR = "Zier Mensch"
ROOT = Path(__file__).resolve().parent
POSTS = ROOT / "posts"
BLOG = ROOT / "blog"
KATEX = "https://cdn.jsdelivr.net/npm/katex@0.16.11/dist"
HOME_LIMIT = 3

esc = html.escape


# ---------- parsing ----------

def parse_post(path):
    m = re.match(r"(\d{4}-\d{2}-\d{2})-(.+)\.md$", path.name)
    if not m:
        sys.exit(f"Bad post filename (want YYYY-MM-DD-slug.md): {path.name}")
    date = dt.date.fromisoformat(m.group(1))
    slug = m.group(2)
    text = path.read_text(encoding="utf-8")
    meta = {}
    fm = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if fm:
        for line in fm.group(1).splitlines():
            if ":" in line and not line.lstrip().startswith("#"):
                k, v = line.split(":", 1)
                meta[k.strip().lower()] = v.split(" #")[0].strip().strip('"').strip("'")
        text = text[fm.end():]
    if "title" not in meta:
        sys.exit(f"{path.name}: front matter needs a title")
    return {
        "date": date,
        "slug": slug,
        "title": meta["title"],
        "description": meta.get("description", ""),
        "draft": meta.get("draft", "false").lower() in ("true", "yes", "1"),
        "body": text,
        "url": f"/blog/{slug}/",
    }


def render_markdown(src):
    """Markdown -> HTML, keeping LaTeX untouched so KaTeX can render it."""
    stash = []

    def keep(m):
        stash.append(m.group(0))
        return f"\x00MATH{len(stash) - 1}\x00"

    # Leave fenced code blocks alone, protect math everywhere else.
    parts = re.split(r"(^```.*?^```[ \t]*$)", src, flags=re.S | re.M)
    for i in range(0, len(parts), 2):
        p = parts[i]
        p = re.sub(r"\$\$.+?\$\$", keep, p, flags=re.S)
        p = re.sub(r"\\\[.+?\\\]", keep, p, flags=re.S)
        p = re.sub(r"(?<![\\$])\$(?!\s)[^$\n]+?(?<!\s)\$(?!\$)", keep, p)
        parts[i] = p
    out = markdown.markdown(
        "".join(parts),
        extensions=["extra", "toc", "sane_lists", "smarty"],
        output_format="html",
    )
    out = re.sub(r"\x00MATH(\d+)\x00", lambda m: esc(stash[int(m.group(1))], quote=False), out)
    return out, bool(stash)


def nice_date(d):
    return f"{d.day} {d.strftime('%b %Y')}"


# ---------- templates ----------

def page(title, description, canonical, body, extra_head=""):
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="author" content="{AUTHOR}">
  <link rel="canonical" href="{SITE}{canonical}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{SITE}{canonical}">
  <meta name="twitter:card" content="summary">
  <meta name="theme-color" content="#ffffff">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="alternate" type="application/rss+xml" title="{AUTHOR}: Blog" href="/feed.xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
  <link rel="stylesheet" href="/style.css">
  <script src="/theme.js"></script>
{extra_head}</head>
<body>
  <button type="button" class="theme-toggle" aria-label="Toggle light and dark mode">
    <svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>
    <svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></g></svg>
  </button>
  <div class="narrow">
    <nav class="crumbs"><a href="/">{AUTHOR}</a><span>/</span><a href="/blog/">Blog</a></nav>
{body}
    <footer><p>© {dt.date.today().year} {AUTHOR} · <a href="/feed.xml">RSS</a></p></footer>
  </div>
</body>
</html>
"""


def katex_head():
    return f"""  <link rel="stylesheet" href="{KATEX}/katex.min.css">
  <script defer src="{KATEX}/katex.min.js"></script>
  <script defer src="{KATEX}/contrib/auto-render.min.js"
    onload="renderMathInElement(document.querySelector('.post-body'), {{delimiters: [
      {{left: '$$', right: '$$', display: true}}, {{left: '\\\\[', right: '\\\\]', display: true}},
      {{left: '$', right: '$', display: false}}], throwOnError: false}})"></script>
"""


def post_page(p):
    body_html, has_math = render_markdown(p["body"])
    ld = (
        '{"@context":"https://schema.org","@type":"BlogPosting",'
        f'"headline":{json_str(p["title"])},"datePublished":"{p["date"].isoformat()}",'
        f'"author":{{"@type":"Person","name":"{AUTHOR}","url":"{SITE}/"}},'
        f'"url":"{SITE}{p["url"]}"}}'
    )
    head = f'  <script type="application/ld+json">{ld}</script>\n'
    if has_math:
        head += katex_head()
    draft = '<p class="draft-flag">Draft: not published</p>' if p["draft"] else ""
    body = f"""    <article class="post">
      <header>
        {draft}
        <h1>{esc(p["title"])}</h1>
        <p class="post-meta"><time datetime="{p["date"].isoformat()}">{nice_date(p["date"])}</time></p>
      </header>
      <div class="post-body">
{body_html}
      </div>
    </article>"""
    return page(f'{p["title"]} | {AUTHOR}', p["description"] or p["title"], p["url"], body, head)


def json_str(s):
    import json
    return json.dumps(s, ensure_ascii=False)


def post_list(posts, cls="postlist"):
    items = "\n".join(
        f"""      <li>
        <time datetime="{p["date"].isoformat()}">{nice_date(p["date"])}</time>
        <div>
          <a class="postlist-title" href="{p["url"]}">{esc(p["title"])}</a>{' <span class="draft-tag">draft</span>' if p["draft"] else ""}
          {f'<p>{esc(p["description"])}</p>' if p["description"] else ""}
        </div>
      </li>"""
        for p in posts
    )
    return f'<ul class="{cls}">\n{items}\n    </ul>'


def blog_index(posts):
    inner = post_list(posts) if posts else "<p>No posts yet.</p>"
    body = f"""    <header class="blog-head">
      <h1>Blog</h1>
      <p>Notes on machine learning, physics, and things in between.</p>
    </header>
    {inner}"""
    return page(f"Blog | {AUTHOR}", f"Blog posts by {AUTHOR} on machine learning and physics.", "/blog/", body)


def rss(posts):
    items = "".join(
        f"""
    <item>
      <title>{esc(p["title"])}</title>
      <link>{SITE}{p["url"]}</link>
      <guid>{SITE}{p["url"]}</guid>
      <pubDate>{dt.datetime.combine(p["date"], dt.time(12)).strftime("%a, %d %b %Y %H:%M:%S +0000")}</pubDate>
      <description>{esc(p["description"])}</description>
    </item>"""
        for p in posts
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>{AUTHOR}: Blog</title>
    <link>{SITE}/blog/</link>
    <description>Blog posts by {AUTHOR} on machine learning and physics.</description>{items}
  </channel>
</rss>
"""


def sitemap(posts):
    urls = ["/", "/blog/"] + [p["url"] for p in posts]
    body = "".join(f"\n  <url><loc>{SITE}{u}</loc></url>" for u in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}\n</urlset>\n'


def home_block(posts):
    if not posts:
        return ""
    return f"""
      <section aria-labelledby="blog">
        <h2 id="blog">Blog</h2>
        {post_list(posts[:HOME_LIMIT])}
        <p class="more"><a href="/blog/">All posts</a></p>
      </section>
      """


# ---------- main ----------

def main():
    drafts = "--drafts" in sys.argv
    posts = sorted((parse_post(f) for f in POSTS.glob("*.md")), key=lambda p: p["date"], reverse=True)
    posts = [p for p in posts if drafts or not p["draft"]]

    if BLOG.exists():
        shutil.rmtree(BLOG)
    BLOG.mkdir()
    for p in posts:
        (BLOG / p["slug"]).mkdir()
        (BLOG / p["slug"] / "index.html").write_text(post_page(p), encoding="utf-8")
    (BLOG / "index.html").write_text(blog_index(posts), encoding="utf-8")

    public = [p for p in posts if not p["draft"]]
    (ROOT / "feed.xml").write_text(rss(public), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(sitemap(public), encoding="utf-8")

    index = ROOT / "index.html"
    s = index.read_text(encoding="utf-8")
    s, n = re.subn(r"(<!-- BLOG:START -->).*?(<!-- BLOG:END -->)",
                   lambda m: m.group(1) + home_block(posts) + m.group(2), s, flags=re.S)
    if n != 1:
        sys.exit("index.html is missing the <!-- BLOG:START --> / <!-- BLOG:END --> markers")
    index.write_text(s, encoding="utf-8")

    print(f"Built {len(posts)} post(s)" + (f", including {sum(p['draft'] for p in posts)} draft(s)" if drafts else ""))
    if drafts and any(p["draft"] for p in posts):
        print("!! Drafts are included. Run `.venv/bin/python build.py` (no --drafts) before publishing.")


if __name__ == "__main__":
    main()
