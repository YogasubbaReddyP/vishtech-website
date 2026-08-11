from html import unescape
from pathlib import Path
from urllib.parse import urlsplit
import json
import re
import xml.etree.ElementTree as ET

from PIL import Image


ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
SITE_URL = "https://vishtechsolutions.com/"
INDEXABLE_PAGES = (
    "index.html",
    "about.html",
    "services.html",
    "approach.html",
    "contact.html",
    "privacy.html",
)
ERROR_PAGE = "404.html"
ALL_PAGES = INDEXABLE_PAGES + (ERROR_PAGE,)
PUBLIC_ASSETS = {
    "assets/apple-touch-icon.png": ((180, 180), 30_000),
    "assets/favicon.png": ((128, 128), 20_000),
    "assets/og-vishtech.jpg": ((1200, 630), 150_000),
    "assets/vishtech-logo-mark-clean.png": ((540, 640), 160_000),
    "assets/vishtech-logo-mark.webp": ((540, 640), 120_000),
}
PUBLIC_FILES = (
    set(ALL_PAGES)
    | set(PUBLIC_ASSETS)
    | {"robots.txt", "sitemap.xml", "css/style.css", "js/main.js"}
)
MOJIBAKE = ("\ufffd", "\u00c3", "\u00c2", "\u00e2\u0080")
ISSUES = []


def issue(location, message):
    ISSUES.append(f"{location}: {message}")


def first_match(pattern, text, flags=0):
    match = re.search(pattern, text, flags)
    return unescape(match.group(1).strip()) if match else None


root_pages = {page.name for page in ROOT.glob("*.html")}
if root_pages != set(ALL_PAGES):
    issue("site root", f"expected HTML pages {sorted(ALL_PAGES)}, found {sorted(root_pages)}")

titles = {}
descriptions = {}
page_text = {}

for page_name in ALL_PAGES:
    page = ROOT / page_name
    if not page.exists():
        issue(page_name, "page is missing")
        continue

    text = page.read_text(encoding="utf-8")
    page_text[page_name] = text
    if any(token in text for token in MOJIBAKE):
        issue(page_name, "possible character-encoding corruption")
    if '<html lang="en-ZA">' not in text:
        issue(page_name, "language must be en-ZA")
    if text.count("<main>") != 1 or text.count("</main>") != 1:
        issue(page_name, "must contain one main landmark")
    if len(re.findall(r"<h1\b", text, re.I)) != 1:
        issue(page_name, "must contain exactly one H1")
    if "assets/vishtech-logo-mark.webp" not in text:
        issue(page_name, "optimized logo is not referenced")
    if "https://wa.me/27842143879" not in text:
        issue(page_name, "WhatsApp contact link is missing")

    title = first_match(r"<title>(.*?)</title>", text, re.S | re.I)
    description = first_match(
        r'<meta\s+name="description"\s+content="([^"]+)"\s*/?>', text, re.I
    )
    robots = first_match(
        r'<meta\s+name="robots"\s+content="([^"]+)"\s*/?>', text, re.I
    )
    canonical = first_match(
        r'<link\s+rel="canonical"\s+href="([^"]+)"\s*/?>', text, re.I
    )
    titles[page_name] = title
    descriptions[page_name] = description

    if not title or not description:
        issue(page_name, "title or meta description is missing")
    for required_og in (
        'property="og:image:width" content="1200"',
        'property="og:image:height" content="630"',
        'property="og:image:alt"',
        'property="og:locale" content="en_ZA"',
    ):
        if required_og not in text:
            issue(page_name, f"missing {required_og}")

    scripts = re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', text, re.S | re.I
    )
    if page_name in INDEXABLE_PAGES:
        expected_url = SITE_URL + ("" if page_name == "index.html" else page_name)
        if robots != "index,follow":
            issue(page_name, "indexable page has incorrect robots directive")
        if canonical != expected_url:
            issue(page_name, f"canonical should be {expected_url}")
        if len(scripts) != 1:
            issue(page_name, "must contain one JSON-LD business record")
        else:
            try:
                schema = json.loads(scripts[0])
                if schema.get("@id") != f"{SITE_URL}#business":
                    issue(page_name, "business schema @id is incorrect")
                if schema.get("logo") != f"{SITE_URL}assets/vishtech-logo-mark-clean.png":
                    issue(page_name, "business schema logo is incorrect")
            except json.JSONDecodeError as exc:
                issue(page_name, f"JSON-LD is invalid: {exc}")
    else:
        if robots != "noindex,follow":
            issue(page_name, "404 page must use noindex,follow")
        if canonical is not None:
            issue(page_name, "404 page must not have a canonical URL")
        if '<base href="/" />' not in text:
            issue(page_name, "404 page needs a root base URL for nested missing paths")
        if scripts:
            issue(page_name, "404 page should not include business JSON-LD")

    for reference in re.findall(r'(?:href|src)="([^"]+)"', text, re.I):
        reference = unescape(reference)
        parsed = urlsplit(reference)
        if parsed.scheme or reference.startswith(("//", "#")):
            continue
        local_path = parsed.path
        if not local_path:
            continue
        target = ROOT / local_path.lstrip("/")
        if not target.exists():
            issue(page_name, f"local reference does not exist: {reference}")

if len(set(titles.values())) != len(titles):
    issue("metadata", "page titles must be unique")
if len(set(descriptions.values())) != len(descriptions):
    issue("metadata", "meta descriptions must be unique")
if titles.get("services.html") != "Services | Vish Tech Solutions":
    issue("services.html", "browser-tab title was not shortened")

all_text = "\n".join(page_text.values())
for required in (
    "hr@vishtechsolutions.com",
    "+27 84 214 3879",
    "2023 / 160398 / 07",
    "Unit 46 Summerfields",
):
    if required not in all_text:
        issue("company details", f"missing {required}")
for retired_asset in (
    "vishtech-logo-mark.svg",
    "vishtech-logo.svg",
    "vishtech-logo-mark-v2.png",
    "vishtech-logo-mark.png",
):
    if retired_asset in all_text:
        issue("assets", f"retired asset is still referenced: {retired_asset}")

contact = page_text.get("contact.html", "")
for icon in ("✉", "☎", "⌖"):
    if icon not in contact:
        issue("contact.html", f"contact icon is missing: {icon}")
if '<option value="" selected>Choose an area</option>' not in contact:
    issue("contact.html", "area-of-interest field must begin with an optional blank choice")
if contact and contact.find('class="form-note"') > contact.find('type="submit"'):
    issue("contact.html", "privacy collection notice must appear before submit")

services = page_text.get("services.html", "")
home = page_text.get("index.html", "")
if services.count('class="service-symbol') < 6 or home.count('class="service-symbol') < 6:
    issue("service icons", "service icons must appear on both Home and Services")
if home.count('class="delivery-step"') != 3 or 'class="delivery-board"' not in home:
    issue("index.html", "home hero must present the three-stage delivery model")
if "hero-logo-wrap" in home or "orbit-card" in home:
    issue("index.html", "retired centre-logo hero treatment is still present")
header_part = (ROOT / "_parts" / "header.html").read_text(encoding="utf-8")
if "Start a conversation" in header_part:
    issue("header", "duplicate conversation call-to-action must not appear in the shared header")

privacy = page_text.get("privacy.html", "")
for required in (
    "Information Regulator of South Africa",
    "POPIAComplaints@inforegulator.org.za",
    "Netlify, Inc.",
    "submitting an enquiry is voluntary",
):
    if required.lower() not in privacy.lower():
        issue("privacy.html", f"privacy disclosure is missing: {required}")
if "local storage" not in privacy.lower() or "light or dark mode" not in privacy.lower():
    issue("privacy.html", "theme-preference storage disclosure is missing")

if all_text.count('class="theme-toggle"') != len(ALL_PAGES):
    issue("theme", "theme toggle must appear exactly once on every public page")
main_js = (ROOT / "js" / "main.js").read_text(encoding="utf-8")
if "vishtech-theme" not in main_js or "data-theme" not in main_js:
    issue("theme", "saved light/dark theme behaviour is missing")

css = (ROOT / "css" / "style.css").read_text(encoding="utf-8")
if css.count("{") != css.count("}"):
    issue("css/style.css", "block braces are unbalanced")
if "@import" in css:
    issue("css/style.css", "web-font import should be declared in the HTML head")

expected_urls = {
    SITE_URL + ("" if page == "index.html" else page) for page in INDEXABLE_PAGES
}
try:
    sitemap_root = ET.parse(ROOT / "sitemap.xml").getroot()
    namespace = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    sitemap_urls = [
        element.text.strip()
        for element in sitemap_root.findall(f"{namespace}url/{namespace}loc")
        if element.text
    ]
    if len(sitemap_urls) != len(set(sitemap_urls)) or set(sitemap_urls) != expected_urls:
        issue("sitemap.xml", f"URLs do not exactly match indexable canonicals: {sitemap_urls}")
    if f"{SITE_URL}{ERROR_PAGE}" in sitemap_urls:
        issue("sitemap.xml", "404 page must not be listed")
except (ET.ParseError, OSError) as exc:
    issue("sitemap.xml", f"cannot parse sitemap: {exc}")

robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
if "User-agent: *" not in robots or "Allow: /" not in robots:
    issue("robots.txt", "crawler access directives are missing")
if f"Sitemap: {SITE_URL}sitemap.xml" not in robots:
    issue("robots.txt", "production sitemap location is missing")

for relative_path, (expected_size, max_bytes) in PUBLIC_ASSETS.items():
    asset = ROOT / relative_path
    if not asset.exists():
        issue(relative_path, "production asset is missing")
        continue
    if asset.stat().st_size > max_bytes:
        issue(relative_path, f"asset exceeds {max_bytes:,} bytes")
    try:
        with Image.open(asset) as image:
            if image.size != expected_size:
                issue(relative_path, f"expected {expected_size}, found {image.size}")
            if relative_path.endswith(("favicon.png", "mark-clean.png", "mark.webp")):
                if "A" not in image.getbands() and "transparency" not in image.info:
                    issue(relative_path, "transparent background is missing")
            image.verify()
    except OSError as exc:
        issue(relative_path, f"image cannot be decoded: {exc}")

if not DIST.exists():
    issue("dist", "publish directory is missing; run build.py")
else:
    actual_public_files = {
        path.relative_to(DIST).as_posix() for path in DIST.rglob("*") if path.is_file()
    }
    if actual_public_files != PUBLIC_FILES:
        issue(
            "dist",
            f"public file set mismatch; extra={sorted(actual_public_files - PUBLIC_FILES)}, "
            f"missing={sorted(PUBLIC_FILES - actual_public_files)}",
        )
    for relative_path in PUBLIC_FILES & actual_public_files:
        source = ROOT / relative_path
        deployed = DIST / relative_path
        if not source.exists() or source.read_bytes() != deployed.read_bytes():
            issue("dist", f"publish copy is stale: {relative_path}")

netlify = (ROOT / "netlify.toml").read_text(encoding="utf-8")
if 'command = "python build.py"' not in netlify or 'publish = "dist"' not in netlify:
    issue("netlify.toml", "Netlify must build and publish the clean dist directory")

if ISSUES:
    raise AssertionError("\n" + "\n".join(f"- {item}" for item in ISSUES))

print(
    "Validated 7 pages, metadata, local links, POPIA notice, WhatsApp, icons, "
    "robots, sitemap, production images and clean dist output."
)
