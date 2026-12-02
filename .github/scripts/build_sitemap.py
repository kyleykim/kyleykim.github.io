"""Rebuild sitemap.xml from the site's HTML pages.

Every .html file becomes an entry (index.html -> /, maps.html -> /maps),
dated by its last git commit. Pages with a noindex robots tag, 404.html
and Google verification files are skipped.
"""
import pathlib, re, subprocess

SITE = "https://kylekim.me"
root = pathlib.Path(__file__).resolve().parents[2]
SKIP_DIRS = {".git", ".github", "node_modules", "_site", "img", "files", "script", "css"}

def url_for(p):
    rel = p.relative_to(root).as_posix()
    if rel == "index.html":
        return SITE + "/"
    if rel.endswith("/index.html"):
        return f"{SITE}/{rel[:-len('index.html')]}"
    return f"{SITE}/{rel[:-len('.html')]}"

def lastmod(p):
    out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(p)],
                         cwd=root, capture_output=True, text=True).stdout.strip()
    return out or None

entries = []
for p in sorted(root.rglob("*.html")):
    rel = p.relative_to(root)
    if set(rel.parts[:-1]) & SKIP_DIRS or p.name == "404.html" or p.name.startswith("google"):
        continue
    if re.search(r'<meta[^>]+name="robots"[^>]+noindex', p.read_text(errors="ignore"), re.I):
        continue
    entries.append((url_for(p), lastmod(p)))
entries.sort(key=lambda e: (e[0] != SITE + "/", e[0]))

lines = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for loc, mod in entries:
    lines.append(f"  <url><loc>{loc}</loc>" + (f"<lastmod>{mod}</lastmod>" if mod else "") + "</url>")
lines.append("</urlset>")
(root / "sitemap.xml").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
