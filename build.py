import os
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(ROOT, "_parts")

FAVICON_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 340 320'>"
    "<rect width='340' height='320' fill='#0E1626'/>"
    "<path d='M60,90 L170,290 L280,90' stroke='#E7C77D' stroke-width='46' "
    "fill='none' stroke-linecap='round' stroke-linejoin='round'/>"
    "<path d='M95,112 L245,112' stroke='#D46A4F' stroke-width='38' stroke-linecap='round'/>"
    "<path d='M170,106 L170,272' stroke='#D46A4F' stroke-width='38' stroke-linecap='round'/>"
    "</svg>"
)
FAVICON_HREF = "data:image/svg+xml," + quote(FAVICON_SVG)

def read(name):
    with open(os.path.join(PARTS, name), encoding="utf-8") as f:
        return f.read()

header = read("header.html")
footer = read("footer.html")

PAGES = [
    {
        "file": "index.html",
        "title": "Vish Tech Solutions | IT Consulting & Managed Services",
        "desc": "Vish Tech Solutions provides IT consulting, cloud infrastructure, software development, cybersecurity and managed IT support for growing businesses.",
        "content": "home.html",
    },
    {
        "file": "about.html",
        "title": "About Us | Vish Tech Solutions",
        "desc": "Learn about Vish Tech Solutions — a senior, accountable IT consulting team serving small and mid-sized businesses.",
        "content": "about.html",
    },
    {
        "file": "services.html",
        "title": "Services | Vish Tech Solutions",
        "desc": "IT consulting, cloud & infrastructure, software development, cybersecurity, managed IT and digital transformation services.",
        "content": "services.html",
    },
    {
        "file": "approach.html",
        "title": "Our Approach | Vish Tech Solutions",
        "desc": "How Vish Tech Solutions runs every engagement: Discover, Design, Build, Deploy, Support.",
        "content": "approach.html",
    },
    {
        "file": "contact.html",
        "title": "Contact Us | Vish Tech Solutions",
        "desc": "Send Vish Tech Solutions an enquiry or reach us by phone or email. We reply within one business day.",
        "content": "contact.html",
    },
]

HEAD_TMPL = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{title}</title>
<meta name="description" content="{desc}" />
<meta property="og:title" content="{title}" />
<meta property="og:description" content="{desc}" />
<meta property="og:type" content="website" />
<meta property="og:url" content="https://vishtechsolutions.com/" />
<link rel="icon" href="{favicon}" />
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="css/style.css" />
</head>
<body>
"""

FOOT_TMPL = """</body>
</html>
"""

for page in PAGES:
    content = read(page["content"])
    html = HEAD_TMPL.format(title=page["title"], desc=page["desc"], favicon=FAVICON_HREF)
    html += header
    html += "\n  <main>\n"
    html += content
    html += "\n  </main>\n"
    html += footer
    html += FOOT_TMPL
    out_path = os.path.join(ROOT, page["file"])
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", out_path)

print("done")
