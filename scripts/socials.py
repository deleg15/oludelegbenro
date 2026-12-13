"""Footer social icon row shared by the site generators."""

SOCIALS = [
    ("LinkedIn", "https://www.linkedin.com/in/oludelegbenro",
     '<path d="M20.45 20.45h-3.55v-5.57c0-1.33-.03-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.36V9h3.41v1.56h.05c.47-.9 1.63-1.85 3.36-1.85 3.6 0 4.27 2.37 4.27 5.45v6.29zM5.34 7.43a2.06 2.06 0 1 1 0-4.12 2.06 2.06 0 0 1 0 4.12zM7.12 20.45H3.56V9h3.56v11.45z"/>'),
    ("X", "https://x.com/deleg15",
     '<path d="M18.24 2.25h3.31l-7.23 8.26 8.5 11.24h-6.66l-5.21-6.82-5.97 6.82H1.68l7.73-8.84L1.25 2.25h6.83l4.71 6.23 5.45-6.23zm-1.16 17.52h1.83L7.08 4.13H5.12l11.96 15.64z"/>'),
    ("Instagram", "https://www.instagram.com/iamdeleg",
     '<path d="M12 2.16c3.2 0 3.58.01 4.85.07 3.25.15 4.77 1.69 4.92 4.92.06 1.27.07 1.65.07 4.85s-.01 3.58-.07 4.85c-.15 3.23-1.66 4.77-4.92 4.92-1.27.06-1.64.07-4.85.07s-3.58-.01-4.85-.07c-3.26-.15-4.77-1.7-4.92-4.92-.06-1.27-.07-1.65-.07-4.85s.01-3.58.07-4.85C2.38 3.92 3.9 2.38 7.15 2.23 8.42 2.17 8.8 2.16 12 2.16zM12 0C8.74 0 8.33.01 7.05.07 2.7.27.27 2.69.07 7.05.01 8.33 0 8.74 0 12s.01 3.67.07 4.95c.2 4.36 2.62 6.78 6.98 6.98C8.33 23.99 8.74 24 12 24s3.67-.01 4.95-.07c4.35-.2 6.78-2.62 6.98-6.98.06-1.28.07-1.69.07-4.95s-.01-3.67-.07-4.95C23.73 2.7 21.31.27 16.95.07 15.67.01 15.26 0 12 0zm0 5.84a6.16 6.16 0 1 0 0 12.32 6.16 6.16 0 0 0 0-12.32zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.41-11.85a1.44 1.44 0 1 0 0 2.88 1.44 1.44 0 0 0 0-2.88z"/>'),
    ("Facebook", "https://www.facebook.com/profile.php?id=61553491294293",
     '<path d="M24 12.07C24 5.4 18.63 0 12 0S0 5.4 0 12.07C0 18.1 4.39 23.09 10.13 24v-8.44H7.08v-3.49h3.05V9.41c0-3.02 1.79-4.7 4.53-4.7 1.31 0 2.68.24 2.68.24v2.97h-1.51c-1.49 0-1.96.93-1.96 1.89v2.26h3.33l-.53 3.49h-2.8V24C19.61 23.09 24 18.1 24 12.07z"/>'),
    ("Behance", "https://www.behance.net/deleg15",
     '<path d="M22 7h-7V5h7v2zm1.73 10c-.44 1.3-2.03 3-5.1 3-3.07 0-5.56-1.73-5.56-5.68 0-3.91 2.33-5.92 5.47-5.9 3.13.01 5.3 1.87 5.3 5.63 0 .34-.04.88-.04.88h-7.58c.1 3.2 3.87 3.1 4.8 1.07h2.71zM16.24 13.4h4.32c-.08-1.56-1.06-2.31-2.17-2.31-1.22 0-2.05.87-2.15 2.31zM8.56 5.16c2.29 0 3.96.66 3.96 3.24 0 1.38-.62 2.3-1.81 2.85 1.66.5 2.44 1.74 2.44 3.46 0 2.78-2.18 3.79-4.55 3.79H1V5.16h7.56zm-.27 5.42c1.06 0 1.82-.49 1.82-1.66 0-1.27-.9-1.67-2-1.67H3.93v3.33h4.36zm.18 5.66c1.19 0 2.27-.48 2.27-1.85 0-1.36-.95-1.97-2.22-1.97H3.93v3.82h4.54z"/>'),
]

START = "<!-- socials:start -->"
END = "<!-- socials:end -->"


def social_icons_html(extra_class: str = "", indent: str = "  ") -> str:
    links = []
    for name, url, path in SOCIALS:
        label = "Oludele Gbenro on " + ("the Facebook Page" if name == "Facebook" else name)
        links.append(
            f'{indent}  <a href="{url.replace("&", "&amp;")}" target="_blank" rel="noopener" aria-label="{label}" title="{name}">'
            f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">{path}</svg></a>'
        )
    cls = "footer-socials" + (f" {extra_class}" if extra_class else "")
    return (
        f"{indent}{START}\n"
        f'{indent}<div class="{cls}" role="group" aria-label="Social media">\n'
        + "\n".join(links)
        + f"\n{indent}</div>\n"
        f"{indent}{END}"
    )


SOCIAL_CSS = """
/* Footer social icons */
.footer-socials{display:flex;gap:0.6rem;align-items:center;flex-wrap:wrap}
.footer-socials a{display:inline-flex;align-items:center;justify-content:center;width:36px;height:36px;border-radius:50%;border:1px solid rgba(201,168,76,0.55);color:var(--gold,#C9A84C);background:transparent;transition:background .2s,color .2s,border-color .2s,transform .2s}
.footer-socials a svg{width:17px;height:17px;fill:currentColor;display:block}
.footer-socials a:hover{background:var(--gold,#C9A84C);border-color:var(--gold,#C9A84C);color:#0D1B3E;transform:translateY(-1px)}
.footer-socials a:focus-visible{outline:2px solid var(--gold,#C9A84C);outline-offset:3px}
.footer-brand{display:inline-block;text-align:center}
.footer-socials-footer{justify-content:center;margin:0.75rem 0 0.95rem}
.footer-socials-solo{justify-content:center;margin:0 0 0.9rem}
.logo-band{position:relative}
.logo-band-socials{position:absolute;left:50%;transform:translateX(-50%);width:100%;max-width:1200px;top:83.5%;justify-content:center;box-sizing:border-box;pointer-events:none}
.logo-band-socials a{pointer-events:auto;width:clamp(24px,3.6vw,42px);height:clamp(24px,3.6vw,42px);border-color:rgba(13,27,62,0.35);color:#0D1B3E;background:rgba(255,255,255,0.55)}
.logo-band-socials a svg{width:48%;height:48%}
.logo-band-socials a:hover{background:#0D1B3E;border-color:#0D1B3E;color:#C9A84C;transform:translateY(-1px)}
.logo-band-socials a:focus-visible{outline-color:#0D1B3E}
"""
