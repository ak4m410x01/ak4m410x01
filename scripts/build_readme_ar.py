"""
Builds README.ar.md (Arabic, right-to-left) from the website's Arabic content
so the GitHub profile and the portfolio site never drift apart.

  python scripts/build_readme_ar.py
"""
import json, re
from urllib.parse import quote
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
c = json.loads((ROOT / "website" / "content" / "ar.json").read_text(encoding="utf-8"))

RESUME = "https://drive.google.com/file/d/1tCi71RwozvA6SH-KT-XtZad9-Rx9alqv/view"
SITE = "https://ak4m410x01.vercel.app"


def md(html):
    """<strong>x</strong> -> **x** (the only inline HTML used in content)."""
    return re.sub(r"</?strong>", "**", html)


def pic(name, alt, width="100%"):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/svg/{name}.svg">'
            f'<source media="(prefers-color-scheme: light)" srcset="./assets/svg/{name}-light.svg">'
            f'<img width="{width}" alt="{alt}" src="./assets/svg/{name}.svg" /></picture>')


DIV = '<p align="center">' + pic("divider", "") + '</p>'
h, a, s, x, p, ach, ex, k = (c[n] for n in ("hero", "about", "skills", "experience", "projects", "achievements", "excellence", "contact"))

out = []
w = out.append
w('<div dir="rtl" lang="ar">\n')
w(f'<p align="center">\n  <a href="./README.md">English</a> &nbsp;|&nbsp; <b>🌐 العربية</b> &nbsp;·&nbsp; <a href="{SITE}/ar/"><b>✨ الموقع التفاعلي (فاتح/داكن · عربي/إنجليزي)</b></a>\n</p>\n')
w(f'<p align="center">\n  <a href="{SITE}/ar/">{pic("hero-ar", h["name"] + " — " + h["title"])}</a>\n</p>\n')
w(f'''<div align="center">

### 🚀 {h["title"]}

<a href="https://github.com/ak4m410x01"><img src="https://readme-typing-svg.demolab.com?font=Cairo&weight=700&size=20&duration=3000&pause=800&color=0E75B6&center=true&vCenter=true&width=620&lines={";".join(quote(t) for t in h["typing"])}" alt="{h["typingPrefix"]}" /></a>

<img src="https://komarev.com/ghpvc/?username=ak4m410x01&label=Profile%20Views&color=0e75b6&style=flat" alt="Profile Views" />
<img src="https://img.shields.io/badge/Open%20to%20Opportunities-Yes!-brightgreen" alt="{h["badge"]}" />
<img src="https://img.shields.io/badge/Experience-3%2B%20Years-orange" alt="3+ Years" />
<img src="https://img.shields.io/badge/Based%20in-Cairo%2C%20Egypt-red" alt="{h["location"]}" />

<p><a href="{RESUME}"><img src="https://img.shields.io/badge/📄%20Download%20Resume-4285F4?style=for-the-badge" alt="{h["ctaPrimary"]}"></a> <a href="mailto:abdullah.kamal0x01@gmail.com"><img src="https://img.shields.io/badge/✉️%20Hire%20Me-f85d7f?style=for-the-badge" alt="{c["ui"]["hireMe"]}"></a> <a href="{SITE}/ar/"><img src="https://img.shields.io/badge/🌐%20Portfolio-000000?style=for-the-badge" alt="Portfolio"></a></p>

</div>
''')
w(DIV)

# at a glance
w("\n## ⚡ نظرة سريعة\n")
w("| | |\n|---|---|")
for f in a["facts"]:
    w(f"| **{f['k']}** | {f['v']} |")
w(f"| **الحالي** | {h['currently']} |\n")
w(f'<p align="center">{pic("impact-ar", " · ".join(st["label"] for st in c["stats"]))}</p>\n')
w(DIV)

# contact badges (same links as the English README)
w('''
## 🌐 تواصل معي

<p align="center">
 <a href="https://ak4m410x01.vercel.app"><img src="https://img.shields.io/badge/Website-000000?style=for-the-badge&logo=About.me&logoColor=white"></a>
 <a href="https://ak4m410x01.notion.site/Portfolio-27e4b16f264280ea9e3dcc880c060ca1"><img src="https://img.shields.io/badge/Notion%20Portfolio-000000?style=for-the-badge&logo=notion&logoColor=white"></a>
 <a href="mailto:abdullah.kamal0x01@gmail.com"><img src="https://img.shields.io/badge/Gmail-D14836?style=for-the-badge&logo=gmail&logoColor=white"></a>
 <a href="mailto:abdullah.kamal0x01@outlook.com"><img src="https://img.shields.io/badge/Outlook-0078D4?style=for-the-badge&logo=microsoft-outlook&logoColor=white"></a>
 <a href="https://linkedin.com/in/ak4m410x01"><img src="https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white"></a>
 <a href="https://drive.google.com/file/d/1tCi71RwozvA6SH-KT-XtZad9-Rx9alqv/view"><img src="https://img.shields.io/badge/Resume-4285F4?style=for-the-badge&logo=google-drive&logoColor=white"></a>
 <a href="http://wa.me/201040534161"><img src="https://img.shields.io/badge/WhatsApp-25D366?style=for-the-badge&logo=whatsapp&logoColor=white"></a>
 <a href="https://t.me/ak4m410x01"><img src="https://img.shields.io/badge/Telegram-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white"></a>
 <a href="https://leetcode.com/ak4m410x01/"><img src="https://img.shields.io/badge/LeetCode-FFA116?style=for-the-badge&logo=LeetCode&logoColor=black"></a>
 <a href="https://codeforces.com/profile/ak4m410x01"><img src="https://img.shields.io/badge/Codeforces-445f9d?style=for-the-badge&logo=Codeforces&logoColor=white"></a>
</p>
''')
w(DIV)

# about
w(f"\n## 👨‍💻 {a['title']}\n\n{md(a['lead'])}\n\n### 🎯 {a['bringTitle']}")
for b in a["bring"]:
    w(f"- {b['icon']} **{b['title']}** – {b['text']}")
w(f"\n### 🚀 {a['philosophyTitle']}\n> *«{a['philosophy']}»*\n")
w(DIV)

# skills
w(f"\n## 🛠 {s['title']}\n")
w(f'<p align="center">{pic("skills-ar", " · ".join(f"{k['title']} ({k['level']})" for k in s["cards"]))}</p>\n')
w('<p align="center"><img src="https://skillicons.dev/icons?i=cs,dotnet,ts,js,java,py,c,cpp,react,nextjs,nodejs,spring,tailwind,bootstrap,html,css&perline=16" alt="Languages & Frameworks" /><br/><br/>'
  '<img src="https://skillicons.dev/icons?i=postgres,mysql,mongodb,redis,rabbitmq,docker,kubernetes,aws,azure,nginx,jenkins,githubactions,git,github,linux,postman,visualstudio,vscode&perline=18" alt="Data, Cloud & Tools" /></p>\n')
w(f"<details open>\n<summary><b>📚 {s['allTitle']}</b></summary>\n<br/>\n\n| المجال | المهارات |\n|---|---|")
for g in s["groups"]:
    w(f"| **{g['name']}** | <span dir=\"ltr\">{', '.join(f'`{i}`' for i in g['items'])}</span> |")
w("\n</details>\n")
w(DIV)

# experience
w(f"\n## 💼 {x['title']}\n")
w(f'<details open>\n<summary><b>🗺️ المسيرة المهنية (الأحدث أولًا)</b></summary>\n<br/>\n<p align="center">{pic("timeline-ar", "المسيرة المهنية")}</p>\n</details>\n')
for it in x["items"]:
    w(f"### {it['role']} — *{it['company']}*\n`{it['period']}` · 📍 {it['location']}\n> **{it['headline']}** – {it['summary']}")
    for b in it["bullets"]:
        w(f"- {b}")
    w("")
w(DIV)

# projects
w(f"\n## 🚀 {p['title']}\n\n| المشروع | ما هو | التقنيات | النتيجة |\n|---|---|---|---|")
for it in p["items"]:
    w(f"| {it['icon']} [**{it['name']}**]({it['url']}) | {it['subtitle']} | {' · '.join(it['stack'][:4])} | {it['result']} |")
w("\n<sub>👇 افتح أي مشروع لعرض التفاصيل التقنية الكاملة</sub>\n")
for it in p["items"]:
    w(f"<details>\n<summary><b>{it['icon']} {it['name']} — {it['subtitle']}</b> &nbsp;<code>{it['period']}</code></summary>\n<br/>\n\n"
      f"**[{it['name']}]({it['url']})** | {' '.join(f'`{t}`' for t in it['stack'])}")
    for b in it["bullets"]:
        w(f"- {b}")
    w("</details>\n")
w(f"> 💡 {md(p['insight'])}\n")
w(DIV)

# achievements
w(f"\n## 🏆 {ach['title']}\n")
for key, title in (("awards", ach["awardsTitle"]), ("education", ach["eduTitle"]), ("community", ach["communityTitle"])):
    w(f"### {title}")
    for i in ach[key]:
        date = f" `({i['date']})`" if i["date"] else ""
        w(f"- {i['icon']} **{i['title']}** — {i['org']}{date}  \n  *{i['text']}*")
    w("")
w(DIV)

# github stats (same cards as EN)
w('''
## 📈 إحصائيات GitHub

<div align="center">

<img height="170" src="https://denvercoder1-github-readme-stats.vercel.app/api?username=ak4m410x01&show_icons=true&count_private=true&theme=react&hide_border=true&bg_color=0D1117&title_color=FFFFFF&icon_color=FFFFFF&text_color=FFFFFF&include_all_commits=true" alt="GitHub Stats" />
<img height="170" src="https://denvercoder1-github-readme-stats.vercel.app/api/top-langs/?username=ak4m410x01&langs_count=8&layout=compact&theme=react&hide_border=true&bg_color=0D1117&title_color=FFFFFF&text_color=FFFFFF&exclude_repo=github-readme-stats,ak4m410x01.github.io" alt="Top Languages" />

<img src="https://streak-stats.demolab.com?user=ak4m410x01&theme=radical&hide_border=true&background=0D1117&fire=DD2727&currStreakNum=FFFFFF&currStreakLabel=FFFFFF" alt="GitHub Streak" />

</div>
''')
w(DIV)

# excellence
w(f"\n## 📊 {ex['title']}\n\n| **المجال** | **منهجي وتركيزي** |\n|---|---|")
for i in ex["items"]:
    w(f"| **{i['icon']} {i['title']}** | {i['text']} |")
w("")
w(DIV)

# contact
w(f"\n## 📫 {k['title']}\n\n{k['intro']}\n\n### 🔭 {k['exploringTitle']}")
for i in k["exploring"]:
    w(f"- **{i['t']}** – {i['d']}")
w(f"\n### ✅ {k['openTitle']}")
for i in k["open"]:
    w(f"- **{i['t']}** – {i['d']}")
w(f"\n🌍 **{k['languagesTitle']}:** {k['languages']}\n")
w(f'''<p align="center">
  <a href="mailto:abdullah.kamal0x01@gmail.com"><img src="https://img.shields.io/badge/📬%20Email%20Me-D14836?style=for-the-badge" alt="راسلني"></a>
  <a href="https://linkedin.com/in/ak4m410x01"><img src="https://img.shields.io/badge/💼%20LinkedIn-0077B5?style=for-the-badge" alt="LinkedIn"></a>
  <a href="{RESUME}"><img src="https://img.shields.io/badge/📄%20View%20Resume-4285F4?style=for-the-badge" alt="السيرة الذاتية"></a>
</p>

<p align="center"><i>🚀 {k["quote"]}</i></p>
''')
w(DIV)
w('''
## 🐍 لعبة الثعبان على المساهمات
<p align="center"><img src="./assets/images/github-contribution-grid-snake.svg" alt="Snake Game"/></p>

<p align="center"><sub>⭐ إن أعجبك عملي، ضع نجمة على أحد المستودعات أو تابعني — هذا يساعد كثيرًا!</sub></p>

</div>
''')

(ROOT / "README.ar.md").write_text("\n".join(out), encoding="utf-8")
print("wrote README.ar.md")
