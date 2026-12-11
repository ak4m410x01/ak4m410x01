"""
Generates the animated SVG assets for the GitHub profile README.

  python scripts/generate_svgs.py assets/svg

Every asset is produced in 4 variants:  <name>.svg (EN dark), <name>-light.svg,
<name>-ar.svg (AR dark, right-to-left) and <name>-ar-light.svg.
"""
import sys, os, re
from xml.sax.saxutils import escape as esc

OUT = sys.argv[1] if len(sys.argv) > 1 else "assets/svg"
os.makedirs(OUT, exist_ok=True)

FONT = "'Segoe UI', Ubuntu, -apple-system, BlinkMacSystemFont, Tahoma, 'Noto Sans Arabic', 'Geeza Pro', Helvetica, Arial, sans-serif"
MONO = "'Fira Code', 'Cascadia Code', Consolas, 'Courier New', monospace"

THEMES = {
    "dark": dict(BG="#0D1117", CARD="#161B22", BORDER="#30363D", TEXT="#E6EDF3", MUTED="#8B949E",
                 BLUE="#3B82F6", PINK="#F85D7F", PURPLE="#8B5CF6", GREEN="#3FB950", GOLD="#F0B429",
                 SKY="#38BDF8", ORANGE="#FB923C", LILAC="#A78BFA", ORB=.45, GRID=.04, CODE=.13, PILL=.14),
    "light": dict(BG="#FFFFFF", CARD="#F6F8FA", BORDER="#D0D7DE", TEXT="#1F2328", MUTED="#59636E",
                  BLUE="#0969DA", PINK="#CF2E5C", PURPLE="#8250DF", GREEN="#1A7F37", GOLD="#9A6700",
                  SKY="#0377A8", ORANGE="#BC4C00", LILAC="#6E40C9", ORB=.18, GRID=.06, CODE=.12, PILL=.10),
}

# ------------------------------------------------------------------ text
T = {
  "en": dict(
    open="Open to Opportunities", name="Abdullah Kamal",
    title="Senior Software Engineer  ·  Full Stack .NET Developer  ·  Systems Architect",
    tagline="// building secure, scalable, production-grade systems — from database to UI",
    pills=["3+ Years Experience", ".NET • React • Cloud", "Clean Architecture • CQRS"],
    foot="📍 Cairo, Egypt   ·   💼 National Quality Stores Foundation   ·   🏆 ICPC ECPC 2022 #21 / 300+",
    impact=[("40%", "less manual reporting", "ERP dashboards"), ("25%", "faster DB queries", "indexing + Redis"),
            ("99.9%", "uptime", "defence-grade systems"), ("#21", "of 300+ teams", "ICPC ECPC 2022"),
            ("1,000+", "students mentored", "ICPC Sohag community")],
    legend=["Work", "Education", "Community & Awards"],
  ),
  "ar": dict(
    open="متاح لفرص عمل جديدة", name="عبدالله كمال",
    title="مهندس برمجيات أول  ·  مطوّر Full Stack ‎.NET  ·  مهندس أنظمة",
    tagline="أبني أنظمة آمنة وقابلة للتوسع وجاهزة للإنتاج — من قاعدة البيانات إلى الواجهة",
    pills=["خبرة +3 سنوات", ".NET • React • Cloud", "Clean Architecture • CQRS"],
    foot="📍 القاهرة، مصر   ·   💼 مؤسسة المتاجر الوطنية للجودة   ·   🏆 ICPC ECPC 2022 المركز 21 من أكثر من 300",
    impact=[("40%", "تقليل التقارير اليدوية", "لوحات ERP"), ("25%", "تسريع الاستعلامات", "الفهرسة + Redis"),
            ("99.9%", "نسبة التشغيل", "أنظمة بمعايير دفاعية"), ("#21", "من بين أكثر من 300 فريق", "ICPC ECPC 2022"),
            ("1,000+", "طالب تم إرشادهم", "مجتمع ICPC سوهاج")],
    legend=["العمل", "التعليم", "المجتمع والجوائز"],
  ),
}

# (title, level, pct, color-key, description, tags)
SKILLS = {
  "en": [
    ("Backend & .NET", "Expert", .95, "BLUE", "Design and ship ASP.NET Core Web APIs, MVC & Minimal APIs on .NET 6–10 with EF Core, Dapper, MediatR, SignalR & gRPC.", ["C#", "ASP.NET Core", "EF Core", "Dapper", "gRPC", "Hangfire"]),
    ("Architecture & Design", "Expert", .92, "PURPLE", "Structure systems with Clean Architecture, CQRS, DDD and Microservices so large codebases stay coherent as they grow.", ["Clean Arch", "CQRS", "DDD", "Microservices", "SOLID"]),
    ("Databases & Caching", "Expert", .9, "GOLD", "Model schemas, tune indexes & queries, and add Redis caching layers — profiling-driven, measured performance gains.", ["SQL Server", "PostgreSQL", "MongoDB", "Redis", "MySQL"]),
    ("Security & Identity", "Advanced", .88, "PINK", "Build auth into the architecture: JWT + refresh-token rotation, OAuth 2.0 / OIDC, RBAC, policy-based authorisation and OTP/2FA.", ["JWT", "OAuth 2.0", "OIDC", "RBAC", "Identity"]),
    ("Frontend & Full Stack", "Advanced", .82, "SKY", "Deliver responsive, accessible UIs with React, Next.js and TypeScript — plus Razor Pages & Blazor on the .NET side.", ["React", "Next.js", "TypeScript", "Tailwind", "Blazor"]),
    ("DevOps & Cloud", "Advanced", .82, "GREEN", "Containerise and ship with Docker & Kubernetes, automate CI/CD with GitHub Actions & Jenkins, run on Azure, AWS and NGINX.", ["Docker", "Kubernetes", "Azure", "AWS", "GitHub Actions"]),
    ("Testing & Quality", "Advanced", .85, "ORANGE", "Keep releases safe with xUnit / NUnit / Moq, TDD, structured code reviews, Serilog + Seq logging and health checks.", ["xUnit", "Moq", "TDD", "Serilog", "Seq"]),
    ("Problem Solving", "Expert", .93, "LILAC", "ICPC ECPC 2022 rank #21 / 300+. Active on Codeforces & LeetCode; algorithmic thinking applied to every system-design decision.", ["Algorithms", "Data Structures", "C++", "ICPC"]),
  ],
  "ar": [
    ("Backend و ‎.NET", "خبير", .95, "BLUE", "تصميم وإطلاق ASP.NET Core Web APIs و MVC و Minimal APIs على ‎.NET 6–10 باستخدام EF Core و Dapper و MediatR و SignalR و gRPC.", ["C#", "ASP.NET Core", "EF Core", "Dapper", "gRPC", "Hangfire"]),
    ("المعمارية والتصميم", "خبير", .92, "PURPLE", "هيكلة الأنظمة باستخدام Clean Architecture و CQRS و DDD و Microservices لتبقى قواعد الكود الكبيرة متماسكة مع نموها.", ["Clean Arch", "CQRS", "DDD", "Microservices", "SOLID"]),
    ("قواعد البيانات والتخزين المؤقت", "خبير", .9, "GOLD", "تصميم المخططات وضبط الفهارس والاستعلامات وإضافة طبقات Redis — مكاسب أداء مقاسة ومبنية على التحليل.", ["SQL Server", "PostgreSQL", "MongoDB", "Redis", "MySQL"]),
    ("الأمان والهوية", "متقدم", .88, "PINK", "دمج المصادقة في المعمارية: JWT مع تدوير Refresh Tokens و OAuth 2.0 / OIDC و RBAC والتفويض المبني على السياسات و OTP/2FA.", ["JWT", "OAuth 2.0", "OIDC", "RBAC", "Identity"]),
    ("الواجهات و Full Stack", "متقدم", .82, "SKY", "واجهات متجاوبة وسهلة الوصول باستخدام React و Next.js و TypeScript — إلى جانب Razor Pages و Blazor في عالم ‎.NET.", ["React", "Next.js", "TypeScript", "Tailwind", "Blazor"]),
    ("DevOps والسحابة", "متقدم", .82, "GREEN", "الحاويات والنشر عبر Docker و Kubernetes، وأتمتة CI/CD عبر GitHub Actions و Jenkins، والتشغيل على Azure و AWS و NGINX.", ["Docker", "Kubernetes", "Azure", "AWS", "GitHub Actions"]),
    ("الاختبار والجودة", "متقدم", .85, "ORANGE", "إصدارات آمنة عبر xUnit / NUnit / Moq و TDD ومراجعات كود منظمة وسجلات Serilog + Seq وفحوصات الصحة.", ["xUnit", "Moq", "TDD", "Serilog", "Seq"]),
    ("حل المشكلات", "خبير", .93, "LILAC", "المركز 21 من أكثر من 300 فريق في ICPC ECPC 2022. نشِط على Codeforces و LeetCode؛ تفكير خوارزمي في كل قرار تصميم.", ["Algorithms", "Data Structures", "C++", "ICPC"]),
  ],
}

# (date, title, subtitle, kind)  kind: work | edu | comm   — newest first
TIMELINE = {
  "en": [
    ("05/2026 – Present", "React Frontend Development Diploma", "Route Academy", "edu"),
    ("05/2025 – 10/2025", "Full Stack Developer", "Egyptian Armed Forces — Cairo, Egypt", "work"),
    ("10/2024 – Present", "Senior Software Engineer", "National Quality Stores Foundation — Riyadh", "work"),
    ("09/2024 – 04/2025", ".NET Developer", "Soft Forte — Cairo, Egypt", "work"),
    ("07/2024 – Present", "Back-End Developer (Freelance)", "Upwork — international clients", "work"),
    ("05/2024 – 11/2024", ".NET Developer Program", "Digital Egypt Pioneers Initiative (DEPI)", "edu"),
    ("12/2022 – 11/2023", "Technical Instructor", "ATHAR Team — Networking & Linux", "comm"),
    ("08/2022", "ICPC ECPC 2022 — Rank #21 / 300+", "Egyptian Collegiate Programming Contest", "comm"),
    ("12/2021 – 11/2022", "Mentor", "ICPC Sohag University Community", "comm"),
    ("10/2020 – 06/2024", "Bachelor of Computer Science", "Faculty of Computers & AI, Sohag University", "edu"),
  ],
  "ar": [
    ("05/2026 – حتى الآن", "دبلومة تطوير الواجهات بـ React", "Route Academy", "edu"),
    ("05/2025 – 10/2025", "مطوّر Full Stack", "القوات المسلحة المصرية — القاهرة", "work"),
    ("10/2024 – حتى الآن", "مهندس برمجيات أول", "مؤسسة المتاجر الوطنية للجودة — الرياض", "work"),
    ("09/2024 – 04/2025", "مطوّر ‎.NET", "Soft Forte — القاهرة", "work"),
    ("07/2024 – حتى الآن", "مطوّر Back-End (عمل حر)", "Upwork — عملاء دوليون", "work"),
    ("05/2024 – 11/2024", "برنامج مطوّر ‎.NET", "مبادرة رواد مصر الرقمية (DEPI)", "edu"),
    ("12/2022 – 11/2023", "مدرّب تقني", "فريق أثر — الشبكات و Linux", "comm"),
    ("08/2022", "ICPC ECPC 2022 — المركز 21 من أكثر من 300", "المسابقة المصرية للبرمجة للجامعات", "comm"),
    ("12/2021 – 11/2022", "مرشد", "مجتمع ICPC بجامعة سوهاج", "comm"),
    ("10/2020 – 06/2024", "بكالوريوس علوم الحاسب", "كلية الحاسبات والذكاء الاصطناعي، جامعة سوهاج", "edu"),
  ],
}


# ------------------------------------------------------------------ helpers
class Ctx:
    """Theme colours + direction-aware geometry for one variant."""
    def __init__(self, lang, theme, W):
        self.lang, self.theme, self.W = lang, theme, W
        self.rtl = lang == "ar"
        self.c = THEMES[theme]

    def x(self, x):            # mirror a point
        return self.W - x if self.rtl else x

    def rx(self, x, w):        # mirror a box's left edge
        return self.W - x - w if self.rtl else x

    def start(self):           # with direction="rtl", SVG's "start" already means the right edge
        return "start"

    def dir_attr(self):
        return ' direction="rtl"' if self.rtl else ""


def css(ctx, extra=""):
    origin = "right" if ctx.rtl else "left"
    return f"""
  text {{ font-family: {FONT}; }}
  .mono {{ font-family: {MONO}; }}
  .fadeUp {{ animation: fadeUp .8s cubic-bezier(.2,.7,.2,1) backwards; }}
  .fadeIn {{ animation: fadeIn 1s ease-out backwards; }}
  .grow {{ transform-box: fill-box; transform-origin: {origin} center; animation: grow 1.4s cubic-bezier(.2,.7,.2,1) backwards; }}
  .pulse {{ transform-box: fill-box; transform-origin: center; animation: pulse 2s ease-in-out infinite; }}
  .float {{ animation: float 6s ease-in-out infinite; }}
  @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(18px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes fadeIn {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
  @keyframes grow {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
  @keyframes pulse {{ 0%,100% {{ transform: scale(1); opacity: 1; }} 50% {{ transform: scale(1.6); opacity: .35; }} }}
  @keyframes float {{ 0%,100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-10px); }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
{extra}"""


def write(base, ctx, h, body, extra_css="", extra_defs=""):
    c = ctx.c
    suffix = ("-ar" if ctx.rtl else "") + ("-light" if ctx.theme == "light" else "")
    name = f"{base}{suffix}.svg"
    if ctx.rtl:   # isolate ".NET" so the bidi algorithm doesn't move its leading dot
        body = body.replace("\u200e", "")
        # only where ".NET" directly follows Arabic text does its leading dot need isolating
        body = re.sub(r"(?<=[\u0600-\u06FF] )\.NET", "\u2066.NET\u2069", body)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{ctx.W}" height="{h}" viewBox="0 0 {ctx.W} {h}" role="img">
  <style>{css(ctx, extra_css)}</style>
  <defs>
    <linearGradient id="brand" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{c['BLUE']}"/><stop offset=".5" stop-color="{c['PURPLE']}"/><stop offset="1" stop-color="{c['PINK']}"/>
    </linearGradient>{extra_defs}
  </defs>
{body}
</svg>
"""
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", name)


def wrap(text, max_chars):
    """Split text into two balanced lines."""
    words, best = text.split(), None
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        score = max(len(a), len(b))
        if best is None or score < best[0]:
            best = (score, a, b)
    return [best[1], best[2]] if best and len(text) > max_chars else [text, ""]


# ------------------------------------------------------------------ HERO
def hero(ctx):
    W, H, c, t = ctx.W, 340, ctx.c, T[ctx.lang]
    floaters = [("&lt;/&gt;", 90, 80, 0, 28), ("{ }", 1080, 70, 1.5, 30), ("C#", 1010, 270, .8, 24),
                (".NET", 150, 280, 2.2, 22), ("λ", 980, 160, 3, 26), ("=&gt;", 230, 150, 1.1, 22),
                ("SQL", 1110, 200, 2.6, 18), ("API", 60, 190, 3.4, 18)]
    fl = "\n    ".join(
        f'<text class="mono float" x="{x}" y="{y}" font-size="{s}" fill="{c["TEXT"]}" opacity="{c["CODE"]}" '
        f'style="animation-delay:-{d}s">{tx}</text>' for tx, x, y, d, s in floaters)
    widths = [210 if not ctx.rtl else 170, 220, 260]
    gap = 16
    px = (W - sum(widths) - gap * 2) / 2
    cols = [c["BLUE"], c["PURPLE"], c["PINK"]]
    pills = []
    labels = t["pills"] if not ctx.rtl else list(reversed(t["pills"]))
    cols = cols if not ctx.rtl else list(reversed(cols))
    widths = widths if not ctx.rtl else list(reversed(widths))
    for i, (label, col, pw) in enumerate(zip(labels, cols, widths)):
        pills.append(
            f'<g class="fadeUp" style="animation-delay:{1.2 + i * .15}s">'
            f'<rect x="{px}" y="232" width="{pw}" height="36" rx="18" fill="{col}" fill-opacity="{c["PILL"]}" stroke="{col}" stroke-opacity=".7"/>'
            f'<text x="{px + pw / 2}" y="256" text-anchor="middle" font-size="15" font-weight="600" fill="{c["TEXT"]}">{esc(label)}</text></g>')
        px += pw + gap
    bw = 196 if not ctx.rtl else 210
    dot_x = W / 2 - bw / 2 + 22 if not ctx.rtl else W / 2 + bw / 2 - 22
    text_x = W / 2 + 10 if not ctx.rtl else W / 2 - 10
    name_size = 64 if not ctx.rtl else 68
    body = f"""
  <rect width="{W}" height="{H}" rx="18" fill="{c['BG']}"/>
  <g clip-path="url(#clip)">
    <rect width="{W}" height="{H}" fill="url(#grid)"/>
    <circle cx="220" cy="60" r="180" fill="url(#orbBlue)" class="float"/>
    <circle cx="1000" cy="300" r="220" fill="url(#orbPink)" class="float" style="animation-delay:-3s"/>
    <circle cx="640" cy="-40" r="160" fill="url(#orbPurple)" class="float" style="animation-delay:-1.5s"/>
    {fl}
  </g>
  <rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="url(#brand)" stroke-opacity=".6"/>
  <g class="fadeUp" style="animation-delay:.1s">
    <rect x="{W / 2 - bw / 2}" y="38" width="{bw}" height="30" rx="15" fill="{c['GREEN']}" fill-opacity=".12" stroke="{c['GREEN']}" stroke-opacity=".6"/>
    <circle cx="{dot_x}" cy="53" r="5" fill="{c['GREEN']}" class="pulse"/>
    <circle cx="{dot_x}" cy="53" r="5" fill="{c['GREEN']}"/>
    <text x="{text_x}" y="58" text-anchor="middle" font-size="14" font-weight="600" fill="{c['GREEN']}">{esc(t['open'])}</text>
  </g>
  <text class="fadeUp" style="animation-delay:.3s" x="{W / 2}" y="138" text-anchor="middle" font-size="{name_size}" font-weight="800" fill="url(#brandShift)" letter-spacing="{0 if ctx.rtl else 1}">{esc(t['name'])}</text>
  <text class="fadeUp"{ctx.dir_attr()} style="animation-delay:.6s" x="{W / 2}" y="182" text-anchor="middle" font-size="24" font-weight="600" fill="{c['TEXT']}">{esc(t['title'])}</text>
  <text class="fadeUp{'' if ctx.rtl else ' mono'}"{ctx.dir_attr()} style="animation-delay:.9s" x="{W / 2}" y="212" text-anchor="middle" font-size="15" fill="{c['MUTED']}">{esc(t['tagline'])}</text>
  {''.join(pills)}
  <text class="fadeIn"{ctx.dir_attr()} style="animation-delay:1.8s" x="{W / 2}" y="306" text-anchor="middle" font-size="14" fill="{c['MUTED']}">{esc(t['foot'])}</text>
"""
    s1, s2, s3 = ("#5AB8F0", "#A78BFA", c["PINK"]) if ctx.theme == "dark" else ("#0969DA", "#8250DF", c["PINK"])
    defs = f"""
    <clipPath id="clip"><rect width="{W}" height="{H}" rx="18"/></clipPath>
    <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
      <path d="M40 0H0V40" fill="none" stroke="{c['TEXT']}" stroke-opacity="{c['GRID']}"/>
    </pattern>
    <radialGradient id="orbBlue"><stop offset="0" stop-color="{c['BLUE']}" stop-opacity="{c['ORB']}"/><stop offset="1" stop-color="{c['BLUE']}" stop-opacity="0"/></radialGradient>
    <radialGradient id="orbPink"><stop offset="0" stop-color="{c['PINK']}" stop-opacity="{c['ORB'] * .8:.2f}"/><stop offset="1" stop-color="{c['PINK']}" stop-opacity="0"/></radialGradient>
    <radialGradient id="orbPurple"><stop offset="0" stop-color="{c['PURPLE']}" stop-opacity="{c['ORB'] * .8:.2f}"/><stop offset="1" stop-color="{c['PURPLE']}" stop-opacity="0"/></radialGradient>
    <linearGradient id="brandShift" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{s1}"><animate attributeName="stop-color" values="{s1};{s3};{s2};{s1}" dur="8s" repeatCount="indefinite"/></stop>
      <stop offset=".5" stop-color="{s2}"><animate attributeName="stop-color" values="{s2};{s1};{s3};{s2}" dur="8s" repeatCount="indefinite"/></stop>
      <stop offset="1" stop-color="{s3}"><animate attributeName="stop-color" values="{s3};{s2};{s1};{s3}" dur="8s" repeatCount="indefinite"/></stop>
    </linearGradient>"""
    write("hero", ctx, H, body, extra_defs=defs)


# ------------------------------------------------------------------ IMPACT
def impact(ctx):
    W, H, c = ctx.W, 190, ctx.c
    keys = ["BLUE", "PURPLE", "GREEN", "GOLD", "PINK"]
    fracs = [.40, .25, .999, .93, 1.0]
    gap, n = 16, 5
    cw = (W - gap * (n - 1)) / n
    out = []
    for i, ((num, label, sub), k, frac) in enumerate(zip(T[ctx.lang]["impact"], keys, fracs)):
        col = c[k]
        x = ctx.rx(i * (cw + gap), cw)
        d = .15 + i * .15
        bar_x = x + 24
        out.append(f"""
  <g class="fadeUp" style="animation-delay:{d:.2f}s">
    <rect x="{x + .5}" y="10.5" width="{cw - 1}" height="{H - 21}" rx="14" fill="{c['CARD']}" stroke="{c['BORDER']}"/>
    <rect x="{x + 24}" y="10.5" width="{cw - 48}" height="3" rx="1.5" fill="{col}"/>
    <text x="{x + cw / 2}" y="82" text-anchor="middle" font-size="44" font-weight="800" fill="{col}" direction="ltr">{esc(num)}</text>
    <text x="{x + cw / 2}" y="112" text-anchor="middle" font-size="16" font-weight="600" fill="{c['TEXT']}"{ctx.dir_attr()}>{esc(label)}</text>
    <text x="{x + cw / 2}" y="134" text-anchor="middle" font-size="13" fill="{c['MUTED']}"{ctx.dir_attr()}>{esc(sub)}</text>
    <rect x="{bar_x}" y="152" width="{cw - 48}" height="6" rx="3" fill="{c['BORDER']}"/>
    <rect class="grow" style="animation-delay:{d + .4:.2f}s" x="{ctx.rx(0, 0) if False else (bar_x if not ctx.rtl else bar_x + (cw - 48) * (1 - frac))}" y="152" width="{(cw - 48) * frac:.1f}" height="6" rx="3" fill="{col}"/>
  </g>""")
    write("impact", ctx, H, "".join(out))


# ------------------------------------------------------------------ SKILLS
def skills(ctx):
    W, c = ctx.W, ctx.c
    cols, gap, ch = 2, 20, 200
    cw = (W - gap) / cols
    items = SKILLS[ctx.lang]
    rows = (len(items) + 1) // cols
    H = int(rows * ch + (rows - 1) * gap + 20)
    out = []
    for i, (title, level, frac, key, desc, tags) in enumerate(items):
        col = c[key]
        r, cc = divmod(i, cols)
        x0, y = cc * (cw + gap), 10 + r * (ch + gap)      # logical (LTR) left edge
        X = lambda dx: ctx.x(x0 + dx)                      # mirrored point inside card
        BX = lambda dx, w: ctx.rx(x0 + dx, w)              # mirrored box inside card
        d = .1 + i * .12
        l1, l2 = wrap(desc, 64 if not ctx.rtl else 60)
        tag_svg, tx = [], 28
        for tg in tags:
            tw = 16 + len(tg) * 7.6
            tag_svg.append(f'<rect x="{BX(tx, tw):.0f}" y="{y + 148}" width="{tw:.0f}" height="26" rx="13" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".45"/>'
                           f'<text x="{X(tx + tw / 2):.0f}" y="{y + 166}" text-anchor="middle" font-size="12.5" font-weight="600" fill="{c["TEXT"]}" direction="ltr">{esc(tg)}</text>')
            tx += tw + 8
        bar_w = cw - 56
        fill_w = bar_w * frac
        out.append(f"""
  <g class="fadeUp" style="animation-delay:{d:.2f}s">
    <rect x="{x0 + .5 if not ctx.rtl else ctx.rx(x0, cw) + .5}" y="{y + .5}" width="{cw - 1}" height="{ch - 1}" rx="16" fill="{c['CARD']}" stroke="{c['BORDER']}"/>
    <rect x="{BX(.5, 4)}" y="{y + 20}" width="4" height="{ch - 40}" rx="2" fill="{col}"/>
    <circle cx="{X(40)}" cy="{y + 40}" r="14" fill="{col}" fill-opacity=".18"/>
    <circle cx="{X(40)}" cy="{y + 40}" r="5" fill="{col}"/>
    <text x="{X(64)}" y="{y + 47}" text-anchor="{ctx.start()}" font-size="20" font-weight="700" fill="{c['TEXT']}"{ctx.dir_attr()}>{esc(title)}</text>
    <rect x="{BX(cw - 118, 92)}" y="{y + 26}" width="92" height="26" rx="13" fill="{col}" fill-opacity=".18"/>
    <text x="{X(cw - 72)}" y="{y + 44}" text-anchor="middle" font-size="13" font-weight="700" fill="{col}">{esc(level)}</text>
    <rect x="{BX(28, bar_w)}" y="{y + 68}" width="{bar_w}" height="6" rx="3" fill="{c['BORDER']}"/>
    <rect class="grow" style="animation-delay:{d + .35:.2f}s" x="{BX(28, fill_w):.1f}" y="{y + 68}" width="{fill_w:.1f}" height="6" rx="3" fill="{col}"/>
    <text x="{X(28)}" y="{y + 104}" text-anchor="{ctx.start()}" font-size="14.5" fill="{c['MUTED']}"{ctx.dir_attr()}>{esc(l1)}</text>
    <text x="{X(28)}" y="{y + 126}" text-anchor="{ctx.start()}" font-size="14.5" fill="{c['MUTED']}"{ctx.dir_attr()}>{esc(l2)}</text>
    {''.join(tag_svg)}
  </g>""")
    write("skills", ctx, H, "".join(out))


# ------------------------------------------------------------------ TIMELINE
def timeline(ctx):
    W, c = ctx.W, ctx.c
    kind_col = {"work": c["PINK"], "edu": c["LILAC"], "comm": c["GOLD"]}
    items = TIMELINE[ctx.lang]
    step, top, n = 92, 60, len(items)
    H = top + n * step - 10
    cx = W / 2
    line_len = (n - 1) * step + 40
    out = [f"""
  <line x1="{cx}" y1="{top - 20}" x2="{cx}" y2="{top - 20 + line_len}" stroke="{c['BORDER']}" stroke-width="3" stroke-linecap="round"/>
  <line class="draw" x1="{cx}" y1="{top - 20}" x2="{cx}" y2="{top - 20 + line_len}" stroke="url(#vbrand)" stroke-width="3" stroke-linecap="round" stroke-dasharray="{line_len}"/>"""]
    cw = 500
    for i, (date, title, sub, kind) in enumerate(items):
        col = kind_col[kind]
        y = top + i * step
        left = (i % 2 == 0) != ctx.rtl          # visual side
        x = cx - 40 - cw if left else cx + 40
        d = .3 + i * .22
        anchor_x = x + cw if left else x
        # text starts at the side away from the centre line in LTR, mirrored in RTL
        tx = x + cw - 24 if ctx.rtl else x + 24
        accent_x = x + cw - 4 if left else x + .5
        out.append(f"""
  <g class="fadeUp" style="animation-delay:{d:.2f}s">
    <line x1="{anchor_x}" y1="{y + 10}" x2="{cx}" y2="{y + 10}" stroke="{col}" stroke-opacity=".5" stroke-dasharray="4 4"/>
    <rect x="{x + .5}" y="{y - 26}" width="{cw}" height="72" rx="14" fill="{c['CARD']}" stroke="{c['BORDER']}"/>
    <rect x="{accent_x}" y="{y - 12}" width="4" height="44" rx="2" fill="{col}"/>
    <text x="{tx}" y="{y - 2}" text-anchor="{ctx.start()}" font-size="13" font-weight="700" fill="{col}" class="{'' if ctx.rtl else 'mono'}"{ctx.dir_attr()}>{esc(date)}</text>
    <text x="{tx}" y="{y + 20}" text-anchor="{ctx.start()}" font-size="17" font-weight="700" fill="{c['TEXT']}"{ctx.dir_attr()}>{esc(title)}</text>
    <text x="{tx}" y="{y + 39}" text-anchor="{ctx.start()}" font-size="13.5" fill="{c['MUTED']}"{ctx.dir_attr()}>{esc(sub)}</text>
    <circle cx="{cx}" cy="{y + 10}" r="9" fill="{col}" class="pulse" style="animation-delay:{d:.2f}s"/>
    <circle cx="{cx}" cy="{y + 10}" r="8" fill="{c['BG']}" stroke="{col}" stroke-width="3"/>
  </g>""")
    legend = list(zip(T[ctx.lang]["legend"], [c["PINK"], c["LILAC"], c["GOLD"]]))
    widths = [40 + len(nm) * 8.5 for nm, _ in legend]
    lx = cx - sum(widths) / 2
    leg = []
    order = legend if not ctx.rtl else list(reversed(legend))
    worder = widths if not ctx.rtl else list(reversed(widths))
    for (nm, col), w in zip(order, worder):
        if ctx.rtl:
            leg.append(f'<circle cx="{lx + w - 14}" cy="18" r="6" fill="{col}"/><text x="{lx + w - 26}" y="23" text-anchor="start" direction="rtl" font-size="14" fill="{c["MUTED"]}">{esc(nm)}</text>')
        else:
            leg.append(f'<circle cx="{lx}" cy="18" r="6" fill="{col}"/><text x="{lx + 12}" y="23" font-size="14" fill="{c["MUTED"]}">{esc(nm)}</text>')
        lx += w
    out.insert(0, f'<g class="fadeIn">{"".join(leg)}</g>')
    extra = f"""
  .draw {{ animation: draw 2.6s ease-out backwards; }}
  @keyframes draw {{ from {{ stroke-dashoffset: {line_len}; }} to {{ stroke-dashoffset: 0; }} }}
"""
    defs = f"""
    <linearGradient id="vbrand" x1="0" y1="{top - 20}" x2="0" y2="{top - 20 + line_len}" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="{c['PINK']}"/><stop offset=".5" stop-color="{c['BLUE']}"/><stop offset="1" stop-color="{c['LILAC']}"/></linearGradient>"""
    write("timeline", ctx, H, "".join(out), extra_css=extra, extra_defs=defs)


# ------------------------------------------------------------------ DIVIDER
def divider(ctx):
    W, H, c = ctx.W, 8, ctx.c
    body = f"""
  <rect y="3" width="{W}" height="2" rx="1" fill="{c['BORDER']}"/>
  <rect class="shine" y="2" width="360" height="4" rx="2" fill="url(#shineG)"/>
"""
    frm, to = ("1200px", "-360px") if ctx.rtl else ("-360px", "1200px")
    extra = f"""
  .shine {{ animation: shine 4s ease-in-out infinite; }}
  @keyframes shine {{ from {{ transform: translateX({frm}); }} to {{ transform: translateX({to}); }} }}
"""
    defs = f"""
    <linearGradient id="shineG"><stop offset="0" stop-color="{c['BLUE']}" stop-opacity="0"/>
      <stop offset=".3" stop-color="{c['BLUE']}"/><stop offset=".6" stop-color="{c['PURPLE']}"/><stop offset=".85" stop-color="{c['PINK']}"/>
      <stop offset="1" stop-color="{c['PINK']}" stop-opacity="0"/></linearGradient>"""
    write("divider", ctx, H, body, extra_css=extra, extra_defs=defs)


for lang in ("en", "ar"):
    for theme in ("dark", "light"):
        ctx = Ctx(lang, theme, 1200)
        hero(ctx); impact(ctx); skills(ctx); timeline(ctx)
        if lang == "en":
            divider(ctx)
