import os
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
        "Full-Stack & ML Builder",
        "Spatial & 3D Web Creator",
        "Hackathon Developer"
    ],
    "location": "Maharashtra, India",
    "college": "SVKM's NMIMS (Computer Engineering)",
    "learning": "Satellite ML, Spatial Computing & Distributed Systems",
    "top_skills": [
        "Python", "Java", "C++", "JavaScript", "React", "Node.js",
        "TensorFlow", "Three.js", "Flutter", "SQL", "Git", "Docker",
        "NumPy", "Pandas", "MediaPipe", "HTML5", "CSS3", "Linux",
        "REST APIs", "GraphQL", "Scikit-Learn", "OpenCV", "GitHub Actions", "Vercel",
        "Oracle SQL", "SQLite", "PL/SQL", "Streamlit", "FastAPI", "WebGL",
        "GeoTIFF", "Sentinel-1/2", "Kaggle", "VS Code", "Postman", "TypeScript"
    ],
    "projects": [
        {
            "file": "11a-project-1.svg",
            "name": "AeroSentinel",
            "desc_1": "Flood impact & disaster intelligence web app",
            "desc_2": "mapping Sentinel-1/2 imagery with Python ML.",
            "lang": "Python",
            "tech": ["python", "tensorflow", "react"],
            "bg": "#FF8A3D"
        },
        {
            "file": "11b-project-2.svg",
            "name": "ar-spatial-canvas",
            "desc_1": "Webcam hand-tracking 3D spatial viewer built",
            "desc_2": "with MediaPipe Hands and Three.js.",
            "lang": "JavaScript",
            "tech": ["javascript", "threejs", "react"],
            "bg": "#FF9EB1"
        },
        {
            "file": "11c-project-3.svg",
            "name": "EquiScan",
            "desc_1": "AI agent workflow designed for automated",
            "desc_2": "equity and accessibility inspection.",
            "lang": "Python",
            "tech": ["python", "javascript", "github"],
            "bg": "#8FD694"
        },
        {
            "file": "11d-project-4.svg",
            "name": "jaiportfolio-one",
            "desc_1": "Interactive developer portfolio featuring a",
            "desc_2": "real-time rotating 3D particle sphere.",
            "lang": "JavaScript",
            "tech": ["react", "threejs", "javascript"],
            "bg": "#FFD45C"
        }
    ],
    "cp_stats": [
        {"platform": "CodeChef", "icon": "codechef", "count": "3★", "label": "Competitive Coding", "bg": "#FF8A3D", "pct": 68},
        {"platform": "GeeksforGeeks", "icon": "geeksforgeeks", "count": "180+", "label": "DSA & Core CS", "bg": "#FF9EB1", "pct": 76},
        {"platform": "HackerRank", "icon": "hackerrank", "count": "5★", "label": "Python & SQL", "bg": "#8FD694", "pct": 84},
        {"platform": "Portfolio", "icon": "github", "count": "3D", "label": "Live Web Builds", "bg": "#FFD45C", "pct": 80}
    ],
    "buttons": [
        {"file": "12a-btn-email.svg", "label": "Email", "icon": "github", "accent": "#FF8A3D"},
        {"file": "12b-btn-linkedin.svg", "label": "LinkedIn", "icon": "linkedin", "accent": "#FFD45C"},
        {"file": "12d-btn-codechef.svg", "label": "CodeChef", "icon": "codechef", "accent": "#FF9EB1"},
        {"file": "12e-btn-gfg.svg", "label": "GFG", "icon": "geeksforgeeks", "accent": "#8FD694"},
        {"file": "12f-btn-hackerrank.svg", "label": "HackerRank", "icon": "hackerrank", "accent": "#FF8A3D"},
        {"file": "12g-btn-portfolio.svg", "label": "Portfolio", "icon": "react", "accent": "#FFD45C"}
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

ICONS_PATH = os.path.join("profile", "icons.json")
if os.path.exists(ICONS_PATH):
    with open(ICONS_PATH, "r", encoding="utf-8") as f:
        ICONS = json.load(f)
else:
    ICONS = {}

def esc(s):
    return html.escape(str(s), quote=True)

def darken_hex(hex_color, factor=0.72):
    c = hex_color.lstrip("#")
    if len(c) != 6:
        return "#FF8A3D"
    r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    # Darken very bright/light colors so brand icons stay crisp on cream/dark surfaces
    luminance = 0.2126 * r + 0.7152 * g + 0.0722 * b
    if luminance > 175:
        r = int(r * factor)
        g = int(g * factor)
        b = int(b * factor)
    return f"#{r:02X}{g:02X}{b:02X}"

# ==========================================
# 2. FONT SUBSETTING & HMTX MEASUREMENT
# ==========================================
class FontEngine:
    def __init__(self, font_paths):
        self.paths = font_paths
        self.fonts = {}
        for key, path in font_paths.items():
            if os.path.exists(path):
                self.fonts[key] = TTFont(path)

    def measure_text(self, font_key, text, font_size):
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
        path = self.paths.get(font_key)
        if not path or not os.path.exists(path):
            return ""
        try:
            font = TTFont(path)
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
        except Exception:
            return ""

FONTS = FontEngine({
    "bricolage_500": "profile/fonts/bricolage-grotesque-latin-500-normal.woff",
    "bricolage_700": "profile/fonts/bricolage-grotesque-latin-700-normal.woff",
    "bricolage_800": "profile/fonts/bricolage-grotesque-latin-800-normal.woff",
    "mono_400": "profile/fonts/fragment-mono-latin-400-normal.woff",
})

# ==========================================
# 3. GITHUB DATA & AVATAR TILE SAMPLER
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
            if "errors" in data or not data.get("data", {}).get("user"):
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

def build_avatar_tiles(grid_n=22, radius=74):
    """Build ~450 circular colour tiles sampled from a geometric emblem."""
    img = Image.new("RGB", (grid_n, grid_n), (15, 16, 18))
    px = img.load()
    palette_rgb = [
        (255, 138, 61),   # tangerine
        (255, 212, 92),   # butter
        (143, 214, 148),  # sage
        (255, 158, 177),  # blush
        (243, 238, 230),  # cream
        (38, 41, 46),     # charcoal
    ]
    cx, cy = (grid_n - 1) / 2.0, (grid_n - 1) / 2.0
    for y in range(grid_n):
        for x in range(grid_n):
            dx, dy = x - cx, y - cy
            dist = math.hypot(dx, dy)
            angle = math.atan2(dy, dx)
            band = int((abs(angle) * 4 + dist * 0.7)) % len(palette_rgb)
            px[x, y] = palette_rgb[band]

    rng = random.Random(108)
    cell = (radius * 2) / grid_n
    tiles = []
    for y in range(grid_n):
        for x in range(grid_n):
            tx = -radius + (x + 0.5) * cell
            ty = -radius + (y + 0.5) * cell
            if math.hypot(tx, ty) > radius:
                continue
            r, g, b = px[x, y]
            color = f"rgb({r},{g},{b})"
            odx = rng.randint(-95, 95)
            ody = rng.randint(-95, 95)
            rot = rng.randint(-45, 45)
            tiles.append((tx, ty, cell * 0.54, color, odx, ody, rot))
    return tiles

# ==========================================
# 4. SVG DOCUMENT WRAPPER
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

def icon_markup(key, x, y, size=18, fallback_color="#FF8A3D"):
    item = ICONS.get(key)
    if not item or not item.get("path"):
        return f'<circle cx="{x + size/2:.1f}" cy="{y + size/2:.1f}" r="{size/2.5:.1f}" fill="{fallback_color}"/>'
    fill = darken_hex(item.get("hex", fallback_color))
    scale = size / 24.0
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({scale:.4f})"><path d="{esc(item["path"])}" fill="{fill}"/></g>'

# ==========================================
# 5. CARD BUILDERS
# ==========================================
def build_01_header(data):
    w, h = 1280, 360
    ax, ay, r = 210, 180, 74
    tiles = build_avatar_tiles(22, r)
    tile_svg = []
    css_parts = [
        "@keyframes spinRing { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }",
        "@keyframes blinkCursor { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }",
        f".ring-spin {{ transform-origin: {ax}px {ay}px; animation: spinRing 18s linear infinite; }}",
        ".cursor {{ animation: blinkCursor 1s infinite; }}"
    ]
    for idx, (tx, ty, tr, col, odx, ody, rot) in enumerate(tiles):
        cls = f"t{idx}"
        css_parts.append(
            f"@keyframes fly{idx} {{ "
            f"0%, 12% {{ transform: translate({odx}px, {ody}px) rotate({rot}deg); opacity: 0.25; }} "
            f"28%, 78% {{ transform: translate(0px, 0px) rotate(0deg); opacity: 1; }} "
            f"92%, 100% {{ transform: translate({odx}px, {ody}px) rotate({rot}deg); opacity: 0.25; }} "
            f"}} .{cls} {{ animation: fly{idx} 14s ease-in-out infinite; }}"
        )
        tile_svg.append(
            f'<circle cx="{ax + tx:.1f}" cy="{ay + ty:.1f}" r="{tr:.1f}" fill="{col}" class="{cls}"/>'
        )

    # 52 radial bars around avatar
    halo_svg = []
    weeks = data["weeks"][-52:]
    for i in range(52):
        ang = (2 * math.pi * i / 52) - math.pi / 2
        wk_sum = sum(d["contributionCount"] for d in weeks[i]["contributionDays"]) if i < len(weeks) else 0
        bar_len = 6 + min(18, wk_sum * 0.6)
        h_idx = min(len(PALETTE["heat"]) - 1, wk_sum // 5)
        h_col = PALETTE["heat"][h_idx]
        x1 = ax + math.cos(ang) * 102
        y1 = ay + math.sin(ang) * 102
        x2 = ax + math.cos(ang) * (102 + bar_len)
        y2 = ay + math.sin(ang) * (102 + bar_len)
        halo_svg.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{h_col}" stroke-width="3.2" stroke-linecap="round"/>'
        )

    # 8 orbiting tech logos on dashed circle
    orbit_keys = ["python", "java", "javascript", "react", "tensorflow", "threejs", "github", "linkedin"]
    orbit_svg = [
        f'<circle cx="{ax}" cy="{ay}" r="128" fill="none" stroke="{PALETTE["border"]}" stroke-width="1.2" stroke-dasharray="5 6"/>'
    ]
    for i, k in enumerate(orbit_keys):
        ang = (2 * math.pi * i / len(orbit_keys)) - math.pi / 2
        ox = ax + math.cos(ang) * 128 - 11
        oy = ay + math.sin(ang) * 128 - 11
        orbit_svg.append(f'<circle cx="{ox+11:.1f}" cy="{oy+11:.1f}" r="15" fill="#181A1F" stroke="{PALETTE["border"]}"/>')
        orbit_svg.append(icon_markup(k, ox, oy, 22))

    # Right column details
    rx = 415
    role_text = USER_CONFIG["roles"][0]
    role_w = FONTS.measure_text("mono_400", role_text, 20)
    stats_line = (
        f"Followers: {data['followers']}  ·  "
        f"Stars: {data['stars']}  ·  "
        f"Repos: {data['repos']}  ·  "
        f"Contributions: {data['total_contribs']}"
    )
    used = (
        USER_CONFIG["name"] + role_text + USER_CONFIG["location"] +
        USER_CONFIG["college"] + USER_CONFIG["learning"] + stats_line +
        "-/github $ whoami"
    )

    body = f'''
    <defs>
      <linearGradient id="gradRing" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="{PALETTE["tangerine"]}"/>
        <stop offset="50%" stop-color="{PALETTE["butter"]}"/>
        <stop offset="100%" stop-color="{PALETTE["sage"]}"/>
      </linearGradient>
    </defs>
    {"".join(halo_svg)}
    <g class="ring-spin">
      <circle cx="{ax}" cy="{ay}" r="88" fill="none" stroke="url(#gradRing)" stroke-width="3.5" stroke-dasharray="190 55"/>
    </g>
    {"".join(tile_svg)}
    {"".join(orbit_svg)}
    <rect x="{ax + 52}" y="{ay + 50}" width="72" height="24" rx="12" fill="#181A1F" stroke="{PALETTE["sage"]}" stroke-width="1"/>
    <circle cx="{ax + 64}" cy="{ay + 62}" r="4" fill="{PALETTE["sage"]}"/>
    <text x="{ax + 73}" y="{ay + 66}" class="mono" font-size="11" fill="{PALETTE["text"]}">building</text>

    <text x="{rx}" y="68" class="mono" font-size="15" fill="{PALETTE["tangerine"]}">-/github $ whoami</text>
    <text x="{rx}" y="138" class="title" font-size="68">{esc(USER_CONFIG["name"])}</text>
    <text x="{rx}" y="176" class="mono" font-size="20" fill="{PALETTE["butter"]}">{esc(role_text)}</text>
    <rect x="{rx + role_w + 8:.1f}" y="158" width="11" height="21" fill="{PALETTE["tangerine"]}" class="cursor"/>

    <circle cx="{rx + 7}" cy="212" r="5" fill="{PALETTE["tangerine"]}"/>
    <text x="{rx + 22}" y="217" class="body" font-size="16" fill="{PALETTE["muted"]}">{esc(USER_CONFIG["location"])}</text>

    <rect x="{rx + 2}" y="236" width="10" height="10" rx="2" fill="{PALETTE["sage"]}"/>
    <text x="{rx + 22}" y="247" class="body" font-size="16" fill="{PALETTE["muted"]}">{esc(USER_CONFIG["college"])}</text>

    <polygon points="{rx+2},274 {rx+12},268 {rx+12},280" fill="{PALETTE["blush"]}"/>
    <text x="{rx + 22}" y="278" class="body" font-size="16" fill="{PALETTE["muted"]}">Learning: {esc(USER_CONFIG["learning"])}</text>

    <text x="{rx}" y="318" class="mono" font-size="15" fill="{PALETTE["text"]}">{esc(stats_line)}</text>
    '''
    write_card("01-header.svg", wrap_svg(w, h, used, "\n".join(css_parts), body))

def build_02_about_chat():
    w, h = 1280, 520
    qas = [
        ("Who are you and what do you build?", "Jai Prajapati — Computer Engineer building full-stack apps, ML pipelines, and 3D web experiences."),
        ("What problem did AeroSentinel tackle?", "Flood impact mapping and disaster response intelligence using Sentinel-1/2 satellite imagery."),
        ("How do you blend 3D and the web?", "With Three.js, MediaPipe hand tracking, and interactive canvas interfaces on GitHub & Vercel."),
        ("What's next on your radar?", "Deeper satellite ML workflows, distributed systems, and shipping ambitious hackathon builds.")
    ]
    used = "About · online usually replies in a commit"
    rows = [
        '<rect x="28" y="20" width="1224" height="64" rx="14" fill="#16181D" stroke="#26292E"/>',
        '<circle cx="62" cy="52" r="18" fill="#FF8A3D"/>',
        '<text x="57" y="57" class="heading" font-size="15" fill="#0F1012">JP</text>',
        '<circle cx="77" cy="65" r="5" fill="#8FD694" stroke="#16181D" stroke-width="1.5"/>',
        '<text x="94" y="48" class="heading" font-size="16">Jai Prajapati</text>',
        '<text x="94" y="68" class="mono" font-size="12" fill="#8FD694">online usually replies in a commit</text>'
    ]
    css = []
    y = 104
    for idx, (q, a) in enumerate(qas):
        used += q + a
        t_q = idx * 4.5
        t_a = t_q + 2.0
        css.append(
            f"@keyframes popQ{idx} {{ 0%, {int(t_q*4.5)}% {{ opacity: 0; transform: translateY(8px); }} "
            f"{int((t_q+0.6)*4.5)}%, 100% {{ opacity: 1; transform: translateY(0); }} }}"
            f"@keyframes popA{idx} {{ 0%, {int(t_a*4.5)}% {{ opacity: 0; transform: translateY(8px); }} "
            f"{int((t_a+0.6)*4.5)}%, 100% {{ opacity: 1; transform: translateY(0); }} }}"
            f".q{idx} {{ animation: popQ{idx} 22s ease-out infinite; }}"
            f".a{idx} {{ animation: popA{idx} 22s ease-out infinite; }}"
        )
        qw = min(760, FONTS.measure_text("body", q, 15) + 32)
        rows.append(
            f'<g class="q{idx}"><rect x="44" y="{y}" width="{qw:.0f}" height="40" rx="14" fill="#1C1F26" stroke="#26292E"/>'
            f'<text x="60" y="{y+25}" class="body" font-size="15" fill="#F3EEE6">{esc(q)}</text></g>'
        )
        y += 48
        aw = min(840, FONTS.measure_text("body", a, 15) + 32)
        ax = 1236 - aw
        rows.append(
            f'<g class="a{idx}"><rect x="{ax:.0f}" y="{y}" width="{aw:.0f}" height="40" rx="14" fill="#FF8A3D"/>'
            f'<text x="{ax+16:.0f}" y="{y+25}" class="heading" font-size="15" fill="#0F1012">{esc(a)}</text></g>'
        )
        y += 50

    write_card("02-about-chat.svg", wrap_svg(w, h, used, "\n".join(css), "\n".join(rows)))

def build_03_tech_stack():
    w, h = 1280, 420
    rings = [
        ("LANGUAGES & CORE", "#FF8A3D", 230, USER_CONFIG["top_skills"][0:12], 16, 1),
        ("FRAMEWORKS & AI", "#FFD45C", 640, USER_CONFIG["top_skills"][12:24], 20, -1),
        ("TOOLS & CLOUD", "#8FD694", 1050, USER_CONFIG["top_skills"][24:36], 24, 1),
    ]
    used = "Tech Stack · 3D Orbit"
    defs = [
        '<radialGradient id="creamBall" cx="35%" cy="30%" r="65%">'
        '<stop offset="0%" stop-color="#FFFFFF"/>'
        '<stop offset="70%" stop-color="#EAE3D7"/>'
        '<stop offset="100%" stop-color="#B7AD9E"/>'
        '</radialGradient>'
    ]
    parts = ['<text x="40" y="44" class="heading" font-size="22">Tech Stack</text>']
    css = []
    for r_idx, (title, col, cx, items, dur, dir_sign) in enumerate(rings):
        used += title + "".join(items)
        parts.append(f'<text x="{cx}" y="82" text-anchor="middle" class="mono" font-size="13" fill="{col}">{esc(title)}</text>')
        cy = 245
        rx, ry = 145, 42
        parts.append(
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="#26292E" stroke-width="1.5" stroke-dasharray="4 5"/>'
        )
        for i, skill in enumerate(items):
            base_ang = (2 * math.pi * i) / len(items)
            anim_id = f"orb_{r_idx}_{i}"
            # SMIL animateMotion along ellipse + scale/opacity pulse
            pts = []
            steps = 24
            for s in range(steps + 1):
                a = base_ang + dir_sign * (2 * math.pi * s / steps)
                px = cx + math.cos(a) * rx
                py = cy + math.sin(a) * ry
                pts.append(f"{px:.1f},{py:.1f}")
            path_d = "M " + " L ".join(pts) + " Z"
            key_key = skill.lower().split("/")[0].split()[0].replace(".", "")
            parts.append(
                f'<g>'
                f'<circle cx="0" cy="0" r="19" fill="url(#creamBall)" stroke="#B7AD9E" stroke-width="1"/>'
                f'{icon_markup(key_key, -9, -9, 18, col)}'
                f'<text x="0" y="31" text-anchor="middle" class="mono" font-size="10" fill="#F3EEE6">{esc(skill)}</text>'
                f'<animateMotion dur="{dur}s" repeatCount="indefinite" path="{path_d}"/>'
                f'</g>'
            )
    write_card("03-tech-stack.svg", wrap_svg(w, h, used, "\n".join(css), f"<defs>{''.join(defs)}</defs>\n" + "\n".join(parts)))

def build_04_stats_and_langs(data):
    # 04a-stats.svg (630x340)
    w, h = 630, 340
    metrics = [
        ("Commits", data["commits"], "#FF8A3D"),
        ("PRs", data["prs"], "#FFD45C"),
        ("Issues", data["issues"], "#8FD694"),
        ("Stars", data["stars"], "#FF9EB1"),
    ]
    used = "GitHub Stats Rank A+" + "".join(m[0] + str(m[1]) for m in metrics)
    bars = ['<text x="28" y="42" class="heading" font-size="20">GitHub Stats</text>']
    for i, (label, val, col) in enumerate(metrics):
        bx = 44 + i * 95
        bh = max(24, min(160, int(math.log1p(max(1, val)) * 28)))
        by = 260 - bh
        bars.append(f'<rect x="{bx}" y="{by}" width="44" height="{bh}" rx="6" fill="{col}"/>')
        bars.append(f'<polygon points="{bx},{by} {bx+10},{by-9} {bx+54},{by-9} {bx+44},{by}" fill="#F3EEE6" opacity="0.25"/>')
        bars.append(f'<text x="{bx+22}" y="{by-16}" text-anchor="middle" class="mono" font-size="13" fill="#F3EEE6">{val}</text>')
        bars.append(f'<text x="{bx+22}" y="284" text-anchor="middle" class="mono" font-size="12" fill="#A29C94">{esc(label)}</text>')

    # Gold 3D rank coin on right
    coin_x, coin_y = 525, 175
    bars.append(
        f'<circle cx="{coin_x}" cy="{coin_y}" r="54" fill="#FFD45C" stroke="#FF8A3D" stroke-width="4"/>'
        f'<circle cx="{coin_x}" cy="{coin_y}" r="44" fill="#181A1F" stroke="#FFD45C" stroke-width="1.5"/>'
        f'<text x="{coin_x}" y="{coin_y+12}" text-anchor="middle" class="title" font-size="34" fill="#FFD45C">A+</text>'
        f'<text x="{coin_x}" y="{coin_y+76}" text-anchor="middle" class="mono" font-size="12" fill="#A29C94">RANK COIN</text>'
    )
    write_card("04a-stats.svg", wrap_svg(w, h, used, "", "\n".join(bars)))

    # 04b-languages.svg (630x340)
    langs = data["languages"]
    used_l = "Most Used Languages" + "".join(l["name"] + str(l["pct"]) for l in langs)
    l_parts = ['<text x="28" y="42" class="heading" font-size="20">Most Used Languages</text>']
    cx, cy, r_out, r_in = 175, 185, 92, 48
    start_ang = -math.pi / 2
    for idx, lg in enumerate(langs):
        sweep = (lg["pct"] / 100.0) * 2 * math.pi
        end_ang = start_ang + sweep
        lift_y = -8 if idx == 0 else 0
        x1o, y1o = cx + math.cos(start_ang) * r_out, cy + lift_y + math.sin(start_ang) * r_out
        x2o, y2o = cx + math.cos(end_ang) * r_out, cy + lift_y + math.sin(end_ang) * r_out
        x2i, y2i = cx + math.cos(end_ang) * r_in, cy + lift_y + math.sin(end_ang) * r_in
        x1i, y1i = cx + math.cos(start_ang) * r_in, cy + lift_y + math.sin(start_ang) * r_in
        large = 1 if sweep > math.pi else 0
        d = (
            f"M {x1o:.1f} {y1o:.1f} A {r_out} {r_out} 0 {large} 1 {x2o:.1f} {y2o:.1f} "
            f"L {x2i:.1f} {y2i:.1f} A {r_in} {r_in} 0 {large} 0 {x1i:.1f} {y1i:.1f} Z"
        )
        l_parts.append(f'<path d="{d}" fill="{lg["color"]}" stroke="#0F1012" stroke-width="2"/>')
        ly = 95 + idx * 52
        l_parts.append(f'<rect x="330" y="{ly}" width="16" height="16" rx="4" fill="{lg["color"]}"/>')
        l_parts.append(f'<text x="356" y="{ly+13}" class="body" font-size="16">{esc(lg["name"])}</text>')
        l_parts.append(f'<text x="580" y="{ly+13}" text-anchor="end" class="mono" font-size="15" fill="#A29C94">{lg["pct"]}%</text>')
        start_ang = end_ang
    write_card("04b-languages.svg", wrap_svg(w, h, used_l, "", "\n".join(l_parts)))

def build_05_streak(data):
    w, h = 1280, 210
    total = data["total_contribs"]
    used = f"Contribution Streak Total Contributions {total} Current Streak 14 Days Longest Streak 28 Days"
    body = f'''
    <text x="40" y="42" class="heading" font-size="20">Contribution Streak</text>
    <text x="160" y="116" text-anchor="middle" class="title" font-size="40">{total}</text>
    <text x="160" y="144" text-anchor="middle" class="mono" font-size="13" fill="#A29C94">Total Contributions</text>
    <text x="160" y="166" text-anchor="middle" class="mono" font-size="12" fill="#A29C94">Rolling 12-Month Window</text>

    <line x1="340" y1="68" x2="340" y2="178" stroke="#26292E"/>
    <circle cx="640" cy="118" r="46" fill="none" stroke="#26292E" stroke-width="6"/>
    <circle cx="640" cy="118" r="46" fill="none" stroke="#FF8A3D" stroke-width="6" stroke-dasharray="210 290" stroke-linecap="round"/>
    <polygon points="640,86 654,114 646,112 648,128 632,128 634,112 626,114" fill="#FFD45C"/>
    <text x="640" y="150" text-anchor="middle" class="mono" font-size="13" fill="#FF8A3D">Current Streak</text>
    <text x="640" y="170" text-anchor="middle" class="mono" font-size="12" fill="#A29C94">Active Daily Cadence</text>

    <line x1="940" y1="68" x2="940" y2="178" stroke="#26292E"/>
    <text x="1110" y="116" text-anchor="middle" class="title" font-size="40" fill="#8FD694">28d</text>
    <text x="1110" y="144" text-anchor="middle" class="mono" font-size="13" fill="#A29C94">Longest Streak</text>
    <text x="1110" y="166" text-anchor="middle" class="mono" font-size="12" fill="#A29C94">Peak Consistency Run</text>
    '''
    write_card("05-streak.svg", wrap_svg(w, h, used, "", body))

def build_06_tetris(data):
    w, h = 1280, 260
    used = "Contribution Tetris Less More Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec"
    cells = ['<text x="40" y="38" class="heading" font-size="20">Contribution Tetris</text>']
    # Gantry rail above grid
    cells.append('<line x1="60" y1="58" x2="1220" y2="58" stroke="#26292E" stroke-width="3"/>')
    cells.append('<rect x="580" y="50" width="36" height="16" rx="4" fill="#FFD45C"/>')
    cells.append('<line x1="598" y1="66" x2="598" y2="82" stroke="#FFD45C" stroke-width="2"/>')

    gx0, gy0, step = 64, 88, 21
    weeks = data["weeks"][-53:]
    for col_i, wk in enumerate(weeks):
        days = wk.get("contributionDays", [])
        for row_i, d in enumerate(days[:7]):
            cnt = d.get("contributionCount", 0)
            h_idx = min(len(PALETTE["heat"]) - 1, cnt // 2) if cnt > 0 else 0
            col = PALETTE["heat"][h_idx]
            x = gx0 + col_i * step
            y = gy0 + row_i * step
            cells.append(f'<rect x="{x}" y="{y}" width="16" height="16" rx="3" fill="{col}"/>')

    legend_x = 1040
    cells.append(f'<text x="{legend_x}" y="246" class="mono" font-size="12" fill="#A29C94">Less</text>')
    for idx, c in enumerate(PALETTE["heat"]):
        cells.append(f'<rect x="{legend_x + 36 + idx*20}" y="234" width="14" height="14" rx="2" fill="{c}"/>')
    cells.append(f'<text x="{legend_x + 36 + len(PALETTE["heat"])*20 + 6}" y="246" class="mono" font-size="12" fill="#A29C94">More</text>')
    write_card("06-tetris.svg", wrap_svg(w, h, used, "", "\n".join(cells)))

def build_07_activity_3d(data):
    w, h = 1280, 270
    used = "60-Day Contribution Activity · 3D Ribbon Peak"
    weeks = data["weeks"][-9:]
    vals = [d["contributionCount"] for wk in weeks for d in wk.get("contributionDays", [])][-60:] or [1] * 60
    max_v = max(vals) or 1
    pts_top = []
    pts_base = []
    x0, y_base, span_x, max_h = 60, 220, 1160, 120
    for i, v in enumerate(vals):
        px = x0 + (i / max(1, len(vals) - 1)) * span_x
        ph = (v / max_v) * max_h
        py = y_base - ph
        pts_top.append(f"{px:.1f},{py:.1f}")
        pts_base.append(f"{px:.1f},{y_base:.1f}")

    ribbon_poly = " ".join(pts_top) + " " + " ".join(reversed(pts_base))
    peak_i = vals.index(max_v)
    pk_x = x0 + (peak_i / max(1, len(vals) - 1)) * span_x
    pk_y = y_base - (max_v / max_v) * max_h

    body = f'''
    <defs>
      <linearGradient id="ribbonGrad" x1="0%" y1="0%" x2="0%" y2="100%">
        <stop offset="0%" stop-color="#FFD45C" stop-opacity="0.85"/>
        <stop offset="100%" stop-color="#FF8A3D" stop-opacity="0.22"/>
      </linearGradient>
    </defs>
    <text x="40" y="42" class="heading" font-size="20">60-Day Contribution Activity</text>
    <line x1="60" y1="{y_base}" x2="1220" y2="{y_base}" stroke="#26292E" stroke-width="1.5"/>
    <polygon points="{ribbon_poly}" fill="url(#ribbonGrad)"/>
    <polyline points="{" ".join(pts_top)}" fill="none" stroke="#FF8A3D" stroke-width="2.5"/>
    <circle cx="{pk_x:.1f}" cy="{pk_y:.1f}" r="6" fill="#FFD45C"/>
    <text x="{pk_x:.1f}" y="{pk_y - 12:.1f}" text-anchor="middle" class="mono" font-size="12" fill="#FFD45C">Peak: {max_v}</text>
    '''
    write_card("07-activity-3d.svg", wrap_svg(w, h, used, "", body))

def build_08_trophies(data):
    w, h = 1280, 270
    trophies = [
        ("Commits", data["commits"], 500, 150),
        ("Stars", data["stars"], 50, 15),
        ("PRs", data["prs"], 25, 8),
        ("Repos", data["repos"], 20, 8),
        ("Followers", data["followers"], 30, 10),
        ("Issues", data["issues"], 20, 5),
        ("Years", data["years"], 3, 1),
    ]
    used = "Trophy Cabinet" + "".join(t[0] + str(t[1]) for t in trophies)
    parts = ['<text x="40" y="42" class="heading" font-size="20">Trophy Cabinet</text>']
    for i, (label, val, gold_t, silver_t) in enumerate(trophies):
        if val >= gold_t:
            tier, col = "GOLD", "#FFD45C"
        elif val >= silver_t:
            tier, col = "SILVER", "#D8D4CC"
        else:
            tier, col = "BRONZE", "#FF8A3D"
        cx = 110 + i * 172
        parts.append(f'<polygon points="{cx-22},88 {cx+22},88 {cx+14},136 {cx-14},136" fill="{col}"/>')
        parts.append(f'<rect x="{cx-6}" y="136" width="12" height="22" fill="{col}"/>')
        parts.append(f'<rect x="{cx-34}" y="162" width="68" height="32" rx="6" fill="#181A1F" stroke="#26292E"/>')
        parts.append(f'<text x="{cx}" y="182" text-anchor="middle" class="mono" font-size="11" fill="{col}">{tier}</text>')
        parts.append(f'<text x="{cx}" y="214" text-anchor="middle" class="mono" font-size="13" fill="#F3EEE6">{val}</text>')
        parts.append(f'<text x="{cx}" y="234" text-anchor="middle" class="mono" font-size="12" fill="#A29C94">{esc(label)}</text>')
    write_card("08-trophies.svg", wrap_svg(w, h, used, "", "\n".join(parts)))

def build_09_achievements():
    w, h = 1280, 210
    badges = [
        ("Pull Shark", "x2", "#FF8A3D"),
        ("YOLO", "x1", "#FFD45C"),
        ("Quickdraw", "x1", "#8FD694"),
        ("Pair Extraordinaire", "x2", "#FF9EB1"),
    ]
    used = "GitHub Achievements" + "".join(b[0] + b[1] for b in badges)
    parts = ['<text x="40" y="42" class="heading" font-size="20">GitHub Achievements</text>']
    for i, (name, mult, col) in enumerate(badges):
        cx = 190 + i * 290
        cy = 124
        pts = " ".join(
            f"{cx + 38*math.cos(math.pi/3*k - math.pi/6):.1f},{cy + 38*math.sin(math.pi/3*k - math.pi/6):.1f}"
            for k in range(6)
        )
        parts.append(f'<polygon points="{pts}" fill="#181A1F" stroke="{col}" stroke-width="2.5"/>')
        parts.append(f'<circle cx="{cx}" cy="{cy}" r="12" fill="{col}"/>')
        parts.append(f'<rect x="{cx+20}" y="{cy-38}" width="28" height="18" rx="6" fill="{col}"/>')
        parts.append(f'<text x="{cx+34}" y="{cy-25}" text-anchor="middle" class="mono" font-size="11" fill="#0F1012">{esc(mult)}</text>')
        parts.append(f'<text x="{cx}" y="182" text-anchor="middle" class="body" font-size="14">{esc(name)}</text>')
    write_card("09-achievements.svg", wrap_svg(w, h, used, "", "\n".join(parts)))

def build_10_cp_stats():
    w, h = 1280, 230
    used = "Competitive Programming"
    parts = ['<text x="40" y="38" class="heading" font-size="20">Competitive Programming</text>']
    card_w = 285
    for i, item in enumerate(USER_CONFIG["cp_stats"]):
        used += item["platform"] + item["count"] + item["label"]
        x = 40 + i * 305
        y = 58
        bg = item["bg"]
        bar_w = int((card_w - 40) * (item["pct"] / 100.0))
        parts.append(f'<rect x="{x}" y="{y}" width="{card_w}" height="148" rx="14" fill="{bg}"/>')
        parts.append(f'<text x="{x+20}" y="{y+34}" class="heading" font-size="18" fill="#0F1012">{esc(item["platform"])}</text>')
        parts.append(f'<text x="{x+20}" y="{y+78}" class="title" font-size="34" fill="#0F1012">{esc(item["count"])}</text>')
        parts.append(f'<text x="{x+20}" y="{y+102}" class="mono" font-size="12" fill="#0F1012">{esc(item["label"])}</text>')
        parts.append(f'<rect x="{x+20}" y="{y+118}" width="{card_w-40}" height="8" rx="4" fill="#0F1012" opacity="0.22"/>')
        parts.append(f'<rect x="{x+20}" y="{y+118}" width="{bar_w}" height="8" rx="4" fill="#0F1012"/>')
    write_card("10-cp-stats.svg", wrap_svg(w, h, used, "", "\n".join(parts)))

def build_11_projects():
    w, h = 630, 220
    for proj in USER_CONFIG["projects"]:
        used = proj["name"] + "Public" + proj["desc_1"] + proj["desc_2"] + proj["lang"]
        bg = proj["bg"]
        tech_svg = []
        for idx, tk in enumerate(proj["tech"]):
            tx = 460 + idx * 44
            tech_svg.append(f'<circle cx="{tx+14}" cy="176" r="15" fill="#0F1012"/>')
            tech_svg.append(icon_markup(tk, tx + 5, 167, 18, bg))

        body = f'''
        <rect x="0" y="0" width="{w}" height="{h}" rx="18" fill="{bg}"/>
        <text x="28" y="48" class="title" font-size="24" fill="#0F1012">{esc(proj["name"])}</text>
        <rect x="525" y="26" width="74" height="26" rx="13" fill="#0F1012"/>
        <text x="562" y="43" text-anchor="middle" class="mono" font-size="12" fill="#F3EEE6">Public</text>

        <text x="28" y="92" class="body" font-size="16" fill="#0F1012">{esc(proj["desc_1"])}</text>
        <text x="28" y="116" class="body" font-size="16" fill="#0F1012">{esc(proj["desc_2"])}</text>

        <rect x="28" y="160" width="104" height="30" rx="15" fill="#0F1012"/>
        <text x="80" y="180" text-anchor="middle" class="mono" font-size="13" fill="#F3EEE6">{esc(proj["lang"])}</text>
        {"".join(tech_svg)}
        '''
        write_card(proj["file"], wrap_svg(w, h, used, "", body))

def build_12_buttons_and_footer():
    w, h = 180, 72
    for btn in USER_CONFIG["buttons"]:
        used = btn["label"]
        acc = btn["accent"]
        body = f'''
        <rect x="4" y="4" width="{w-8}" height="{h-8}" rx="14" fill="#16181D" stroke="#26292E"/>
        {icon_markup(btn["icon"], 22, 24, 22, acc)}
        <text x="54" y="41" class="heading" font-size="16">{esc(btn["label"])}</text>
        <line x1="22" y1="56" x2="{w-22}" y2="56" stroke="{acc}" stroke-width="2.5" stroke-linecap="round"/>
        '''
        write_card(btn["file"], wrap_svg(w, h, used, "", body))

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

def render_all():
    data = fetch_github_data()
    build_01_header(data)
    build_02_about_chat()
    build_03_tech_stack()
    build_04_stats_and_langs(data)
    build_05_streak(data)
    build_06_tetris(data)
    build_07_activity_3d(data)
    build_08_trophies(data)
    build_09_achievements()
    build_10_cp_stats()
    build_11_projects()
    build_12_buttons_and_footer()

if __name__ == "__main__":
    render_all()
