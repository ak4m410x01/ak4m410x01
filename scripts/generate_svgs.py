"""Generates the animated SVG assets for the GitHub profile README."""
import sys, os
from xml.sax.saxutils import escape as esc

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

FONT = "'Segoe UI', Ubuntu, -apple-system, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
MONO = "'Fira Code', 'Cascadia Code', Consolas, 'Courier New', monospace"
BG = "#0D1117"
CARD = "#161B22"
BORDER = "#30363D"
TEXT = "#E6EDF3"
MUTED = "#8B949E"
BLUE = "#0E75B6"
PINK = "#F85D7F"
PURPLE = "#8B5CF6"
GREEN = "#3FB950"

BASE_CSS = f"""
  text {{ font-family: {FONT}; }}
  .mono {{ font-family: {MONO}; }}
  .fadeUp {{ animation: fadeUp .8s cubic-bezier(.2,.7,.2,1) backwards; }}
  .fadeIn {{ animation: fadeIn 1s ease-out backwards; }}
  .grow {{ transform-box: fill-box; transform-origin: left center; animation: grow 1.4s cubic-bezier(.2,.7,.2,1) backwards; }}
  .pulse {{ transform-box: fill-box; transform-origin: center; animation: pulse 2s ease-in-out infinite; }}
  .float {{ animation: float 6s ease-in-out infinite; }}
  @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(18px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes fadeIn {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
  @keyframes grow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
  @keyframes pulse {{ 0%,100% {{ transform: scale(1); opacity: 1; }} 50% {{ transform: scale(1.6); opacity: .35; }} }}
  @keyframes float {{ 0%,100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-10px); }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
"""

GRAD_DEFS = f"""
    <linearGradient id="brand" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{BLUE}"/><stop offset=".5" stop-color="{PURPLE}"/><stop offset="1" stop-color="{PINK}"/>
    </linearGradient>
"""


def write(name, w, h, body, extra_css="", extra_defs=""):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
  <style>{BASE_CSS}{extra_css}</style>
  <defs>{GRAD_DEFS}{extra_defs}</defs>
{body}
</svg>
"""
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", name)


# ---------------------------------------------------------------- HERO
def hero():
    W, H = 1200, 340
    floaters = [
        ("&lt;/&gt;", 90, 80, 0, 28), ("{ }", 1080, 70, 1.5, 30), ("C#", 1010, 270, .8, 24),
        (".NET", 150, 280, 2.2, 22), ("λ", 980, 160, 3, 26), ("=&gt;", 230, 150, 1.1, 22),
        ("SQL", 1110, 200, 2.6, 18), ("API", 60, 190, 3.4, 18),
    ]
    fl = "\n".join(
        f'<text class="mono float" x="{x}" y="{y}" font-size="{s}" fill="{TEXT}" opacity=".13" '
        f'style="animation-delay:-{d}s">{t}</text>' for t, x, y, d, s in floaters)
    pills = [("3+ Years Experience", BLUE), (".NET • React • Cloud", PURPLE), ("Clean Architecture • CQRS", PINK)]
    px, pills_svg = 0, []
    widths = [210, 220, 260]
    total = sum(widths) + 2 * 16
    px = (W - total) / 2
    for i, ((label, col), pw) in enumerate(zip(pills, widths)):
        pills_svg.append(
            f'<g class="fadeUp" style="animation-delay:{1.2 + i*.15}s">'
            f'<rect x="{px}" y="232" width="{pw}" height="36" rx="18" fill="{col}" fill-opacity=".14" stroke="{col}" stroke-opacity=".7"/>'
            f'<text x="{px + pw/2}" y="256" text-anchor="middle" font-size="15" font-weight="600" fill="{TEXT}">{esc(label)}</text></g>')
        px += pw + 16
    body = f"""
  <rect width="{W}" height="{H}" rx="18" fill="{BG}"/>
  <g clip-path="url(#clip)">
    <rect width="{W}" height="{H}" fill="url(#grid)"/>
    <circle cx="220" cy="60" r="180" fill="url(#orbBlue)" class="float"/>
    <circle cx="1000" cy="300" r="220" fill="url(#orbPink)" class="float" style="animation-delay:-3s"/>
    <circle cx="640" cy="-40" r="160" fill="url(#orbPurple)" class="float" style="animation-delay:-1.5s"/>
    {fl}
  </g>
  <rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="18" fill="none" stroke="url(#brand)" stroke-opacity=".6"/>

  <g class="fadeUp" style="animation-delay:.1s">
    <rect x="{W/2-96}" y="38" width="196" height="30" rx="15" fill="{GREEN}" fill-opacity=".12" stroke="{GREEN}" stroke-opacity=".6"/>
    <circle cx="{W/2-78}" cy="53" r="5" fill="{GREEN}" class="pulse"/>
    <circle cx="{W/2-78}" cy="53" r="5" fill="{GREEN}"/>
    <text x="{W/2+10}" y="58" text-anchor="middle" font-size="14" font-weight="600" fill="{GREEN}">Open to Opportunities</text>
  </g>
  <text class="fadeUp" style="animation-delay:.3s" x="{W/2}" y="138" text-anchor="middle" font-size="64" font-weight="800" fill="url(#brandShift)" letter-spacing="1">Abdullah Kamal</text>
  <text class="fadeUp" style="animation-delay:.6s" x="{W/2}" y="182" text-anchor="middle" font-size="24" font-weight="600" fill="{TEXT}">Senior Software Engineer  ·  Full Stack .NET Developer  ·  Systems Architect</text>
  <text class="fadeUp mono" style="animation-delay:.9s" x="{W/2}" y="212" text-anchor="middle" font-size="15" fill="{MUTED}">// building secure, scalable, production-grade systems — from database to UI</text>
  {''.join(pills_svg)}
  <text class="fadeIn" style="animation-delay:1.8s" x="{W/2}" y="306" text-anchor="middle" font-size="14" fill="{MUTED}">📍 Cairo, Egypt   ·   💼 National Quality Stores Foundation   ·   🏆 ICPC ECPC 2022 #21 / 300+</text>
"""
    defs = f"""
    <clipPath id="clip"><rect width="{W}" height="{H}" rx="18"/></clipPath>
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M40 0H0V40" fill="none" stroke="{TEXT}" stroke-opacity=".04"/>
    </pattern>
    <radialGradient id="orbBlue"><stop offset="0" stop-color="{BLUE}" stop-opacity=".45"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient>
    <radialGradient id="orbPink"><stop offset="0" stop-color="{PINK}" stop-opacity=".35"/><stop offset="1" stop-color="{PINK}" stop-opacity="0"/></radialGradient>
    <radialGradient id="orbPurple"><stop offset="0" stop-color="{PURPLE}" stop-opacity=".35"/><stop offset="1" stop-color="{PURPLE}" stop-opacity="0"/></radialGradient>
    <linearGradient id="brandShift" x1="0" y1="0" x2="1" y2="0" gradientUnits="objectBoundingBox">
      <stop offset="0" stop-color="#5AB8F0"><animate attributeName="stop-color" values="#5AB8F0;{PINK};#A78BFA;#5AB8F0" dur="8s" repeatCount="indefinite"/></stop>
      <stop offset=".5" stop-color="#A78BFA"><animate attributeName="stop-color" values="#A78BFA;#5AB8F0;{PINK};#A78BFA" dur="8s" repeatCount="indefinite"/></stop>
      <stop offset="1" stop-color="{PINK}"><animate attributeName="stop-color" values="{PINK};#A78BFA;#5AB8F0;{PINK}" dur="8s" repeatCount="indefinite"/></stop>
    </linearGradient>
"""
    write("hero.svg", W, H, body, extra_defs=defs)


# ---------------------------------------------------------------- IMPACT
def impact():
    W, H = 1200, 190
    items = [
        ("40%", "less manual reporting", "ERP dashboards", BLUE, .40),
        ("25%", "faster DB queries", "indexing + Redis", PURPLE, .25),
        ("99.9%", "uptime", "defence-grade systems", GREEN, .999),
        ("#21", "of 300+ teams", "ICPC ECPC 2022", "#F0B429", .93),
        ("1,000+", "students mentored", "ICPC Sohag community", PINK, 1.0),
    ]
    gap, n = 16, len(items)
    cw = (W - gap * (n - 1)) / n
    out = []
    for i, (num, label, sub, col, frac) in enumerate(items):
        x = i * (cw + gap)
        d = .15 + i * .15
        out.append(f"""
  <g class="fadeUp" style="animation-delay:{d:.2f}s">
    <rect x="{x+.5}" y="10.5" width="{cw-1}" height="{H-21}" rx="14" fill="{CARD}" stroke="{BORDER}"/>
    <rect x="{x+24}" y="10.5" width="{cw-48}" height="3" rx="1.5" fill="{col}"/>
    <text x="{x+cw/2}" y="82" text-anchor="middle" font-size="44" font-weight="800" fill="{col}">{esc(num)}</text>
    <text x="{x+cw/2}" y="112" text-anchor="middle" font-size="16" font-weight="600" fill="{TEXT}">{esc(label)}</text>
    <text x="{x+cw/2}" y="134" text-anchor="middle" font-size="13" fill="{MUTED}">{esc(sub)}</text>
    <rect x="{x+24}" y="152" width="{cw-48}" height="6" rx="3" fill="{BORDER}"/>
    <rect class="grow" style="animation-delay:{d+.4:.2f}s" x="{x+24}" y="152" width="{(cw-48)*frac:.1f}" height="6" rx="3" fill="{col}"/>
  </g>""")
    write("impact.svg", W, H, "".join(out))


# ---------------------------------------------------------------- SKILLS
SKILLS = [
    ("Backend & .NET", "Expert", .95, BLUE,
     ["Design and ship ASP.NET Core Web APIs, MVC & Minimal APIs",
      "on .NET 6–10 with EF Core, Dapper, MediatR, SignalR & gRPC."],
     ["C#", "ASP.NET Core", "EF Core", "Dapper", "gRPC", "Hangfire"]),
    ("Architecture & Design", "Expert", .92, PURPLE,
     ["Structure systems with Clean Architecture, CQRS, DDD and",
      "Microservices so large codebases stay coherent as they grow."],
     ["Clean Arch", "CQRS", "DDD", "Microservices", "SOLID"]),
    ("Databases & Caching", "Expert", .9, "#F0B429",
     ["Model schemas, tune indexes & queries, and add Redis caching",
      "layers — profiling-driven, measured performance gains."],
     ["SQL Server", "PostgreSQL", "MongoDB", "Redis", "MySQL"]),
    ("Security & Identity", "Advanced", .88, PINK,
     ["Build auth into the architecture: JWT + refresh-token rotation,",
      "OAuth 2.0 / OIDC, RBAC, policy-based authorisation and OTP/2FA."],
     ["JWT", "OAuth 2.0", "OIDC", "RBAC", "Identity"]),
    ("Frontend & Full Stack", "Advanced", .82, "#38BDF8",
     ["Deliver responsive, accessible UIs with React, Next.js and",
      "TypeScript — plus Razor Pages & Blazor on the .NET side."],
     ["React", "Next.js", "TypeScript", "Tailwind", "Blazor"]),
    ("DevOps & Cloud", "Advanced", .82, GREEN,
     ["Containerise and ship with Docker & Kubernetes, automate CI/CD",
      "with GitHub Actions & Jenkins, run on Azure, AWS and NGINX."],
     ["Docker", "Kubernetes", "Azure", "AWS", "GitHub Actions"]),
    ("Testing & Quality", "Advanced", .85, "#FB923C",
     ["Keep releases safe with xUnit / NUnit / Moq, TDD, structured",
      "code reviews, Serilog + Seq logging and health checks."],
     ["xUnit", "Moq", "TDD", "Serilog", "Seq"]),
    ("Problem Solving", "Expert", .93, "#A78BFA",
     ["ICPC ECPC 2022 rank #21 / 300+. Active on Codeforces & LeetCode;",
      "algorithmic thinking applied to every system-design decision."],
     ["Algorithms", "Data Structures", "C++", "ICPC"]),
]


def skills():
    W, cols, gap, ch = 1200, 2, 20, 200
    cw = (W - gap) / cols
    rows = (len(SKILLS) + 1) // cols
    H = rows * ch + (rows - 1) * gap + 20
    out = []
    for i, (title, level, frac, col, desc, tags) in enumerate(SKILLS):
        r, c = divmod(i, cols)
        x, y = c * (cw + gap), 10 + r * (ch + gap)
        d = .1 + i * .12
        tag_svg, tx = [], x + 28
        for t in tags:
            tw = 16 + len(t) * 7.6
            tag_svg.append(f'<rect x="{tx}" y="{y+148}" width="{tw:.0f}" height="26" rx="13" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".45"/>'
                           f'<text x="{tx+tw/2:.0f}" y="{y+166}" text-anchor="middle" font-size="12.5" font-weight="600" fill="{TEXT}">{esc(t)}</text>')
            tx += tw + 8
        out.append(f"""
  <g class="fadeUp" style="animation-delay:{d:.2f}s">
    <rect x="{x+.5}" y="{y+.5}" width="{cw-1}" height="{ch-1}" rx="16" fill="{CARD}" stroke="{BORDER}"/>
    <rect x="{x+.5}" y="{y+20}" width="4" height="{ch-40}" rx="2" fill="{col}"/>
    <circle cx="{x+40}" cy="{y+40}" r="14" fill="{col}" fill-opacity=".18"/>
    <circle cx="{x+40}" cy="{y+40}" r="5" fill="{col}"/>
    <text x="{x+64}" y="{y+47}" font-size="20" font-weight="700" fill="{TEXT}">{esc(title)}</text>
    <rect x="{x+cw-118}" y="{y+26}" width="92" height="26" rx="13" fill="{col}" fill-opacity=".18"/>
    <text x="{x+cw-72}" y="{y+44}" text-anchor="middle" font-size="13" font-weight="700" fill="{col}">{level}</text>
    <rect x="{x+28}" y="{y+68}" width="{cw-56}" height="6" rx="3" fill="{BORDER}"/>
    <rect class="grow" style="animation-delay:{d+.35:.2f}s" x="{x+28}" y="{y+68}" width="{(cw-56)*frac:.1f}" height="6" rx="3" fill="{col}"/>
    <text x="{x+28}" y="{y+104}" font-size="14.5" fill="{MUTED}">{esc(desc[0])}</text>
    <text x="{x+28}" y="{y+126}" font-size="14.5" fill="{MUTED}">{esc(desc[1])}</text>
    {''.join(tag_svg)}
  </g>""")
    write("skills.svg", W, int(H), "".join(out))


# ---------------------------------------------------------------- TIMELINE
TIMELINE = [
    ("10/2020 – 06/2024", "Bachelor of Computer Science", "Faculty of Computers & AI, Sohag University", "#A78BFA", "edu"),
    ("12/2021 – 11/2022", "Mentor", "ICPC Sohag University Community", "#F0B429", "comm"),
    ("08/2022", "ICPC ECPC 2022 — Rank #21 / 300+", "Egyptian Collegiate Programming Contest", "#F0B429", "award"),
    ("12/2022 – 11/2023", "Technical Instructor", "ATHAR Team — Networking & Linux", "#F0B429", "comm"),
    ("05/2024 – 11/2024", ".NET Developer Program", "Digital Egypt Pioneers Initiative (DEPI)", "#A78BFA", "edu"),
    ("07/2024 – Present", "Back-End Developer (Freelance)", "Upwork — international clients", PINK, "work"),
    ("09/2024 – 04/2025", ".NET Developer", "Soft Forte — Cairo, Egypt", PINK, "work"),
    ("10/2024 – Present", "Senior Software Engineer", "National Quality Stores Foundation — Riyadh", PINK, "work"),
    ("05/2025 – 10/2025", "Full Stack Developer", "Egyptian Armed Forces — Cairo, Egypt", PINK, "work"),
    ("05/2026 – Present", "React Frontend Development Diploma", "Route Academy", "#A78BFA", "edu"),
]


def timeline():
    W, step, top = 1200, 92, 60
    items = list(reversed(TIMELINE))
    n = len(items)
    H = top + n * step - 10
    cx = W / 2
    line_len = (n - 1) * step + 40
    out = [f"""
  <line x1="{cx}" y1="{top-20}" x2="{cx}" y2="{top-20+line_len}" stroke="{BORDER}" stroke-width="3" stroke-linecap="round"/>
  <line class="draw" x1="{cx}" y1="{top-20}" x2="{cx}" y2="{top-20+line_len}" stroke="url(#vbrand)" stroke-width="3" stroke-linecap="round"
        stroke-dasharray="{line_len}" stroke-dashoffset="0" style="--len:{line_len}"/>"""]
    cw = 500
    for i, (date, title, sub, col, kind) in enumerate(items):
        y = top + i * step
        left = i % 2 == 0
        x = cx - 40 - cw if left else cx + 40
        d = .3 + i * .22
        anchor_x = x + cw if left else x
        out.append(f"""
  <g class="fadeUp" style="animation-delay:{d:.2f}s">
    <line x1="{anchor_x}" y1="{y+10}" x2="{cx}" y2="{y+10}" stroke="{col}" stroke-opacity=".5" stroke-dasharray="4 4"/>
    <rect x="{x+.5}" y="{y-26}" width="{cw}" height="72" rx="14" fill="{CARD}" stroke="{BORDER}"/>
    <rect x="{x+(cw-4 if left else .5)}" y="{y-12}" width="4" height="44" rx="2" fill="{col}"/>
    <text x="{x+24}" y="{y-2}" font-size="13" font-weight="700" fill="{col}" class="mono">{esc(date)}</text>
    <text x="{x+24}" y="{y+20}" font-size="17" font-weight="700" fill="{TEXT}">{esc(title)}</text>
    <text x="{x+24}" y="{y+39}" font-size="13.5" fill="{MUTED}">{esc(sub)}</text>
    <circle cx="{cx}" cy="{y+10}" r="9" fill="{col}" class="pulse" style="animation-delay:{d:.2f}s"/>
    <circle cx="{cx}" cy="{y+10}" r="8" fill="{BG}" stroke="{col}" stroke-width="3"/>
  </g>""")
    legend = [("Work", PINK), ("Education", "#A78BFA"), ("Community & Awards", "#F0B429")]
    lx = cx - 230
    leg = []
    for name, col in legend:
        leg.append(f'<circle cx="{lx}" cy="18" r="6" fill="{col}"/><text x="{lx+12}" y="23" font-size="14" fill="{MUTED}">{esc(name)}</text>')
        lx += 40 + len(name) * 8.5
    out.insert(0, f'<g class="fadeIn">{"".join(leg)}</g>')
    css = f"""
  .draw {{ animation: draw 2.6s ease-out backwards; }}
  @keyframes draw {{ from {{ stroke-dashoffset: {line_len}; }} to {{ stroke-dashoffset: 0; }} }}
"""
    defs = f"""<linearGradient id="vbrand" x1="0" y1="{top-20}" x2="0" y2="{top-20+line_len}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{PINK}"/><stop offset=".5" stop-color="{BLUE}"/><stop offset="1" stop-color="#A78BFA"/></linearGradient>"""
    write("timeline.svg", W, H, "".join(out), extra_css=css, extra_defs=defs)


# ---------------------------------------------------------------- DIVIDER
def divider():
    W, H = 1200, 8
    body = f"""
  <rect y="3" width="{W}" height="2" rx="1" fill="{BORDER}"/>
  <rect class="shine" y="2" width="360" height="4" rx="2" fill="url(#shineG)"/>
"""
    css = """
  .shine { animation: shine 4s ease-in-out infinite; }
  @keyframes shine { from { transform: translateX(-360px); } to { transform: translateX(1200px); } }
"""
    defs = f"""<linearGradient id="shineG"><stop offset="0" stop-color="{BLUE}" stop-opacity="0"/>
      <stop offset=".3" stop-color="{BLUE}"/><stop offset=".6" stop-color="{PURPLE}"/><stop offset=".85" stop-color="{PINK}"/>
      <stop offset="1" stop-color="{PINK}" stop-opacity="0"/></linearGradient>"""
    write("divider.svg", W, H, body, extra_css=css, extra_defs=defs)


hero(); impact(); skills(); timeline(); divider()
