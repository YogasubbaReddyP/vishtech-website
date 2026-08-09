# Vish Tech Solutions website

Professional static website for Vish Tech Solutions, a South African IT consulting company.

## Pages

- `index.html` — company positioning, capabilities and consulting model
- `about.html` — company overview, registration details and principles
- `services.html` — service catalogue and engagement models
- `approach.html` — five-stage delivery process
- `contact.html` — company details and Netlify enquiry form
- `privacy.html` — POPIA privacy notice and data-subject contact details
- `404.html` — branded page-not-found experience
- `robots.txt` and `sitemap.xml` — search-engine discovery files

## Source structure

- `_parts/` contains the shared header, footer and page content.
- `css/style.css` contains the responsive visual system.
- `js/main.js` contains navigation and form behaviour.
- `assets/` contains the approved logo, favicons and social-sharing image.
- `build.py` regenerates the public pages and prepares the deploy-ready `dist/` folder.
- `verify_site.py` checks links, metadata, search files, assets, contact information and encoding.

Edit the relevant `_parts/*.html` file, then regenerate and validate the site:

```powershell
python build.py
python verify_site.py
```

## Deployment

The site is configured for Netlify with `netlify.toml`, which builds and publishes only the clean `dist/` output. Netlify Forms processes the contact form after deployment. Configure form notification emails in Netlify to deliver enquiries to `hr@vishtechsolutions.com`.
