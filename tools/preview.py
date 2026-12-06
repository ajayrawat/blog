# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "python-liquid>=1.12,<2",
#   "markdown>=3.6",
#   "pyyaml>=6",
# ]
# ///
"""Approximate local preview of the Jekyll site, without Ruby.

    uv run tools/preview.py            # build into _site/ and serve on :4000
    uv run tools/preview.py --no-serve # build only

GitHub Pages remains the real build (kramdown, jekyll-feed, etc.). This script
mirrors the parts the theme uses -- layouts, includes, _data, posts, pages,
front-matter defaults and the Liquid filters below -- so the design can be
checked locally. Markdown is rendered with Python-Markdown, so rare kramdown
features may look slightly different.
"""

from __future__ import annotations

import argparse
import datetime as dt
import functools
import html
import http.server
import re
import shutil
import socketserver
from pathlib import Path

import markdown
import yaml
from liquid import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parent.parent
FRONT_MATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n?", re.S)
POST_NAME = re.compile(r"(\d{4})-(\d{2})-(\d{2})-(.+)\.(md|markdown|html)$")
INCLUDE = re.compile(r"{%-?\s*include\s+([\w./-]+)\s*-?%}")


def split_front_matter(text: str) -> tuple[dict, str] | None:
    m = FRONT_MATTER.match(text)
    if not m:
        return None
    return (yaml.safe_load(m.group(1)) or {}), text[m.end():]


def jekyll_includes(src: str) -> str:
    """Jekyll allows `{% include file.html %}`; standard Liquid wants quotes."""
    return INCLUDE.sub(lambda m: "{% include '" + m.group(1) + "' %}", src)


# ---- Markdown with kramdown-style math --------------------------------------

DISPLAY_MATH = re.compile(r"\$\$(.+?)\$\$", re.S)
INLINE_MATH = re.compile(r"(?<![\\$])\$(?!\$)([^\n$]+?)\$")


def render_markdown(src: str) -> str:
    stash: list[str] = []

    def keep(text: str) -> str:
        stash.append(text)
        return f"MATHSTASH{len(stash) - 1}X"

    src = DISPLAY_MATH.sub(lambda m: "\n\n" + keep(r"\[" + m.group(1).strip() + r"\]") + "\n\n", src)
    src = INLINE_MATH.sub(lambda m: keep(r"\(" + m.group(1) + r"\)"), src)
    out = markdown.markdown(src, extensions=["extra", "sane_lists", "smarty"])
    out = re.sub(r"<p>(MATHSTASH\d+X)</p>", r"\1", out)
    return re.sub(r"MATHSTASH(\d+)X", lambda m: html.escape(stash[int(m.group(1))], quote=False), out)


# ---- Jekyll-flavoured Liquid filters ------------------------------------------

def make_env(baseurl: str) -> Environment:
    env = Environment(loader=FileSystemLoader(str(ROOT / "_includes")))

    def relative_url(value):
        value = str(value or "")
        return baseurl + (value if value.startswith("/") else "/" + value)

    def as_date(value):
        if isinstance(value, dt.datetime):
            return value
        if isinstance(value, dt.date):
            return dt.datetime.combine(value, dt.time())
        return dt.datetime.fromisoformat(str(value))

    def date(value, fmt):
        d = as_date(value)
        # Jekyll's %-d (no padding) is not portable to Windows strftime.
        return d.strftime(fmt.replace("%-d", str(d.day)).replace("%-m", str(d.month)))

    def where(seq, key, value):
        return [item for item in (seq or []) if item.get(key) == value]

    env.filters["relative_url"] = relative_url
    env.filters["date"] = date
    env.filters["date_to_xmlschema"] = lambda v: as_date(v).strftime("%Y-%m-%dT%H:%M:%S+00:00")
    env.filters["where"] = where
    env.filters["number_of_words"] = lambda v: len(re.sub(r"<[^>]+>", " ", str(v)).split())
    return env


# ---- Build --------------------------------------------------------------------

def apply_defaults(config: dict, kind: str, data: dict) -> dict:
    merged: dict = {}
    for rule in config.get("defaults", []):
        if rule.get("scope", {}).get("type") in (None, kind):
            merged.update(rule.get("values", {}))
    merged.update(data)
    return merged


def load_layouts() -> dict[str, tuple[dict, str]]:
    layouts = {}
    for path in (ROOT / "_layouts").glob("*.html"):
        parsed = split_front_matter(path.read_text(encoding="utf-8")) or ({}, path.read_text(encoding="utf-8"))
        layouts[path.stem] = (parsed[0], jekyll_includes(parsed[1]))
    return layouts


def render_page(env, layouts, site, page: dict, body: str, is_markdown: bool) -> str:
    content = env.from_string(jekyll_includes(body)).render(site=site, page=page)
    if is_markdown:
        content = render_markdown(content)
    layout_name = page.get("layout")
    while layout_name:
        meta, template = layouts[layout_name]
        content = env.from_string(template).render(site=site, page=page, content=content, layout=meta)
        layout_name = meta.get("layout")
    return content


def build(out: Path, extra_posts: list[Path]) -> None:
    config = yaml.safe_load((ROOT / "_config.yml").read_text(encoding="utf-8"))
    baseurl = config.get("baseurl", "")
    env = make_env(baseurl)
    layouts = load_layouts()

    data = {p.stem: yaml.safe_load(p.read_text(encoding="utf-8")) for p in (ROOT / "_data").glob("*.yml")}

    posts = []
    for directory in [ROOT / "_posts", *extra_posts]:
        for path in sorted(directory.glob("*")):
            m = POST_NAME.match(path.name)
            if not m:
                continue
            fm, body = split_front_matter(path.read_text(encoding="utf-8"))
            y, mo, d, slug, ext = m.groups()
            page = apply_defaults(config, "posts", fm)
            page.setdefault("date", dt.datetime(int(y), int(mo), int(d)))
            page["url"] = f"/{y}/{mo}/{d}/{slug}/"
            page["_body"], page["_md"] = body, ext != "html"
            posts.append(page)
    posts.sort(key=lambda p: (p["date"] if isinstance(p["date"], dt.datetime) else dt.datetime.combine(p["date"], dt.time()), p["url"]), reverse=True)

    site = {**config, "posts": posts, "data": data, "time": dt.datetime.now()}

    if out.exists():
        shutil.rmtree(out)
    target = out / baseurl.strip("/")
    target.mkdir(parents=True)

    def write(url: str, html_text: str) -> None:
        dest = target / url.strip("/") / "index.html" if url.endswith("/") else target / url.strip("/")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html_text, encoding="utf-8")

    for post in posts:
        write(post["url"], render_page(env, layouts, site, post, post["_body"], post["_md"]))

    skip = {"_site", "_posts", "_layouts", "_includes", "_data", "tools", ".git"}
    for path in ROOT.iterdir():
        if path.name in skip or path.name[0] in "._" or path.name in config.get("exclude", []):
            continue
        if path.is_dir():
            shutil.copytree(path, target / path.name)
            continue
        parsed = split_front_matter(path.read_text(encoding="utf-8")) if path.suffix in {".md", ".html"} else None
        if parsed is None:
            shutil.copy2(path, target / path.name)
            continue
        fm, body = parsed
        page = apply_defaults(config, "pages", fm)
        is_md = path.suffix == ".md"
        page["url"] = fm.get("permalink") or ("/" if path.name == "index.html" else "/" + path.stem + ("/" if is_md else ".html"))
        write(page["url"], render_page(env, layouts, site, page, body, is_md))

    print(f"Built {len(posts)} posts into {out}")


def serve(out: Path, port: int, baseurl: str) -> None:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(out))
    with socketserver.TCPServer(("127.0.0.1", port), handler) as httpd:
        print(f"Serving at http://127.0.0.1:{port}{baseurl}/  (Ctrl+C to stop)")
        httpd.serve_forever()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=ROOT / "_site")
    parser.add_argument("--port", type=int, default=4000)
    parser.add_argument("--no-serve", action="store_true")
    parser.add_argument("--extra-posts", type=Path, action="append", default=[],
                        help="additional directory of posts to include (e.g. drafts or demo content)")
    args = parser.parse_args()

    build(args.out, args.extra_posts)
    if not args.no_serve:
        baseurl = yaml.safe_load((ROOT / "_config.yml").read_text(encoding="utf-8")).get("baseurl", "")
        serve(args.out, args.port, baseurl)


if __name__ == "__main__":
    main()
