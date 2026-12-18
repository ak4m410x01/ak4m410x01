#!/usr/bin/env python3
"""
Static builder for the portfolio SPA.

  python build.py                      # builds into ./dist
  SITE_URL=https://example.com python build.py

Content lives in content/<lang>.json; every language is pre-rendered to its own
URL (/, /ar/) so search engines index full HTML, and static/js/main.js turns the
result into a single-page app (in-place language switch, theme, animations).
"""
import html, json, os, re, shutil, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
SITE_URL = os.environ.get("SITE_URL", "https://ak4m410x01.vercel.app").rstrip("/")
LANGS = ["en", "ar"]
TODAY = datetime.date.today().isoformat()

PERSON = {
    "github": "https://github.com/ak4m410x01",
    "linkedin": "https://linkedin.com/in/ak4m410x01",
    "email": "abdullah.kamal0x01@gmail.com",
    "outlook": "abdullah.kamal0x01@outlook.com",
    "whatsapp": "http://wa.me/201040534161",
    "telegram": "https://t.me/ak4m410x01",
    "leetcode": "https://leetcode.com/ak4m410x01/",
    "codeforces": "https://codeforces.com/profile/ak4m410x01",
    "notion": "https://ak4m410x01.notion.site/Portfolio-27e4b16f264280ea9e3dcc880c060ca1",
    "resume": "https://drive.google.com/file/d/1tCi71RwozvA6SH-KT-XtZad9-Rx9alqv/view",
    "website": "https://ak4m410x01.vercel.app",
}

e = lambda s: html.escape(str(s), quote=True)


# ------------------------------------------------------------------ icons
def brand(name):
    svg = (ROOT / "static" / "icons" / f"{name}.svg").read_text(encoding="utf-8")
    d = re.search(r' d="([^"]+)"', svg).group(1)
    return f'<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="{d}"/></svg>'


def line(paths):
    return ('<svg class="i" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{paths}</svg>')


ICON = {
    "github": brand("github"), "linkedin": brand("linkedin"), "leetcode": brand("leetcode"),
    "codeforces": brand("codeforces"), "whatsapp": brand("whatsapp"), "telegram": brand("telegram"),
    "gmail": brand("gmail"), "notion": brand("notion"), "drive": brand("googledrive"),
    "mail": line('<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>'),
    "globe": line('<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 0 1 0 20 15 15 0 0 1 0-20"/>'),
    "download": line('<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3"/>'),
    "sun": line('<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>'),
    "moon": line('<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>'),
    "menu": line('<path d="M4 6h16M4 12h16M4 18h16"/>'),
    "up": line('<path d="m18 15-6-6-6 6"/>'),
    "pin": line('<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>'),
    "briefcase": line('<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>'),
    "copy": line('<rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>'),
    "lang": line('<path d="m5 8 6 6M4 14l6-6 2-3M2 5h12M7 2h1M22 22l-5-10-5 10M14 18h6"/>'),
    "ext": line('<path d="M15 3h6v6M10 14 21 3M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>'),
    "chev": line('<path d="m6 9 6 6 6-6"/>'),
    "send": line('<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>'),
    "search": line('<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>'),
}

SOCIALS = [
    ("GitHub", PERSON["github"], "github"),
    ("LinkedIn", PERSON["linkedin"], "linkedin"),
    ("Gmail", "mailto:" + PERSON["email"], "gmail"),
    ("Outlook", "mailto:" + PERSON["outlook"], "mail"),
    ("WhatsApp", PERSON["whatsapp"], "whatsapp"),
    ("Telegram", PERSON["telegram"], "telegram"),
    ("LeetCode", PERSON["leetcode"], "leetcode"),
    ("Codeforces", PERSON["codeforces"], "codeforces"),
    ("Notion Portfolio", PERSON["notion"], "notion"),
    ("Website", PERSON["website"], "globe"),
]


def ext(href):
    return "" if href.startswith(("mailto:", "#")) else ' target="_blank" rel="noopener noreferrer"'


# ------------------------------------------------------------------ sections
def section_head(eyebrow, title, sid):
    return (f'<header class="sec-head reveal"><p class="eyebrow">{e(eyebrow)}</p>'
            f'<h2 id="{sid}-title">{e(title)}</h2></header>')


def hero(c, P):
    h = c["hero"]
    socials = "".join(
        f'<a class="soc" href="{e(u)}"{ext(u)} aria-label="{e(n)}" title="{e(n)}">{ICON[i]}</a>'
        for n, u, i in SOCIALS)
    typing = e(json.dumps(h["typing"], ensure_ascii=False))
    code = f'''<pre class="code" dir="ltr" aria-hidden="true"><code><span class="k">public record</span> <span class="t">Engineer</span>(
  <span class="t">string</span> Name     = <span class="s">"Abdullah Kamal"</span>,
  <span class="t">string</span> Role     = <span class="s">"Senior Software Engineer"</span>,
  <span class="t">string</span>[] Stack  = [<span class="s">".NET"</span>, <span class="s">"React"</span>, <span class="s">"Azure"</span>],
  <span class="t">int</span>    Years    = <span class="n">3</span>,
  <span class="t">bool</span>   OpenToWork = <span class="k">true</span>);</code></pre>'''
    return f'''
<section id="home" class="hero" aria-labelledby="hero-name">
  <div class="container hero-grid">
    <div class="hero-copy">
      <p class="badge reveal"><span class="dot"></span>{e(h["badge"])}</p>
      <p class="greet reveal">{e(h["greeting"])} 👋</p>
      <h1 id="hero-name" class="name reveal">{e(h["name"])}</h1>
      <p class="role reveal">{e(h["title"])}</p>
      <p class="typing reveal" aria-live="off">{e(h["typingPrefix"])} <span class="type" data-words="{typing}">{e(h["typing"][0])}</span><span class="caret" aria-hidden="true"></span></p>
      <p class="summary reveal">{e(h["summary"])}</p>
      <div class="cta reveal">
        <a class="btn primary magnetic" href="{e(PERSON["resume"])}" target="_blank" rel="noopener noreferrer">{ICON["download"]}<span>{e(h["ctaPrimary"])}</span></a>
        <a class="btn ghost magnetic" href="#contact">{ICON["send"]}<span>{e(h["ctaSecondary"])}</span></a>
      </div>
      <div class="meta reveal">
        <span>{ICON["pin"]}{e(h["location"])}</span>
        <span>{ICON["briefcase"]}{e(h["currently"])}</span>
      </div>
      <nav class="socials reveal" aria-label="Social links">{socials}</nav>
    </div>
    <div class="hero-art reveal" aria-hidden="true">
      <div class="avatar"><span>AK</span></div>
      <span class="chip-float c1">C#</span><span class="chip-float c2">.NET</span>
      <span class="chip-float c3">React</span><span class="chip-float c4">Docker</span>
      <div class="code-card spotlight">
        <div class="code-bar"><i></i><i></i><i></i><span>Engineer.cs</span></div>
        {code}
      </div>
    </div>
  </div>
  <a class="scroll-cue" href="#about" aria-label="{e(c["ui"]["nav"]["about"])}"><span></span></a>
</section>'''


def stats(c):
    items = "".join(f'''
    <li class="stat reveal spotlight">
      <strong class="num" data-count="{s["value"]}" data-decimals="{s.get("decimals", 0)}" data-prefix="{e(s.get("prefix", ""))}" data-suffix="{e(s.get("suffix", ""))}">{e(s.get("prefix", ""))}{s["value"]:,}{e(s.get("suffix", ""))}</strong>
      <span class="lbl">{e(s["label"])}</span><span class="sub">{e(s["sub"])}</span>
    </li>''' for s in c["stats"])
    return f'<section class="stats-wrap" aria-label="Impact"><ul class="container stats">{items}</ul></section>'


def about(c):
    a = c["about"]
    facts = "".join(f'<div><dt>{e(f["k"])}</dt><dd>{e(f["v"])}</dd></div>' for f in a["facts"])
    bring = "".join(f'''<li class="card reveal spotlight"><span class="emoji" aria-hidden="true">{f["icon"]}</span>
      <h4>{e(f["title"])}</h4><p>{e(f["text"])}</p></li>''' for f in a["bring"])
    return f'''
<section id="about" class="section" aria-labelledby="about-title">
  <div class="container">
    {section_head(a["eyebrow"], a["title"], "about")}
    <div class="about-grid">
      <p class="lead reveal">{a["lead"]}</p>
      <dl class="facts card reveal">{facts}</dl>
    </div>
    <h3 class="sub-title reveal">{e(a["bringTitle"])}</h3>
    <ul class="grid g4">{bring}</ul>
    <figure class="quote reveal">
      <figcaption>🚀 {e(a["philosophyTitle"])}</figcaption>
      <blockquote><p>“{e(a["philosophy"])}”</p></blockquote>
    </figure>
  </div>
</section>'''


def skills(c, ui):
    s = c["skills"]
    cards = "".join(f'''
      <li class="card skill reveal spotlight">
        <div class="skill-top"><h3>{e(k["title"])}</h3><span class="lvl">{e(k["level"])}</span></div>
        <div class="bar" role="img" aria-label="{e(k["title"])}: {e(k["level"])}"><span style="--w:{k["pct"]}%"></span></div>
        <p>{e(k["text"])}</p>
        <ul class="tags">{"".join(f"<li>{e(t)}</li>" for t in k["tags"])}</ul>
      </li>''' for k in s["cards"])
    groups = "".join(f'''
      <div class="group reveal"><h4>{e(g["name"])}</h4>
        <ul class="chips">{"".join(f"<li>{e(i)}</li>" for i in g["items"])}</ul></div>''' for g in s["groups"])
    ph = "Filter skills… e.g. Redis" if c["lang"] == "en" else "ابحث في المهارات… مثل Redis"
    return f'''
<section id="skills" class="section alt" aria-labelledby="skills-title">
  <div class="container">
    {section_head(s["eyebrow"], s["title"], "skills")}
    <ul class="grid g2">{cards}</ul>
    <div class="all-skills card reveal">
      <div class="all-head"><h3>{e(s["allTitle"])}</h3>
        <label class="search">{ICON["search"]}<input type="search" data-skill-filter placeholder="{e(ph)}" aria-label="{e(ph)}" dir="auto"></label>
      </div>
      {groups}
    </div>
  </div>
</section>'''


def experience(c):
    x = c["experience"]
    items = "".join(f'''
      <li class="tl-item reveal">
        <span class="tl-dot{' live' if it.get("current") else ''}" aria-hidden="true"></span>
        <article class="card spotlight">
          <header>
            <p class="period" dir="ltr">{e(it["period"])}</p>
            <h3>{e(it["role"])} <span class="at">@ {e(it["company"])}</span></h3>
            <p class="loc">{ICON["pin"]}{e(it["location"])}</p>
          </header>
          <p class="headline"><strong>{e(it["headline"])}</strong> — {e(it["summary"])}</p>
          <ul class="bullets">{"".join(f"<li>{e(b)}</li>" for b in it["bullets"])}</ul>
        </article>
      </li>''' for it in x["items"])
    return f'''
<section id="experience" class="section" aria-labelledby="experience-title">
  <div class="container narrow">
    {section_head(x["eyebrow"], x["title"], "experience")}
    <ol class="timeline">{items}</ol>
  </div>
</section>'''


def projects(c, ui):
    p = c["projects"]
    filters = f'<button class="pill active" data-filter="*" aria-pressed="true">{e(ui["all"])}</button>' + "".join(
        f'<button class="pill" data-filter="{e(f)}" aria-pressed="false">{e(f)}</button>' for f in p["filters"])
    cards = "".join(f'''
      <li class="card project reveal spotlight" data-tags="{e("|".join(it["stack"]))}">
        <div class="p-top"><span class="emoji" aria-hidden="true">{it["icon"]}</span>
          <a class="p-link" href="{e(it["url"])}" target="_blank" rel="noopener noreferrer" aria-label="{e(ui["viewRepo"])}: {e(it["name"])}">{ICON["github"]}</a></div>
        <h3><a href="{e(it["url"])}" target="_blank" rel="noopener noreferrer">{e(it["name"])}</a></h3>
        <p class="p-sub">{e(it["subtitle"])} · <span dir="ltr">{e(it["period"])}</span></p>
        <p class="p-result">{e(it["result"])}</p>
        <ul class="tags">{"".join(f"<li>{e(t)}</li>" for t in it["stack"])}</ul>
        <details><summary>{e(ui["details"])} {ICON["chev"]}</summary>
          <ul class="bullets">{"".join(f"<li>{e(b)}</li>" for b in it["bullets"])}</ul></details>
      </li>''' for it in p["items"])
    return f'''
<section id="projects" class="section alt" aria-labelledby="projects-title">
  <div class="container">
    {section_head(p["eyebrow"], p["title"], "projects")}
    <div class="filters reveal" role="group" aria-label="Filter projects">{filters}</div>
    <ul class="grid g3 projects">{cards}</ul>
    <p class="insight reveal">💡 {p["insight"]}</p>
  </div>
</section>'''


def achievements(c):
    a = c["achievements"]

    def col(title, items):
        lis = "".join(f'''<li class="ach reveal"><span class="emoji" aria-hidden="true">{i["icon"]}</span><div>
            <h4>{e(i["title"])}</h4><p class="org">{e(i["org"])}{f' · <span dir="ltr">{e(i["date"])}</span>' if i["date"] else ""}</p>
            <p>{e(i["text"])}</p></div></li>''' for i in items)
        return f'<div class="card col spotlight"><h3>{e(title)}</h3><ul>{lis}</ul></div>'

    return f'''
<section id="achievements" class="section" aria-labelledby="achievements-title">
  <div class="container">
    {section_head(a["eyebrow"], a["title"], "achievements")}
    <div class="grid g3 ach-grid">
      {col(a["awardsTitle"], a["awards"])}
      {col(a["eduTitle"], a["education"])}
      {col(a["communityTitle"], a["community"])}
    </div>
  </div>
</section>'''


def excellence(c):
    x = c["excellence"]
    items = "".join(f'''<li class="card reveal spotlight"><span class="emoji" aria-hidden="true">{i["icon"]}</span>
      <h3>{e(i["title"])}</h3><p>{e(i["text"])}</p></li>''' for i in x["items"])
    return f'''
<section id="excellence" class="section alt" aria-labelledby="excellence-title">
  <div class="container">
    {section_head(x["eyebrow"], x["title"], "excellence")}
    <ul class="grid g4 excel">{items}</ul>
  </div>
</section>'''


def contact(c, ui):
    k = c["contact"]
    lst = lambda items: "".join(f'<li><strong>{e(i["t"])}</strong><span>{e(i["d"])}</span></li>' for i in items)
    cards = [
        (k["emailLabel"], PERSON["email"], "mailto:" + PERSON["email"], "gmail"),
        ("LinkedIn", "in/ak4m410x01", PERSON["linkedin"], "linkedin"),
        ("WhatsApp", "+20 104 053 4161", PERSON["whatsapp"], "whatsapp"),
        ("Telegram", "@ak4m410x01", PERSON["telegram"], "telegram"),
    ]
    ccards = "".join(f'''<a class="c-card card reveal spotlight" href="{e(h)}"{ext(h)}>
        <span class="c-ic">{ICON[i]}</span><span><small>{e(t)}</small><b dir="ltr">{e(v)}</b></span></a>''' for t, v, h, i in cards)
    form = f'''
      <form class="contact-form card reveal spotlight" data-contact-form novalidate data-error="{e(k["formError"])}" data-sending="{e(k["formSending"])}" data-success="{e(k["formSuccess"])}" data-subject-default="{e(k["formSubjectDefault"])}">
        <div class="form-head">
          <h3>{e(k["formTitle"])}</h3>
          <p class="muted">{e(PERSON["email"])}</p>
        </div>
        <div class="form-grid">
          <label class="field"><span>{e(k["formName"])}</span><input type="text" name="name" autocomplete="name" required placeholder="{e(k["formName"])}"></label>
          <label class="field"><span>{e(k["formEmail"])}</span><input type="email" name="email" autocomplete="email" required placeholder="{e(k["formEmail"])}" dir="ltr"></label>
        </div>
        <label class="field"><span>{e(k["formSubject"])}</span><input type="text" name="subject" required placeholder="{e(k["formSubject"])}" value="{e(k["formSubjectDefault"])}"></label>
        <label class="field"><span>{e(k["formMessage"])}</span><textarea name="message" rows="5" required placeholder="{e(k["formMessage"])}"></textarea></label>
        <div class="form-actions">
          <button class="btn primary magnetic" type="submit">{ICON["send"]}<span>{e(k["formSend"])}</span></button>
          <p class="form-status" data-form-status aria-live="polite"></p>
        </div>
      </form>'''
    return f'''
<section id="contact" class="section" aria-labelledby="contact-title">
  <div class="container">
    {section_head(k["eyebrow"], k["title"], "contact")}
    <p class="lead center reveal">{e(k["intro"])}</p>
    <div class="contact-layout">
      <div class="contact-main">
        {form}
      </div>
      <div class="contact-side">
        <div class="contact-cards">{ccards}</div>
        <div class="cta reveal">
          <a class="btn ghost magnetic" href="{e(PERSON["resume"])}" target="_blank" rel="noopener noreferrer">{ICON["download"]}<span>{e(c["hero"]["ctaPrimary"])}</span></a>
          <button class="btn ghost magnetic" type="button" data-copy="{e(PERSON["email"])}">{ICON["copy"]}<span>{e(ui["copyEmail"])}</span></button>
        </div>
      </div>
    </div>
    <div class="grid g2 lists">
      <div class="card reveal spotlight"><h3>?? {e(k["exploringTitle"])}</h3><ul class="kv">{lst(k["exploring"])}</ul></div>
      <div class="card reveal spotlight"><h3>? {e(k["openTitle"])}</h3><ul class="kv">{lst(k["open"])}</ul></div>
    </div>
    <p class="langs reveal">?? <strong>{e(k["languagesTitle"])}:</strong> {e(k["languages"])}</p>
    <p class="closing reveal"><em>?? {e(k["quote"])}</em></p>
  </div>
</section>'''

# ------------------------------------------------------------------ SEO
def json_ld(c, url, other):
    knows = [k["title"] for k in c["skills"]["cards"]] + ["C#", ".NET", "ASP.NET Core", "React", "Next.js", "TypeScript",
              "Entity Framework Core", "SQL Server", "PostgreSQL", "Redis", "Docker", "Kubernetes", "Azure", "AWS",
              "Clean Architecture", "CQRS", "Microservices", "Domain-Driven Design"]
    person = {
        "@type": "Person", "@id": SITE_URL + "/#person",
        "name": c["hero"]["name"], "alternateName": ["Abdullah Kamal", "عبدالله كمال", "ak4m410x01"],
        "url": url, "image": f"{SITE_URL}/{c['meta']['ogImage']}",
        "jobTitle": "Senior Software Engineer", "description": c["meta"]["description"],
        "email": "mailto:" + PERSON["email"],
        "address": {"@type": "PostalAddress", "addressLocality": "Cairo", "addressCountry": "EG"},
        "nationality": {"@type": "Country", "name": "Egypt"},
        "worksFor": {"@type": "Organization", "name": "National Quality Stores Foundation"},
        "alumniOf": [{"@type": "CollegeOrUniversity", "name": "Sohag University — Faculty of Computers and AI"},
                     {"@type": "EducationalOrganization", "name": "Digital Egypt Pioneers Initiative (DEPI)"}],
        "award": ["ICPC ECPC 2022 — Rank #21 of 300+ teams"],
        "knowsAbout": list(dict.fromkeys(knows)),
        "knowsLanguage": ["ar", "en"],
        "sameAs": [PERSON[k] for k in ("github", "linkedin", "leetcode", "codeforces", "notion", "telegram")],
    }
    data = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": SITE_URL + "/#website", "url": SITE_URL + "/", "name": "Abdullah Kamal",
         "inLanguage": ["en", "ar"], "publisher": {"@id": SITE_URL + "/#person"}},
        {"@type": "ProfilePage", "@id": url + "#profile", "url": url, "name": c["meta"]["title"],
         "inLanguage": c["lang"], "isPartOf": {"@id": SITE_URL + "/#website"}, "dateModified": TODAY,
         "mainEntity": {"@id": SITE_URL + "/#person"},
         "workTranslation" if c["lang"] == "en" else "translationOfWork": {"@id": other + "#profile"}},
        person,
    ]}
    return json.dumps(data, ensure_ascii=False, indent=1)


def page(c, other):
    lang, ui, m = c["lang"], c["ui"], c["meta"]
    P = "" if lang == "en" else "../"           # relative prefix to site root
    url = SITE_URL + c["path"]
    other_url = SITE_URL + other["path"]
    other_href = "ar/" if lang == "en" else "../"
    home_href = "./"
    nav = "".join(f'<li><a href="#{k}" data-nav="{k}">{e(v)}</a></li>' for k, v in ui["nav"].items())
    alt_links = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE_URL}{"/" if l == "en" else "/ar/"}">' for l in LANGS)
    year = datetime.date.today().year
    return f'''<!DOCTYPE html>
<html lang="{lang}" dir="{c["dir"]}" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(m["title"])}</title>
<meta name="description" content="{e(m["description"])}">
<meta name="keywords" content="{e(m["keywords"])}">
<meta name="author" content="Abdullah Kamal">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<link rel="canonical" href="{url}">
{alt_links}
<link rel="alternate" hreflang="x-default" href="{SITE_URL}/">
<meta property="og:type" content="profile">
<meta property="og:site_name" content="Abdullah Kamal">
<meta property="og:title" content="{e(m["title"])}">
<meta property="og:description" content="{e(m["description"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE_URL}/{m["ogImage"]}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(m["ogAlt"])}">
<meta property="og:locale" content="{c["locale"]}">
<meta property="og:locale:alternate" content="{other["locale"]}">
<meta property="profile:first_name" content="Abdullah">
<meta property="profile:last_name" content="Kamal">
<meta property="profile:username" content="ak4m410x01">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(m["title"])}">
<meta name="twitter:description" content="{e(m["description"])}">
<meta name="twitter:image" content="{SITE_URL}/{m["ogImage"]}">
<meta name="twitter:image:alt" content="{e(m["ogAlt"])}">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#f7f8fc">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0a0d14">
<meta name="color-scheme" content="dark light">
<meta name="format-detection" content="telephone=no">
<link rel="icon" href="{P}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{P}apple-touch-icon.png">
<link rel="manifest" href="{P}manifest.webmanifest">
<link rel="sitemap" type="application/xml" href="{P}sitemap.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap">
<link rel="stylesheet" href="{P}static/css/style.css">
<script>(function(){{try{{var t=localStorage.getItem("theme");if(!t)t=matchMedia("(prefers-color-scheme: light)").matches?"light":"dark";document.documentElement.dataset.theme=t}}catch(_){{}}document.documentElement.classList.add("js");setTimeout(function(){{if(!window.__ak)document.documentElement.classList.remove("js")}},3500)}})()</script>
<script src="{P}static/js/main.js" defer></script>
<script type="application/ld+json">
{json_ld(c, url, other_url)}
</script>
</head>
<body>
<a class="skip" href="#main">{e(ui["skip"])}</a>
<div class="progress" aria-hidden="true"></div>
<div class="bg" aria-hidden="true"><i class="blob b1"></i><i class="blob b2"></i><i class="blob b3"></i><i class="grid-bg"></i></div>
<header class="nav" data-nav-bar>
  <div class="container nav-in">
    <a class="logo" href="{home_href}#home" aria-label="{e(c["hero"]["name"])}"><span>AK</span><b>{e(c["hero"]["name"])}</b></a>
    <nav aria-label="Primary"><ul class="links" id="nav-links">{nav}</ul></nav>
    <div class="actions">
      <a class="icon-btn lang-btn" href="{other_href}" hreflang="{other["lang"]}" lang="{other["lang"]}" data-lang-switch aria-label="{e(ui["langToggleLabel"])}" title="{e(ui["langToggleLabel"])}">{ICON["lang"]}<span>{e(ui["langToggle"])}</span></a>
      <button class="icon-btn" type="button" data-theme-toggle aria-label="{e(ui["themeToggle"])}" title="{e(ui["themeToggle"])}"><span class="sun">{ICON["sun"]}</span><span class="moon">{ICON["moon"]}</span></button>
      <a class="btn primary sm hire" href="#contact">{e(ui["hireMe"])}</a>
      <button class="icon-btn menu-btn" type="button" data-menu aria-controls="nav-links" aria-expanded="false" aria-label="{e(ui["menu"])}">{ICON["menu"]}</button>
    </div>
  </div>
</header>
<main id="main">
{hero(c, P)}
{stats(c)}
{about(c)}
{skills(c, ui)}
{experience(c)}
{projects(c, ui)}
{achievements(c)}
{excellence(c)}
{contact(c, ui)}
</main>
<footer class="footer">
  <div class="container foot-in">
    <p>© {year} Abdullah Kamal. {e(ui["rights"])}</p>
    <p class="muted">{e(ui["footer"])}</p>
  </div>
</footer>
<button class="to-top" type="button" data-top aria-label="{e(ui["backToTop"])}">{ICON["up"]}</button>
<div class="toast" role="status" aria-live="polite" data-toast data-msg="{e(ui["copied"])}"></div>
<noscript><style>.reveal{{opacity:1!important;transform:none!important}}</style></noscript>
</body>
</html>
'''


# ------------------------------------------------------------------ extras
FAVICON = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3b82f6"/><stop offset=".5" stop-color="#8b5cf6"/><stop offset="1" stop-color="#f85d7f"/></linearGradient></defs>
<rect width="64" height="64" rx="16" fill="url(#g)"/>
<text x="32" y="42" text-anchor="middle" font-family="Segoe UI,Inter,Arial,sans-serif" font-size="28" font-weight="800" fill="#fff">AK</text>
</svg>
'''


def extras():
    (DIST / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    alts = "".join(f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{SITE_URL}{"/" if l == "en" else "/ar/"}"/>' for l in LANGS)
    alts += f'\n    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE_URL}/"/>'
    urls = "".join(f'''
  <url>
    <loc>{SITE_URL}{p}</loc>
    <lastmod>{TODAY}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>{"1.0" if p == "/" else "0.9"}</priority>{alts}
  </url>''' for p in ("/", "/ar/"))
    (DIST / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        f'xmlns:xhtml="http://www.w3.org/1999/xhtml">{urls}\n</urlset>\n', encoding="utf-8")
    manifest = {
        "name": "Abdullah Kamal — Senior Software Engineer", "short_name": "Abdullah Kamal",
        "description": "Portfolio of Abdullah Kamal, Senior Software Engineer (Full Stack .NET & React).",
        "start_url": "./", "scope": "./", "display": "standalone",
        "background_color": "#0a0d14", "theme_color": "#0a0d14", "lang": "en", "dir": "ltr",
        "icons": [{"src": "favicon.svg", "sizes": "any", "type": "image/svg+xml"},
                  {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
                  {"src": "apple-touch-icon.png", "sizes": "180x180", "type": "image/png"}],
    }
    (DIST / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (DIST / "404.html").write_text(f'''<!DOCTYPE html>
<html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>404 — Page not found | Abdullah Kamal</title><meta name="robots" content="noindex">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;font-family:Inter,Segoe UI,Cairo,sans-serif;background:#0a0d14;color:#e6e9f2;text-align:center}}
h1{{font-size:5rem;margin:0;background:linear-gradient(90deg,#3b82f6,#8b5cf6,#f85d7f);-webkit-background-clip:text;background-clip:text;color:transparent}}
a{{color:#8ab4ff}}</style></head>
<body><main><h1>404</h1><p>This page doesn't exist. · هذه الصفحة غير موجودة.</p>
<p><a href="/">Home</a> · <a href="/ar/">الرئيسية</a></p></main></body></html>
''', encoding="utf-8")
    # Vercel reads vercel.json from the project root (website/), and serves the prebuilt dist/
    (ROOT / "vercel.json").write_text(json.dumps({
        "$schema": "https://openapi.vercel.sh/vercel.json",
        "buildCommand": "", "outputDirectory": "dist", "framework": None,
        "cleanUrls": True, "trailingSlash": True,
        "headers": [
            {"source": "/static/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=604800"}]},
            {"source": "/(.*)", "headers": [
                {"key": "X-Content-Type-Options", "value": "nosniff"},
                {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
                {"key": "X-Frame-Options", "value": "DENY"},
                {"key": "Permissions-Policy", "value": "camera=(), microphone=(), geolocation=()"}]}]
    }, indent=2), encoding="utf-8")
    (DIST / ".nojekyll").write_text("", encoding="utf-8")


def main():
    # empty dist/ in place (the folder itself may be held open by a local dev server)
    DIST.mkdir(exist_ok=True)
    for child in DIST.iterdir():
        shutil.rmtree(child) if child.is_dir() else child.unlink()
    shutil.copytree(ROOT / "static", DIST / "static", ignore=shutil.ignore_patterns("icons"))
    # public/ holds files served verbatim from the site root (OG images, PNG icons)
    for f in (ROOT / "public").glob("*"):
        shutil.copy2(f, DIST / f.name)
    content = {l: json.loads((ROOT / "content" / f"{l}.json").read_text(encoding="utf-8")) for l in LANGS}
    for l in LANGS:
        other = content["ar" if l == "en" else "en"]
        out = DIST / content[l]["path"].strip("/") / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page(content[l], other), encoding="utf-8")
        print("built", out.relative_to(ROOT))
    extras()
    print("site url:", SITE_URL)


if __name__ == "__main__":
    main()
