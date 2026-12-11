# Portfolio website

A dependency-free single-page portfolio (HTML/CSS/JS) with **light/dark themes**, **English/Arabic (RTL)**, scroll animations and full SEO. Both languages are pre-rendered (`/` and `/ar/`), so search engines index complete HTML. In the browser, `static/js/main.js` switches language in place (no reload, View Transitions), plus theme, counters, typing, filters and more.

```text
content/en.json, content/ar.json   ← all text (edit here)
static/                            ← CSS, JS, brand icons (inlined at build time)
public/                            ← files copied verbatim to the site root (OG images, PNG icons)
build.py                           ← renders dist/ (pages, sitemap.xml, robots.txt, manifest, 404, favicon)
tools/test.mjs                     ← end-to-end checks in headless Edge/Chrome
tools/og.html, tools/icon.html     ← sources for the social-share images and app icons
```

## Build & preview

```bash
python build.py                          # SITE_URL defaults to https://ak4m410x01.vercel.app
SITE_URL=https://your-domain.com python build.py
cd dist && python -m http.server 8765    # open http://127.0.0.1:8765/
```

## Test

```bash
node tools/test.mjs http://127.0.0.1:8765/ test-output            # checks + screen-by-screen screenshots (~10 min)
SHOTS=0 node tools/test.mjs http://127.0.0.1:8765/ test-output    # checks only (~1 min)
```

The test checks SEO tags, structured data, theme toggle and persistence, the in-place language switch with Back/Forward, project and skill filters, the mobile menu, horizontal overflow (desktop and mobile, EN and AR), static assets, and that there are no console errors or failed requests. It also saves screenshots.

## Deploy

- **Vercel:** create a project with *Root Directory* = `website`. `vercel.json` serves the prebuilt `dist/` with clean URLs and security headers.
- **GitHub Pages / Netlify / any static host:** publish the `dist/` folder.

After deploying, submit `https://<your-domain>/sitemap.xml` in Google Search Console and Bing Webmaster Tools.
