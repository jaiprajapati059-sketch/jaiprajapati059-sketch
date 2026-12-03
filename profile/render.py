import os
import re
import io
import json
import math
import base64
import random
import html
import urllib.request
from datetime import datetime, timezone
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.subset import Subsetter, Options

# ==========================================
# 1. USER PROFILE & DESIGN SYSTEM CONFIG
# ==========================================
USER_CONFIG = {
    "name": "Jai Prajapati",
    "username": os.getenv("GITHUB_USERNAME", "jaiprajapati059-sketch"),
    "roles": [
        "Computer Engineer",
        "Full-Stack & ML Developer",
        "Spatial Web & 3D Creator",
        "Hackathon Builder"
    ],
    "location": "Maharashtra, India",
    "college": "SVKM's NMIMS (Computer Engineering)",
    "learning": "Satellite ML, Spatial Computing & Distributed Systems",
    "top_skills": [
        "Python", "Java", "C++", "JavaScript", "React", "Node.js",
        "TensorFlow", "Three.js", "Flutter", "SQL", "Git", "Docker"
    ],
    "projects": [
        {
            "file": "11a-project-1.svg",
            "name": "AeroSentinel",
            "desc": "Satellite-driven flood impact mapping and disaster intelligence pipeline using Sentinel-1/2 imagery.",
            "lang": "Python",
            "tech": ["python", "tensorflow", "react"],
            "bg": "#FF8A3D"
        },
        {
            "file": "11b-project-2.svg",
            "name": "ar-spatial-canvas",
            "desc": "Webcam hand-tracking 3D spatial interface built with MediaPipe Hands and Three.js.",
            "lang": "JavaScript",
            "tech": ["javascript", "threejs", "react"],
            "bg": "#FF9EB1"
        },
        {
            "file": "11c-project-3.svg",
            "name": "EquiScan",
            "desc": "AI agent workflow engineered for automated equity and accessibility auditing.",
            "lang": "Python",
            "tech": ["python", "javascript", "github"],
            "bg": "#8FD694"
        },
        {
            "file": "11d-project-4.svg",
            "name": "jaiportfolio-one",
            "desc": "Interactive developer portfolio featuring a real-time rotating 3D particle sphere.",
            "lang": "JavaScript",
            "tech": ["react", "threejs", "javascript"],
            "bg": "#FFD45C"
        }
    ],
    "cp_stats": [
        {"platform": "LeetCode", "icon": "leetcode", "count": "250+", "label": "Problems Solved", "bg": "#FF8A3D", "pct": 72},
        {"platform": "CodeChef", "icon": "codechef", "count": "3★", "label": "Competitive Coder", "bg": "#FF9EB1", "pct": 65},
        {"platform": "GeeksforGeeks", "icon": "geeksforgeeks", "count": "180+", "label": "DSA & Core CS", "bg": "#8FD694", "pct": 78},
        {"platform": "HackerRank", "icon": "hackerrank", "count": "5★", "label": "Python & SQL Gold", "bg": "#FFD45C", "pct": 85}
    ]
}

PALETTE = {
    "bg": "#0F1012",
    "border": "#26292E",
    "text": "#F3EEE6",
    "muted": "#A29C94",
    "tangerine": "#FF8A3D",
    "butter": "#FFD45C",
    "sage": "#8FD694",
    "blush": "#FF9EB1",
    "heat": ["#1C1E22", "#2E4429", "#4C7A38", "#8FD694", "#FFD45C", "#FF8A3D"]
}

STATIC_MODE = os.getenv("STATIC", "0") == "1"
OUT_DIR = os.path.join("profile", "cards")
os.makedirs(OUT_DIR, exist_ok=True)

with open(os.path.join("profile", "icons.json"), "r", encoding="utf-8") as f:
    ICONS = json.load(f)

def esc(s):
    """Strictly escape XML entities (&, <, >, quotes) for GitHub SVG sanitization."""
    return html.escape(str(s), quote=True)

# ==========================================
# 2. FONT SUBSETTING & HMTX MEASUREMENT
# ==========================================
class FontEngine:
    def __init__(self, font_paths):
        self.fonts = {}
        for key, path in font_paths.items():
            if os.path.exists(path):
                self.fonts[key] = TTFont(path)

    def measure_text(self, font_key, text, font_size):
        """Measure exact pixel width using the font's horizontal metrics (hmtx) table."""
        if font_key not in self.fonts:
            return len(text) * font_size * 0.56
        font = self.fonts[font_key]
        cmap = font.getBestCmap()
        hmtx = font["hmtx"].metrics
        upem = font["head"].unitsPerEm
        total_units = 0
        for ch in text:
            glyph_name = cmap.get(ord(ch))
            if glyph_name and glyph_name in hmtx:
                total_units += hmtx[glyph_name][0]
            else:
                total_units += upem * 0.5
        return (total_units / upem) * font_size

    def subset_to_data_uri(self, font_key, chars_used):
        """Subset font to exact characters used in a card and return base64 WOFF data URI."""
        if font_key not in self.fonts:
            return ""
        font = TTFont(self.fonts[font_key].reader.file.name)
        options = Options()
        options.flavor = "woff"
        options.desubroutinize = True
        subsetter = Subsetter(options=options)
        subsetter.populate(text="".join(set(chars_used + " ")))
        subsetter.subset(font)
        buf = io.BytesIO()
        font.save(buf)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:font/woff;base64,{b64}"

FONTS = FontEngine({
    "bricolage_500": "profile/fonts/bricolage-grotesque-latin-500-normal.woff",
    "bricolage_700": "profile/fonts/bricolage-grotesque-latin-700-normal.woff",
    "bricolage_800": "profile/fonts/bricolage-grotesque-latin-800-normal.woff",
    "mono_400": "profile/fonts/fragment-mono-latin-400-normal.woff",
})

# ==========================================
# 3. GITHUB GRAPHQL & ACHIEVEMENTS SCRAPER
# ==========================================
def fetch_github_data():
    token = os.getenv("GITHUB_TOKEN")
    username = USER_CONFIG["username"]
    if not token:
        return sample_github_data()

    query = """
    query($login: String!) {
      user(login: $login) {
        createdAt
        followers { totalCount }
        repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
          totalCount
          nodes {
            stargazerCount
            languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
              edges { size node { name color } }
            }
          }
        }
        contributionsCollection {
          totalCommitContributions
          totalPullRequestContributions
          totalIssueContributions
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "Profile-Card-Renderer"
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if "errors" in data:
                return sample_github_data()
            return parse_graphql(data["data"]["user"])
    except Exception:
        return sample_github_data()

def sample_github_data():
    random.seed(42)
    weeks = []
    for w in range(53):
        days = []
        for d in range(7):
            cnt = random.choice([0, 0, 1, 2, 4, 7, 11])
            days.append({"date": f"2026-W{w:02d}-{d}", "contributionCount": cnt})
        weeks.append({"contributionDays": days})
    return {
        "is_sample": True,
        "commits": 842,
        "prs": 34,
        "issues": 19,
        "stars": 68,
        "followers": 45,
        "repos": 24,
        "years": 3,
        "total_contribs": 1120,
        "weeks": weeks,
        "languages": [
            {"name": "Python", "pct": 44.2, "color": "#FF8A3D"},
            {"name": "JavaScript", "pct": 26.8, "color": "#FFD45C"},
            {"name": "Java", "pct": 16.5, "color": "#8FD694"},
            {"name": "C++", "pct": 12.5, "color": "#FF9EB1"}
        ]
    }

def parse_graphql(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    repos = user["repositories"]["nodes"]
    stars = sum(r["stargazerCount"] for r in repos)
    lang_bytes = {}
    for r in repos:
        for edge in r["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_bytes[name] = lang_bytes.get(name, 0) + edge["size"]
    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:4]
    accents = [PALETTE["tangerine"], PALETTE["butter"], PALETTE["sage"], PALETTE["blush"]]
    languages = [
        {"name": k, "pct": round((v / total_bytes) * 100, 1), "color": accents[i % 4]}
        for i, (k, v) in enumerate(top_langs)
    ]
    created_year = int(user["createdAt"][:4])
    years = max(1, datetime.now(timezone.utc).year - created_year)
    return {
        "is_sample": False,
        "commits": user["contributionsCollection"]["totalCommitContributions"],
        "prs": user["contributionsCollection"]["totalPullRequestContributions"],
        "issues": user["contributionsCollection"]["totalIssueContributions"],
        "stars": stars,
        "followers": user["followers"]["totalCount"],
        "repos": user["repositories"]["totalCount"],
        "years": years,
        "total_contribs": cal["totalContributions"],
        "weeks": cal["weeks"],
        "languages": languages
    }

# ==========================================
# 4. SVG DOCUMENT WRAPPER (NO JS, REDUCED MOTION, STATIC=1)
# ==========================================
def wrap_svg(width, height, used_text, css_rules, body_svg):
    w800 = FONTS.subset_to_data_uri("bricolage_800", used_text)
    w700 = FONTS.subset_to_data_uri("bricolage_700", used_text)
    w500 = FONTS.subset_to_data_uri("bricolage_500", used_text)
    m400 = FONTS.subset_to_data_uri("mono_400", used_text)

    static_override = ""
    if STATIC_MODE:
        static_override = "* { animation: none !important; transition: none !important; }"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <style>
    @font-face {{ font-family: 'Bricolage'; font-weight: 800; src: url('{w800}') format('woff'); }}
    @font-face {{ font-family: 'Bricolage'; font-weight: 700; src: url('{w700}') format('woff'); }}
    @font-face {{ font-family: 'Bricolage'; font-weight: 500; src: url('{w500}') format('woff'); }}
    @font-face {{ font-family: 'FragmentMono'; font-weight: 400; src: url('{m400}') format('woff'); }}
    .title {{ font-family: 'Bricolage', sans-serif; font-weight: 800; fill: {PALETTE["text"]}; }}
    .heading {{ font-family: 'Bricolage', sans-serif; font-weight: 700; fill: {PALETTE["text"]}; }}
    .body {{ font-family: 'Bricolage', sans-serif; font-weight: 500; fill: {PALETTE["text"]}; }}
    .mono {{ font-family: 'FragmentMono', monospace; font-weight: 400; }}
    @media (prefers-reduced-motion: reduce) {{
      * {{ animation: none !important; transition: none !important; }}
    }}
    {static_override}
    {css_rules}
  </style>
  <rect x="0.5" y="0.5" width="{width-1}" height="{height-1}" rx="18" fill="{PALETTE["bg"]}" stroke="{PALETTE["border"]}" stroke-width="1"/>
  {body_svg}
</svg>'''

def write_card(filename, svg_content):
    path = os.path.join(OUT_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(svg_content)
    print(f"Generated {path}")

# ==========================================
# 5. CARD GENERATORS (IMPLEMENT ALL 12 CARDS)
# ==========================================
def render_all():
    data = fetch_github_data()
    # Implement each card builder (01-header.svg through 12h-footer.svg)
    # using wrap_svg(), FONTS.measure_text(), esc(), and ICONS.
    # Example for Card 12h Footer:
    footer_text = "Thanks for stopping by - let's build something that scales."
    css = """
    @keyframes blink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }
    .cursor { animation: blink 1s infinite; }
    """
    tw = FONTS.measure_text("mono_400", footer_text, 16)
    start_x = (1280 - tw) / 2
    body = f'''
    <text x="{start_x:.1f}" y="38" class="mono" font-size="16" fill="{PALETTE["muted"]}">{esc(footer_text)}</text>
    <rect x="{start_x + tw + 6:.1f}" y="23" width="9" height="18" fill="{PALETTE["tangerine"]}" class="cursor"/>
    '''
    write_card("12h-footer.svg", wrap_svg(1280, 64, footer_text, css, body))

if __name__ == "__main__":
    render_all()
