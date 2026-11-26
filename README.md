# Personal website

Plain HTML + CSS. No build step, nothing to install. Edit `index.html`, push, done.

## Preview locally

```sh
cd ~/Dev/personal-website
python3 -m http.server 8000
# open http://localhost:8000
```

## Publish for free (GitHub Pages)

The site URL is `https://ziermensch.github.io`.

1. On github.com, create a **public** repository named exactly `ziermensch.github.io`
   (no README, so the first push goes through cleanly).
2. Push:
   ```sh
   git init -b main
   git add .
   git commit -m "Initial site"
   git remote add origin git@github.com:ziermensch/ziermensch.github.io.git
   git push -u origin main
   ```
3. On GitHub: repo → Settings → Pages → Source: "Deploy from a branch",
   branch `main`, folder `/ (root)`. The site is live within a minute or two.

## Make it easy to find

Google needs other sites to point at yours. In order of impact:

1. **Google Search Console** (search.google.com/search-console): add the site,
   verify (HTML-tag method: paste the meta tag into `<head>`), submit
   `sitemap.xml`. This gets you indexed in days instead of weeks.
2. **Link to it from profiles that already rank for your name**: GitHub profile
   "Website" field, Google Scholar, ORCID, LinkedIn, OpenReview, and your
   university / group page (ask the group to list you with a link).
3. **Google Scholar profile**: create one at scholar.google.com/citations once
   the NeurIPS paper is indexed, and put the site URL in it.
4. **Put the URL on your papers' arXiv pages, posters, slides and email signature.**
5. Optional: a custom domain (e.g. `ziermensch.com`, ~€10/yr) is easier to remember.
   GitHub Pages supports it for free: Settings → Pages → Custom domain.

## Updating

- New paper: copy an `<li>` block in the Publications list.
- News: add an `<li>` at the top of the News list.
- Photo: add a square `photo.jpg` and remove `hidden` from the `<img>` tag.
- CV: drop `cv.pdf` in this folder and uncomment the CV link.

## Blog

Posts are Markdown files in `posts/`, named `YYYY-MM-DD-slug.md`. Start from
`posts/2026-11-25-example-post.md` (a draft template showing math, code, footnotes).

```sh
.venv/bin/python build.py --drafts   # preview, drafts included
.venv/bin/python build.py            # before publishing: drafts left out
```

The build writes `blog/`, `feed.xml` (RSS), `sitemap.xml`, and the latest three posts
into the Blog block on the homepage. Commit those generated files along with the post.
First-time setup on a new machine: `python3 -m venv .venv && .venv/bin/pip install markdown`.
