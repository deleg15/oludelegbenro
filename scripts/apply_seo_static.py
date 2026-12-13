#!/usr/bin/env python3
"""Apply the SEO head block and small markup fixes to the hand-written pages.

Idempotent: the managed block between the seo markers is replaced on every run.
Run from anywhere:  python3 scripts/apply_seo_static.py
Pages: index.html, portfolio/index.html, gallery.html, ai-films/index.html (+ thanks.html noindex check).
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import seo  # noqa: E402

ROOT = seo.ROOT
SITE = seo.SITE
START = "<!-- seo:start (managed by scripts/apply_seo_static.py) -->"
END = "<!-- seo:end -->"
CLOSE_HEAD = "<" + "/head>"
CLOSE_SCRIPT = "<" + "/script>"

PAGES = {
    "index.html": dict(
        url=f"{SITE}/",
        title="Oludele Gbenro | Senior Product Manager & Brand Communication",
        desc=(
            "Oludele Gbenro, Lagos-based senior product manager and brand communication "
            "specialist. Brand, product and customer experience leadership, portfolio and blog."
        ),
        type="ProfilePage",
        trail=[],
    ),
    "portfolio/index.html": dict(
        url=f"{SITE}/portfolio/",
        title=None,
        desc=(
            "Portfolio and case studies by Oludele Gbenro: brand identity and rebranding, "
            "product launch campaigns, webinar series visuals and social media content strategy."
        ),
        type="CollectionPage",
        trail=[("Portfolio", f"{SITE}/portfolio/")],
    ),
    "gallery.html": dict(
        url=f"{SITE}/gallery.html",
        title="Design Gallery | Oludele Gbenro",
        desc=(
            "Design gallery by Oludele Gbenro: corporate communication, social campaigns, "
            "brand identity, observances, events and presentations, from Lagos, Nigeria."
        ),
        type="ImageGallery",
        trail=[("Portfolio", f"{SITE}/portfolio/"), ("Design Gallery", f"{SITE}/gallery.html")],
    ),
    "ai-films/index.html": dict(
        url=f"{SITE}/ai-films/",
        title=None,
        desc=None,
        type="CollectionPage",
        trail=[("AI Films", f"{SITE}/ai-films/")],
    ),
}


def get_meta(head: str, pattern: str) -> str:
    m = re.search(pattern, head, re.S)
    return html.unescape(m.group(1)) if m else ""


def set_meta(head: str, attr: str, name: str, value: str) -> str:
    tag = f'<meta {attr}="{name}" content="{seo.esc(value)}">'
    pat = re.compile(rf'<meta {attr}="{re.escape(name)}" content="[^"]*">')
    if pat.search(head):
        return pat.sub(lambda m: tag, head, count=1)
    return head


def process(rel: str, cfg: dict) -> None:
    path = ROOT / rel
    src = path.read_text(encoding="utf8")
    head_end = src.index(CLOSE_HEAD)
    head, rest = src[:head_end], src[head_end:]

    # Google Search Console verification: homepage only, kept across reruns.
    if rel == "index.html":
        gsv = '<meta name="google-site-verification" content="i2CWJ1MkaGlfQ5zGBLv_7RhNKN2MVbLw6DFVQd_Y1x8" />'
        if gsv not in head:
            head = head.replace('<meta charset="UTF-8">\n', '<meta charset="UTF-8">\n' + gsv + '\n', 1)

    # remove previous managed block and the old standalone JSON-LD
    head = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", head, flags=re.S)
    head = re.sub(r'<script type="application/ld\+json">.*?' + re.escape(CLOSE_SCRIPT) + r"\n?", "", head, flags=re.S)

    title = cfg["title"] or get_meta(head, r"<title>(.*?)</title>")
    desc = cfg["desc"] or get_meta(head, r'name="description" content="(.*?)"')
    head = re.sub(r"<title>.*?</title>", lambda m: f"<title>{seo.esc(title)}</title>", head, flags=re.S)
    head = set_meta(head, "name", "description", desc)
    for attr, name, val in [
        ("property", "og:title", title),
        ("property", "og:description", desc),
        ("name", "twitter:title", title),
        ("name", "twitter:description", desc),
    ]:
        head = set_meta(head, attr, name, val)

    url = cfg["url"]
    graph: list[dict] = [seo.website_node(), seo.person_node()]
    page = seo.webpage_node(url, cfg["type"], title, desc, seo.DEFAULT_OG_IMAGE)
    if cfg["trail"]:
        trail = [("Home", f"{SITE}/")] + cfg["trail"]
        graph.append(seo.breadcrumb_node(url, trail))
    else:
        page.pop("breadcrumb")
        page["mainEntity"] = {"@id": seo.PERSON_ID}
    graph.append(page)

    extras = seo.head_extras() + '\n<meta property="og:locale" content="en_GB">\n'
    extras += '<meta name="twitter:image:alt" content="Oludele Gbenro, Lagos-based senior product manager and brand communication specialist">\n'
    extras += seo.ld_script({"@context": "https://schema.org", "@graph": graph}) + "\n"
    head = head.rstrip("\n") + "\n" + START + "\n" + extras + END + "\n"
    out = head + rest

    # --- body fixes (markup only; classes carry the styling) ---
    if rel == "index.html":
        out = re.sub(r'<div class="(section-title(?:-w)?)">(.*?)</div>', r'<h2 class="\1">\2</h2>', out)
        out = re.sub(r'<div class="skill-name">(.*?)</div>', r'<h3 class="skill-name">\1</h3>', out)
        out = re.sub(r'<div class="service-title">(.*?)</div>', r'<h3 class="service-title">\1</h3>', out)
        out = out.replace(
            '<img class="hero-photo" src="assets/img/hero-photo.jpg" alt=',
            '<img class="hero-photo" src="assets/img/hero-photo.jpg" width="600" height="600" alt=',
        )
        out = out.replace(
            '<img class="hero-banner" src="assets/img/hero-banner.jpg" width="2000" height="600" alt=',
            '<img class="hero-banner" src="assets/img/hero-banner.jpg" width="2000" height="600" fetchpriority="high" alt=',
        )
    if rel == "portfolio/index.html":
        out = re.sub(r'<div class="port-title">(.*?)</div>', r'<h2 class="port-title">\1</h2>', out)
        dims = {1: (1200, 600), 2: (1200, 600), 3: (1200, 800), 4: (1200, 600), 5: (1200, 600)}
        for n, (w, h) in dims.items():
            out = out.replace(
                f'<img class="port-img" loading="lazy" src="/assets/img/portfolio-{n}.jpg"',
                f'<img class="port-img" loading="lazy" width="{w}" height="{h}" src="/assets/img/portfolio-{n}.jpg"',
            )
    if rel == "ai-films/index.html":
        out = re.sub(r'<h3 class="film-title">(.*?)</h3>', r'<h2 class="film-title">\1</h2>', out, flags=re.S)

    # links that open a new tab should carry rel="noopener"
    def add_rel(m: re.Match) -> str:
        tag = m.group(0)
        if "rel=" in tag:
            return tag
        return tag.replace('target="_blank"', 'target="_blank" rel="noopener"', 1)

    out = re.sub(r"<a [^>]*target=\"_blank\"[^>]*>", add_rel, out)
    path.write_text(out, encoding="utf8")
    print(f"  updated {rel}: title={len(title)} chars, description={len(desc)} chars")


def main() -> int:
    for rel, cfg in PAGES.items():
        process(rel, cfg)
    thanks = (ROOT / "thanks.html").read_text(encoding="utf8")
    assert 'name="robots" content="noindex"' in thanks, "thanks.html lost its noindex tag"
    return 0


if __name__ == "__main__":
    sys.exit(main())
