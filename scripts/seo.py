"""Shared SEO helpers for the oludelegbenro.com build scripts.

Used by add_blog_post.py (blog pages, sitemap, feed, 404) and apply_seo_static.py
(hand-written pages). Only facts already published on the site are used here.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://oludelegbenro.com"
PERSON_ID = f"{SITE}/#person"
WEBSITE_ID = f"{SITE}/#website"
SITE_NAME = "Oludele Gbenro"
TWITTER_HANDLE = "@deleg15"
THEME_COLOR = "#0D1B3E"
LOCAL_TZ = "+01:00"  # Africa/Lagos
DEFAULT_OG_IMAGE = f"{SITE}/assets/img/og-image.jpg"

SAME_AS = [
    "https://www.linkedin.com/in/oludelegbenro",
    "https://www.behance.net/deleg15",
    "https://x.com/deleg15",
    "https://www.instagram.com/iamdeleg/",
    "https://www.facebook.com/profile.php?id=61553491294293",
]

TITLE_MAX = 65
DESC_MAX = 158


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def ld_script(data: dict) -> str:
    """Return a JSON-LD <script> tag. '<' is escaped so the JSON can never close the tag."""
    body = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return f'<script type="application/ld+json">\n{body}\n</script>'


def person_node() -> dict:
    return {
        "@type": "Person",
        "@id": PERSON_ID,
        "name": "Oludele Samson Gbenro",
        "alternateName": "Oludele Gbenro",
        "url": f"{SITE}/",
        "image": f"{SITE}/assets/img/hero-photo.jpg",
        "email": "mailto:oludele.gbenro@gmail.com",
        "description": (
            "Lagos-based senior product manager, brand communication specialist and graphic "
            "designer. Head of Product Management & Brand Communication at First Registrars & "
            "Investor Services Limited."
        ),
        "jobTitle": [
            "Head of Product Management & Brand Communication, First Registrars & Investor Services Limited",
            "Brand Experience Manager, CleCheck",
        ],
        "worksFor": [
            {"@type": "Organization", "name": "First Registrars & Investor Services Limited"},
            {
                "@type": "Organization",
                "name": "CleCheck",
                "url": "https://check.cle.ng/about.html",
                "description": "KYC and identity verification",
            },
        ],
        "knowsAbout": [
            "Brand communication",
            "Brand identity",
            "Product management",
            "Product development",
            "Customer experience",
            "Graphic design",
            "Leadership",
        ],
        "address": {"@type": "PostalAddress", "addressLocality": "Lagos", "addressCountry": "NG"},
        "sameAs": SAME_AS,
    }


def website_node() -> dict:
    return {
        "@type": "WebSite",
        "@id": WEBSITE_ID,
        "url": f"{SITE}/",
        "name": SITE_NAME,
        "alternateName": "Oludele Samson Gbenro",
        "description": "Portfolio and leadership blog of Oludele Gbenro, Lagos, Nigeria.",
        "inLanguage": "en",
        "publisher": {"@id": PERSON_ID},
    }


def breadcrumb_node(url: str, trail: list[tuple[str, str]]) -> dict:
    """trail = [(name, absolute_url), ...] ending with the current page."""
    return {
        "@type": "BreadcrumbList",
        "@id": f"{url}#breadcrumb",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u}
            for i, (n, u) in enumerate(trail)
        ],
    }


def webpage_node(url: str, page_type: str, name: str, description: str, image: str | None = None) -> dict:
    node = {
        "@type": page_type,
        "@id": f"{url}#webpage",
        "url": url,
        "name": name,
        "description": description,
        "inLanguage": "en",
        "isPartOf": {"@id": WEBSITE_ID},
        "about": {"@id": PERSON_ID},
        "breadcrumb": {"@id": f"{url}#breadcrumb"},
    }
    if image:
        node["primaryImageOfPage"] = {"@type": "ImageObject", "url": image}
    return node


def head_extras(page_type_note: str = "") -> str:
    """Small head tags shared by every indexable page."""
    return (
        '<meta name="author" content="Oludele Samson Gbenro">\n'
        '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">\n'
        f'<meta name="theme-color" content="{THEME_COLOR}">\n'
        f'<meta name="twitter:site" content="{TWITTER_HANDLE}">\n'
        f'<meta name="twitter:creator" content="{TWITTER_HANDLE}">\n'
        f'<link rel="alternate" type="application/rss+xml" title="Oludele Gbenro — Blog" href="/blog/feed.xml">'
    )


def trim(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= limit:
        return text
    cut = text[: limit - 1].rsplit(" ", 1)[0].rstrip(" .,;:—-")
    return cut + "…"


def seo_title(title: str) -> str:
    """'<title> | Oludele Gbenro' when it fits, otherwise the post title alone."""
    full = f"{title} | {SITE_NAME}"
    if len(full) <= TITLE_MAX:
        return full
    return title if len(title) <= 80 else trim(title, 80)


def seo_description(paragraphs: list[str], title: str) -> str:
    """Meta description from the post body: hook lines first, then the 'truth' line,
    then further paragraphs until ~150 characters (cap 158)."""
    truth = None
    chunks: list[str] = []
    for i, p in enumerate(paragraphs):
        s = p.strip()
        if s.startswith("Here's the truth"):
            rest = s.split(":", 1)[1].strip() if ":" in s else ""
            if not rest and i + 1 < len(paragraphs):
                rest = paragraphs[i + 1].strip()
            truth = rest
            break
        chunks.append(s.replace("\n", " "))
    parts: list[str] = []
    for c in chunks:
        parts.append(c)
        if len(" ".join(parts)) >= 90:
            break
    desc = " ".join(parts)
    if truth and len(desc) < 130:
        desc = f"{desc} {truth}".strip()
    if len(desc) < 110:
        for p in paragraphs:
            s = p.strip().replace("\n", " ")
            if s and s not in desc and not s.startswith("Here's the truth"):
                desc = f"{desc} {s}".strip()
            if len(desc) >= 120:
                break
    desc = re.sub(r"\s+", " ", desc or title).strip()
    if len(desc) > DESC_MAX:
        window = desc[:DESC_MAX]
        ends = [m.end() for m in re.finditer(r"[.!?](?=\s|$)", window)]
        if ends and ends[-1] >= 90:
            return window[: ends[-1]].strip()
    return trim(desc, DESC_MAX)


def static_lastmod(rel: str) -> str:
    """Last-modified date (Lagos time, YYYY-MM-DD) of a repo file, from git; today if it has uncommitted edits."""
    today = dt.date.today().isoformat()
    try:
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--", rel], cwd=ROOT, capture_output=True, text=True
        ).stdout.strip()
        if dirty:
            return today
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", rel], cwd=ROOT, capture_output=True, text=True
        ).stdout.strip()
        return out or today
    except Exception:
        return today

