import os
import shutil
from html import escape
from pathlib import Path


ROOT = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(ROOT, "_parts")
SITE_URL = "https://vishtechsolutions.com/"
DIST = Path(ROOT) / "dist"
PUBLIC_ASSETS = (
    "apple-touch-icon.png",
    "favicon.png",
    "og-vishtech.jpg",
    "vishtech-logo-mark-clean.png",
    "vishtech-logo-mark.webp",
)


def read(name):
    with open(os.path.join(PARTS, name), encoding="utf-8") as handle:
        return handle.read()


PAGES = [
    {
        "file": "index.html",
        "title": "Vish Tech Solutions | IT Consulting & Technology Services",
        "desc": "Vish Tech Solutions is a South African IT consulting company delivering strategy, cloud, software, cybersecurity and managed technology services.",
        "content": "home.html",
        "indexable": True,
    },
    {
        "file": "about.html",
        "title": "About Us | Vish Tech Solutions",
        "desc": "Learn about Vish Tech Solutions, a practical IT consulting and technology delivery partner based in Midrand, Johannesburg.",
        "content": "about.html",
        "indexable": True,
    },
    {
        "file": "services.html",
        "title": "Services | Vish Tech Solutions",
        "desc": "Explore IT consulting, cloud infrastructure, software development, cybersecurity, managed IT and digital transformation services.",
        "content": "services.html",
        "indexable": True,
    },
    {
        "file": "approach.html",
        "title": "Our Approach | Vish Tech Solutions",
        "desc": "How Vish Tech Solutions delivers technology engagements through discovery, design, delivery, enablement and support.",
        "content": "approach.html",
        "indexable": True,
    },
    {
        "file": "contact.html",
        "title": "Contact Vish Tech Solutions | Midrand, Johannesburg",
        "desc": "Contact Vish Tech Solutions in Midrand for IT consulting, cloud, software, cybersecurity and managed technology support.",
        "content": "contact.html",
        "indexable": True,
    },
    {
        "file": "privacy.html",
        "title": "Privacy & POPIA Notice | Vish Tech Solutions",
        "desc": "Read how Vish Tech Solutions collects, uses, safeguards and manages personal information under South Africa's POPIA.",
        "content": "privacy.html",
        "indexable": True,
    },
    {
        "file": "404.html",
        "title": "Page Not Found | Vish Tech Solutions",
        "desc": "The requested page could not be found.",
        "content": "404.html",
        "indexable": False,
    },
]

SCHEMA = """<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "ProfessionalService",
  "@id": "https://vishtechsolutions.com/#business",
  "name": "Vish Tech Solutions",
  "url": "https://vishtechsolutions.com/",
  "logo": "https://vishtechsolutions.com/assets/vishtech-logo-mark-clean.png",
  "email": "hr@vishtechsolutions.com",
  "telephone": "+27842143879",
  "address": {{
    "@type": "PostalAddress",
    "streetAddress": "Unit 46 Summerfields, 45 Third Road, Halfway Gardens",
    "addressLocality": "Midrand",
    "addressRegion": "Gauteng",
    "postalCode": "1682",
    "addressCountry": "ZA"
  }},
  "areaServed": "South Africa",
  "description": "IT consulting, cloud, software, cybersecurity and managed technology services."
}}
</script>"""

HEAD_TEMPLATE = """<!DOCTYPE html>
<html lang="en-ZA">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
{base_tag}<title>{title}</title>
<meta name="description" content="{desc}" />
<meta name="robots" content="{robots}" />
<meta property="og:title" content="{title}" />
<meta property="og:description" content="{desc}" />
<meta property="og:type" content="website" />
<meta property="og:url" content="{absolute_url}" />
<meta property="og:image" content="https://vishtechsolutions.com/assets/og-vishtech.jpg" />
<meta property="og:image:width" content="1200" />
<meta property="og:image:height" content="630" />
<meta property="og:image:alt" content="Vish Tech Solutions — practical IT consulting and technology services" />
<meta property="og:site_name" content="Vish Tech Solutions" />
<meta property="og:locale" content="en_ZA" />
<meta name="twitter:card" content="summary_large_image" />
<meta name="color-scheme" content="light dark" />
<meta name="theme-color" content="#061A26" />
<script>
(function () {{
  var theme = "light";
  try {{
    var savedTheme = localStorage.getItem("vishtech-theme");
    if (savedTheme === "light" || savedTheme === "dark") {{
      theme = savedTheme;
    }} else if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) {{
      theme = "dark";
    }}
  }} catch (error) {{}}
  document.documentElement.setAttribute("data-theme", theme);
  var themeColour = document.querySelector('meta[name="theme-color"]');
  if (themeColour) {{
    themeColour.setAttribute("content", theme === "light" ? "#F6F3EB" : "#061A26");
  }}
}})();
</script>
{canonical_tag}<link rel="sitemap" type="application/xml" href="/sitemap.xml" />
<link rel="icon" type="image/png" sizes="128x128" href="assets/favicon.png" />
<link rel="apple-touch-icon" sizes="180x180" href="assets/apple-touch-icon.png" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&amp;family=Plus+Jakarta+Sans:wght@400;500;600;700&amp;display=swap" />
<link rel="stylesheet" href="css/style.css?v=20260811-home7" />
{schema}
</head>
<body>
"""


header = read("header.html")
footer = read("footer.html")

root_path = Path(ROOT).resolve()
dist_path = DIST.resolve()
if dist_path.parent != root_path or dist_path.name != "dist":
    raise RuntimeError("Refusing to prepare an unexpected publish directory")
if dist_path.exists():
    shutil.rmtree(dist_path)
(dist_path / "assets").mkdir(parents=True)
(dist_path / "css").mkdir()
(dist_path / "js").mkdir()

for page in PAGES:
    page_url = "" if page["file"] == "index.html" else page["file"]
    absolute_url = SITE_URL + page_url
    indexable = page["indexable"]
    html = HEAD_TEMPLATE.format(
        title=escape(page["title"], quote=True),
        desc=escape(page["desc"], quote=True),
        robots="index,follow" if indexable else "noindex,follow",
        absolute_url=absolute_url,
        canonical_tag=(f'<link rel="canonical" href="{absolute_url}" />\n' if indexable else ""),
        base_tag=('<base href="/" />\n' if page["file"] == "404.html" else ""),
        schema=(SCHEMA.format() if indexable else ""),
    )
    html += header
    html += "\n  <main>\n"
    html += read(page["content"])
    html += "\n  </main>\n"
    html += footer
    html += "\n</body>\n</html>\n"
    output = os.path.join(ROOT, page["file"])
    with open(output, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(html)
    shutil.copy2(output, dist_path / page["file"])
    print("wrote", output)

indexable_urls = [
    SITE_URL + ("" if page["file"] == "index.html" else page["file"])
    for page in PAGES
    if page["indexable"]
]
sitemap = ['<?xml version="1.0" encoding="UTF-8"?>']
sitemap.append('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">')
for url in indexable_urls:
    sitemap.append(f"  <url><loc>{url}</loc></url>")
sitemap.append("</urlset>")
with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as handle:
    handle.write("\n".join(sitemap) + "\n")

robots = "User-agent: *\nAllow: /\n\nSitemap: https://vishtechsolutions.com/sitemap.xml\n"
with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8", newline="\n") as handle:
    handle.write(robots)

shutil.copy2(Path(ROOT) / "sitemap.xml", dist_path / "sitemap.xml")
shutil.copy2(Path(ROOT) / "robots.txt", dist_path / "robots.txt")
shutil.copy2(Path(ROOT) / "css" / "style.css", dist_path / "css" / "style.css")
shutil.copy2(Path(ROOT) / "js" / "main.js", dist_path / "js" / "main.js")
for asset_name in PUBLIC_ASSETS:
    shutil.copy2(Path(ROOT) / "assets" / asset_name, dist_path / "assets" / asset_name)

print("wrote sitemap.xml")
print("wrote robots.txt")
print("prepared", dist_path)
print("done")
