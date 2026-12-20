#!/usr/bin/env python3
"""Minimal static site generator.

Every page lives in src/pages/<slug>.html. The file starts with a JSON
metadata block wrapped in <!--META ... META-->, followed by the page body.
Output goes to docs/ (served by GitHub Pages or any static host).

Usage: python3 build.py
"""
import html
import json
import re
import shutil
from datetime import date
from pathlib import Path

import config

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "docs"

META_RE = re.compile(r"^\s*<!--META(.*?)META-->", re.S)


def load_pages():
    pages = []
    for path in sorted((SRC / "pages").glob("*.html")):
        raw = path.read_text(encoding="utf-8")
        m = META_RE.match(raw)
        if not m:
            raise SystemExit(f"{path}: missing META block")
        meta = json.loads(m.group(1))
        meta["slug"] = path.stem
        meta["body"] = raw[m.end():].strip()
        pages.append(meta)
    pages.sort(key=lambda p: p.get("order", 100))
    return pages


def url_for(slug):
    return "" if slug == "index" else f"{slug}/"


def render_faq(faq):
    if not faq:
        return "", ""
    items = "\n".join(
        f"<details><summary>{html.escape(q)}</summary><p>{a}</p></details>" for q, a in faq
    )
    section = f'<section class="seo-content"><h2>Häufige Fragen</h2>\n{items}\n</section>'
    ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)},
            }
            for q, a in faq
        ],
    }
    return section, f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'


def render_tool_list(pages, exclude=None):
    items = []
    for p in pages:
        if not p.get("tool") or p["slug"] == exclude:
            continue
        items.append(
            f'<li><a href="{{{{ROOT}}}}{url_for(p["slug"])}"><div class="card">'
            f'<strong>{html.escape(p["nav_title"])}</strong>'
            f'<span>{html.escape(p["teaser"])}</span></div></a></li>'
        )
    return '<ul class="tools-list">' + "".join(items) + "</ul>"


def render(page, pages, template, promo):
    slug = page["slug"]
    root = "./" if slug == "index" else "../"
    canonical = config.BASE_URL.rstrip("/") + "/" + url_for(slug)

    faq_html, faq_ld = render_faq(page.get("faq"))
    body = page["body"].replace("{{TOOL_LIST}}", render_tool_list(pages))

    breadcrumb = ""
    if slug != "index":
        breadcrumb = f'<div class="breadcrumb"><a href="{root}">Startseite</a> › {html.escape(page.get("nav_title", page["h1"]))}</div>'

    more = ""
    if page.get("tool"):
        more = '<section class="seo-content"><h2>Weitere kostenlose Rechner</h2>' + render_tool_list(pages, exclude=slug) + "</section>"

    script = ""
    if page.get("script"):
        script = f'<script src="{root}assets/{page["script"]}"></script>'

    out = template
    replacements = {
        "{{TITLE}}": html.escape(page["title"]),
        "{{DESCRIPTION}}": html.escape(page["description"]),
        "{{CANONICAL}}": canonical,
        "{{H1}}": html.escape(page["h1"]),
        "{{LEAD}}": f'<p class="lead">{page["lead"]}</p>' if page.get("lead") else "",
        "{{BREADCRUMB}}": breadcrumb,
        "{{BODY}}": body,
        "{{PROMO}}": promo if page.get("promo", True) else "",
        "{{FAQ}}": faq_html,
        "{{FAQ_LD}}": faq_ld,
        "{{MORE}}": more,
        "{{SCRIPT}}": script,
        "{{ROBOTS}}": "noindex, follow" if page.get("noindex") else "index, follow",
    }
    for key, value in replacements.items():
        out = out.replace(key, value)
    # Global placeholders last, so they also work inside page bodies.
    out = (
        out.replace("{{ROOT}}", root)
        .replace("{{SITE_NAME}}", config.SITE_NAME)
        .replace("{{PRODUCT_URL}}", config.PRODUCT_URL)
        .replace("{{PRODUCT_PRICE}}", config.PRODUCT_PRICE)
        .replace("{{YEAR}}", str(date.today().year))
    )
    for key, value in config.OPERATOR.items():
        out = out.replace("{{OP_" + key.upper() + "}}", html.escape(value))
    return out


def main():
    template = (SRC / "template.html").read_text(encoding="utf-8")
    promo = (SRC / "promo.html").read_text(encoding="utf-8")
    pages = load_pages()

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(SRC / "assets", OUT / "assets")
    # Files copied verbatim to the site root (e.g. search engine verification).
    if (SRC / "static").exists():
        for f in (SRC / "static").iterdir():
            shutil.copy(f, OUT / f.name)
    # Separate standalone sites, copied as folders (e.g. src/sites/salon -> /salon/).
    if (SRC / "sites").exists():
        for d in (SRC / "sites").iterdir():
            if d.is_dir():
                shutil.copytree(d, OUT / d.name)

    for page in pages:
        target = OUT / url_for(page["slug"]) / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(page, pages, template, promo), encoding="utf-8")

    base = config.BASE_URL.rstrip("/") + "/"
    today = date.today().isoformat()
    urls = "".join(
        f"<url><loc>{base}{url_for(p['slug'])}</loc><lastmod>{today}</lastmod></url>"
        for p in pages
        if not p.get("noindex")
    )
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>',
        encoding="utf-8",
    )
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    if config.CUSTOM_DOMAIN:
        (OUT / "CNAME").write_text(config.CUSTOM_DOMAIN + "\n", encoding="utf-8")

    print(f"Built {len(pages)} pages into {OUT}")


if __name__ == "__main__":
    main()
