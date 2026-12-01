#!/usr/bin/env python3
"""
Animated GitHub Profile README SVG Generator.
Generates all profile cards into profile/cards/ with embedded subsetted WOFF fonts,
hmtx-measured text layout, simple-icons brand logos, CSS/SMIL animations,
prefers-reduced-motion support, and STATIC=1 mode.
"""

import base64
import datetime as dt
import hashlib
import io
import json
import math
import os
import random
import re
import urllib.error
import urllib.request
from pathlib import Path

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw

# ---------------------------------------------------------------------------
# Paths & Environment
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent
CARDS_DIR = ROOT / "cards"
FONTS_DIR = ROOT / "fonts"
ICONS_PATH = ROOT / "icons.json"
STATIC_MODE = os.environ.get("STATIC", "0") == "1"
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()

# ---------------------------------------------------------------------------
# Palette (Charcoal + Warm Accents — never purple or cyan neon)
# ---------------------------------------------------------------------------
BG_CARD = "#0F1012"
BG_ELEVATED = "#16181C"
BG_MUTED = "#1C1E22"
BORDER = "#26292E"
TEXT = "#F3EEE6"
MUTED = "#A29C94"

TANGERINE = "#FF8A3D"
BUTTER = "#FFD45C"
SAGE = "#8FD694"
BLUSH = "#FF9EB1"

HEAT_SCALE = ["#1C1E22", "#2E4429", "#4C7A38", "#8FD694", "#FFD45C", "#FF8A3D"]

# ---------------------------------------------------------------------------
# Personal Profile Configuration
# ---------------------------------------------------------------------------
PROFILE = {
    "username": "Erormaker",
    "display_name": "Vignesh S",
    "roles": [
        "Full Stack Developer",
        "Backend Developer",
        "Web Developer",
        "Java Backend Developer",
    ],
    "location": "Chennai & Bengaluru, India",
    "college": "Mahendra Engineering College · B.E. ECE (2022–2026)",
    "learning": "Full Stack & Java Systems @ Infotech Solutions",
    "status": "Open to Roles",
    "email": "vignesh04747@gmail.com",
    "linkedin": "https://linkedin.com/in/vignesh047",
    "portfolio": "https://github.com/Erormaker/portfolio",
    "about_chat": [
        ("q", "Hey Vignesh! What's your core engineering stack?"),
        ("a", "Java, Spring Boot, React.js & MySQL — end-to-end web apps."),
        ("q", "What kind of systems do you enjoy building most?"),
        ("a", "REST APIs, JWT auth, relational schemas & real-time apps."),
        ("q", "Tell me about your recent full-stack projects."),
        ("a", "Built Quick Delivery, SmartPay wallet & a Socket.IO chat app."),
        ("q", "What are you focusing on right now?"),
        ("a", "Graduating 2026, training at Infotech Solutions & seeking SDE roles!"),
    ],
    # 36 tools across 3 tilted 3D rings (12 per ring)
    "tech_rings": [
        {
            "title": "BACKEND & DATA",
            "color": TANGERINE,
            "tools": [
                ("Java", "openjdk"),
                ("Spring Boot", "springboot"),
                ("Spring", "spring"),
                ("Hibernate", "hibernate"),
                ("Node.js", "nodedotjs"),
                ("Express", "express"),
                ("MySQL", "mysql"),
                ("MongoDB", "mongodb"),
                ("PostgreSQL", "postgresql"),
                ("Redis", "redis"),
                ("JWT", "jsonwebtokens"),
                ("Maven", "apachemaven"),
            ],
        },
        {
            "title": "FRONTEND & 3D",
            "color": BUTTER,
            "tools": [
                ("React", "react"),
                ("JavaScript", "javascript"),
                ("TypeScript", "typescript"),
                ("HTML5", "html5"),
                ("CSS3", "css"),
                ("Tailwind", "tailwindcss"),
                ("Next.js", "nextdotjs"),
                ("Three.js", "threedotjs"),
                ("Vite", "vite"),
                ("Redux", "redux"),
                ("Sass", "sass"),
                ("Bootstrap", "bootstrap"),
            ],
        },
        {
            "title": "TOOLS & CLOUD",
            "color": SAGE,
            "tools": [
                ("Git", "git"),
                ("GitHub", "github"),
                ("Docker", "docker"),
                ("Postman", "postman"),
                ("Vercel", "vercel"),
                ("IntelliJ", "intellijidea"),
                ("VS Code", "vscode"),
                ("Linux", "linux"),
                ("Firebase", "firebase"),
                ("Nginx", "nginx"),
                ("Socket.IO", "socketdotio"),
                ("Figma", "figma"),
            ],
        },
    ],
    # 4 Projects (from Resume + GitHub repos)
    "projects": [
        {
            "name": "Food-Delivery-System",
            "title": "Quick Delivery",
            "desc_1": "Full-stack food ordering platform with 3 roles (customer, owner,",
            "desc_2": "admin), JWT auth, normalized MySQL schema & live order tracking.",
            "lang": "Java",
            "tech": ["openjdk", "springboot", "react", "mysql"],
            "url": "https://github.com/Erormaker/Food-Delivery-System",
            "color": TANGERINE,
        },
        {
            "name": "Upi-App",
            "title": "SmartPay Wallet",
            "desc_1": "Digital wallet & P2P transfer app with QR payments, searchable",
            "desc_2": "history, velocity-check fraud detection & transactional integrity.",
            "lang": "Java",
            "tech": ["openjdk", "springboot", "react", "mysql"],
            "url": "https://github.com/Erormaker/Upi-App",
            "color": BLUSH,
        },
        {
            "name": "front-end-chat-app",
            "title": "Real-Time Chat App",
            "desc_1": "Bidirectional real-time messaging over Socket.IO with instant",
            "desc_2": "delivery, secure authentication & live online/offline presence.",
            "lang": "JavaScript",
            "tech": ["react", "springboot", "socketdotio", "mysql"],
            "url": "https://github.com/Erormaker/front-end-chat-app",
            "color": SAGE,
        },
        {
            "name": "portfolio",
            "title": "3D Developer Portfolio",
            "desc_1": "Interactive 3D web portfolio showcasing projects, skills &",
            "desc_2": "contact details, tuned for desktop & mobile on Vercel.",
            "lang": "TypeScript",
            "tech": ["react", "threedotjs", "css", "vercel"],
            "url": "https://github.com/Erormaker/portfolio",
            "color": BUTTER,
        },
    ],
    # Competitive Programming (user has no counts yet — clearly labelled Starter/Sample)
    "cp_platforms": [
        {
            "name": "LeetCode",
            "slug": "leetcode",
            "color": TANGERINE,
            "handle": "@Erormaker",
            "metric": "DSA Practice",
            "sub": "Sample · Ready to link",
            "progress": 0.28,
            "url": "https://leetcode.com/",
        },
        {
            "name": "CodeChef",
            "slug": "codechef",
            "color": BLUSH,
            "handle": "@erormaker",
            "metric": "Contests",
            "sub": "Sample · Ready to link",
            "progress": 0.22,
            "url": "https://www.codechef.com/",
        },
        {
            "name": "GeeksforGeeks",
            "slug": "geeksforgeeks",
            "color": SAGE,
            "handle": "@vignesh",
            "metric": "Java & SQL",
            "sub": "Sample · Ready to link",
            "progress": 0.35,
            "url": "https://www.geeksforgeeks.org/",
        },
        {
            "name": "HackerRank",
            "slug": "hackerrank",
            "color": BUTTER,
            "handle": "@vignesh04747",
            "metric": "Java & SQL",
            "sub": "Sample · Ready to link",
            "progress": 0.40,
            "url": "https://www.hackerrank.com/",
        },
    ],
    # 7 Link buttons
    "links": [
        {"label": "GitHub", "slug": "github", "color": TANGERINE, "url": "https://github.com/Erormaker"},
        {"label": "LinkedIn", "slug": "linkedin", "color": BUTTER, "url": "https://linkedin.com/in/vignesh047"},
        {"label": "Email", "slug": "gmail", "color": BLUSH, "url": "mailto:vignesh04747@gmail.com"},
        {"label": "Portfolio", "slug": "vercel", "color": SAGE, "url": "https://github.com/Erormaker/portfolio"},
        {"label": "LeetCode", "slug": "leetcode", "color": TANGERINE, "url": "https://leetcode.com/"},
        {"label": "CodeChef", "slug": "codechef", "color": BUTTER, "url": "https://www.codechef.com/"},
        {"label": "HackerRank", "slug": "hackerrank", "color": SAGE, "url": "https://www.hackerrank.com/"},
    ],
}

# ---------------------------------------------------------------------------
# Font Loading, hmtx Measurement & Subsetting
# ---------------------------------------------------------------------------
FONT_FILES = {
    "bricolage-500": ("Bricolage Grotesque", 500, FONTS_DIR / "bricolage-grotesque-latin-500-normal.woff"),
    "bricolage-700": ("Bricolage Grotesque", 700, FONTS_DIR / "bricolage-grotesque-latin-700-normal.woff"),
    "bricolage-800": ("Bricolage Grotesque", 800, FONTS_DIR / "bricolage-grotesque-latin-800-normal.woff"),
    "mono-400": ("Fragment Mono", 400, FONTS_DIR / "fragment-mono-latin-400-normal.woff"),
}

_FONT_CACHE = {}


def get_font(key: str) -> TTFont:
    if key not in _FONT_CACHE:
        _, _, path = FONT_FILES[key]
        _FONT_CACHE[key] = TTFont(str(path))
    return _FONT_CACHE[key]


def measure_text(text: str, font_key: str, size_px: float) -> float:
    """Measure exact text width in pixels using the font's hmtx and unitsPerEm."""
    font = get_font(font_key)
    upem = font["head"].unitsPerEm
    cmap = font.getBestCmap() or {}
    hmtx = font["hmtx"].metrics
    default_adv = hmtx.get(".notdef", (upem * 0.55, 0))[0]
    total = 0.0
    for ch in text:
        gname = cmap.get(ord(ch))
        if gname and gname in hmtx:
            total += hmtx[gname][0]
        else:
            total += default_adv
    return (total / upem) * size_px


def subset_font_b64(font_key: str, chars: set[str]) -> str:
    """Subset a WOFF font to the exact characters used and return base64 WOFF."""
    _, _, path = FONT_FILES[font_key]
    font = TTFont(str(path))
    unicodes = sorted({ord(c) for c in chars} | {0x20})
    opts = Options()
    opts.flavor = "woff"
    opts.layout_features = ["*"]
    opts.hinting = False
    subsetter = Subsetter(options=opts)
    subsetter.populate(unicodes=unicodes)
    subsetter.subset(font)
    buf = io.BytesIO()
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode("ascii")


# ---------------------------------------------------------------------------
# Icons & Color Helpers
# ---------------------------------------------------------------------------
with open(ICONS_PATH, "r", encoding="utf-8") as _f:
    ICONS = json.load(_f)


def esc(s: str) -> str:
    """Escape XML special characters including &."""
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#39;")
    )


def darken_if_light(hex_color: str, min_luma: float = 0.55) -> str:
    """Darken very light brand colours so they remain crisp on cream 3D balls."""
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return "#2A2D34"
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    luma = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
    if luma > min_luma:
        factor = 0.35 if luma > 0.8 else 0.55
        r, g, b = int(r * factor), int(g * factor), int(b * factor)
    return f"#{r:02X}{g:02X}{b:02X}"


def icon_svg(slug: str, x: float, y: float, size: float, fill: str | None = None, opacity: float = 1.0) -> str:
    info = ICONS.get(slug) or ICONS["github"]
    color = fill or f"#{info['hex']}"
    scale = size / 24.0
    op = f' opacity="{opacity:.3f}"' if opacity < 1.0 else ""
    return (
        f'<g transform="translate({x:.2f},{y:.2f}) scale({scale:.4f})"{op}>'
        f'<path d="{info["path"]}" fill="{color}"/></g>'
    )


# ---------------------------------------------------------------------------
# SVG Document Builder
# ---------------------------------------------------------------------------
class SvgDoc:
    def __init__(self, width: int, height: int, bg: str = BG_CARD, radius: int = 18):
        self.w = width
        self.h = height
        self.bg = bg
        self.radius = radius
        self.used_chars: dict[str, set[str]] = {k: set() for k in FONT_FILES}
        self.css_parts: list[str] = []
        self.defs_parts: list[str] = []
        self.body_parts: list[str] = []

    def track(self, font_key: str, text: str) -> str:
        self.used_chars[font_key].update(text)
        return esc(text)

    def text(
        self,
        x: float,
        y: float,
        content: str,
        font_key: str = "bricolage-500",
        size: float = 14,
        fill: str = TEXT,
        anchor: str = "start",
        cls: str = "",
        extra: str = "",
    ) -> str:
        family, weight, _ = FONT_FILES[font_key]
        escaped = self.track(font_key, content)
        cls_attr = f' class="{cls}"' if cls else ""
        anc_attr = f' text-anchor="{anchor}"' if anchor != "start" else ""
        ex_attr = f" {extra}" if extra else ""
        return (
            f'<text x="{x:.2f}" y="{y:.2f}" font-family="\'{family}\', sans-serif" '
            f'font-weight="{weight}" font-size="{size}" fill="{fill}"{anc_attr}{cls_attr}{ex_attr}>'
            f"{escaped}</text>"
        )

    def add_css(self, css: str):
        self.css_parts.append(css)

    def add_def(self, d: str):
        self.defs_parts.append(d)

    def add(self, s: str):
        self.body_parts.append(s)

    def render(self) -> str:
        font_faces = []
        for k, chars in self.used_chars.items():
            if not chars:
                continue
            family, weight, _ = FONT_FILES[k]
            b64 = subset_font_b64(k, chars)
            font_faces.append(
                f"@font-face {{ font-family: '{family}'; font-weight: {weight}; "
                f"font-style: normal; src: url('data:font/woff;base64,{b64}') format('woff'); }}"
            )

        reduced_css = (
            "@media (prefers-reduced-motion: reduce) { "
            "*, *::before, *::after { animation: none !important; transition: none !important; } "
            "}"
        )
        static_css = (
            "* { animation: none !important; transition: none !important; }"
            if STATIC_MODE
            else ""
        )
        style_block = "\n".join(font_faces + self.css_parts + [reduced_css, static_css])
        defs_block = "\n".join(self.defs_parts)
        body_block = "\n".join(self.body_parts)

        frame = (
            f'<rect x="0.75" y="0.75" width="{self.w - 1.5}" height="{self.h - 1.5}" '
            f'rx="{self.radius}" fill="{self.bg}" stroke="{BORDER}" stroke-width="1.5"/>'
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" fill="none">\n'
            f"<style>\n{style_block}\n</style>\n"
            f"<defs>\n{defs_block}\n</defs>\n"
            f"{frame}\n"
            f"{body_block}\n"
            f"</svg>\n"
        )


# ---------------------------------------------------------------------------
# GitHub Data Fetching (GraphQL + Achievements Scrape + Avatar + Fallback)
# ---------------------------------------------------------------------------
def http_get_bytes(url: str, headers: dict | None = None, timeout: int = 12) -> bytes | None:
    try:
        req = urllib.request.Request(
            url, headers={"User-Agent": "Mozilla/5.0 (profile-renderer)", **(headers or {})}
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except Exception:
        return None


def http_post_json(url: str, payload: dict, headers: dict | None = None, timeout: int = 15) -> dict | None:
    try:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "User-Agent": "Mozilla/5.0 (profile-renderer)",
                "Content-Type": "application/json",
                **(headers or {}),
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def build_sample_calendar(today: dt.date) -> list[list[dict]]:
    """Deterministic sample 53x7 contribution calendar clearly marked as sample."""
    rng = random.Random(42)
    start = today - dt.timedelta(days=52 * 7 + today.weekday() + 1)
    # align to Sunday
    while start.weekday() != 6:
        start -= dt.timedelta(days=1)
    weeks = []
    for w in range(53):
        days = []
        for d in range(7):
            cur = start + dt.timedelta(days=w * 7 + d)
            if cur > today:
                days.append({"date": cur.isoformat(), "count": 0, "future": True})
                continue
            wave = max(0.0, math.sin(w * 0.25) * 0.4 + 0.5)
            r = rng.random()
            if r < 0.28:
                cnt = 0
            elif r < 0.55:
                cnt = rng.randint(1, 3)
            elif r < 0.80:
                cnt = rng.randint(3, 7)
            elif r < 0.94:
                cnt = rng.randint(6, 12)
            else:
                cnt = int(rng.randint(10, 18) * wave + 2)
            days.append({"date": cur.isoformat(), "count": cnt, "future": False})
        weeks.append(days)
    return weeks


def fetch_github_data(username: str) -> dict:
    today = dt.date.today()
    data = {
        "is_sample": True,
        "username": username,
        "followers": 0,
        "repos": 13,
        "stars": 0,
        "commits": 142,
        "prs": 18,
        "issues": 9,
        "contributed_to": 4,
        "years": 1.3,
        "total_contributions": 412,
        "languages": [
            ("Java", 44.2, TANGERINE),
            ("JavaScript", 28.6, BUTTER),
            ("TypeScript", 13.4, SAGE),
            ("HTML", 8.1, BLUSH),
            ("CSS", 5.7, "#9E9589"),
        ],
        "calendar": build_sample_calendar(today),
        "achievements": [],
        "avatar_b64": "",
        "avatar_tiles": [],
    }

    # 1. Public REST user & repos (works even without GITHUB_TOKEN)
    u_raw = http_get_bytes(f"https://api.github.com/users/{username}")
    if u_raw:
        try:
            u = json.loads(u_raw.decode("utf-8"))
            data["followers"] = int(u.get("followers", 0))
            data["repos"] = int(u.get("public_repos", data["repos"]))
            created = u.get("created_at", "")
            if created:
                c_dt = dt.datetime.fromisoformat(created.replace("Z", "+00:00")).date()
                data["years"] = max(0.1, round((today - c_dt).days / 365.25, 1))
        except Exception:
            pass

    repos_raw = http_get_bytes(f"https://api.github.com/users/{username}/repos?per_page=100")
    if repos_raw:
        try:
            repos = json.loads(repos_raw.decode("utf-8"))
            if isinstance(repos, list) and repos:
                data["stars"] = sum(int(r.get("stargazers_count", 0)) for r in repos)
                lang_counts: dict[str, int] = {}
                for r in repos:
                    lg = r.get("language")
                    if lg:
                        lang_counts[lg] = lang_counts.get(lg, 0) + max(1, int(r.get("size", 1)))
                if lang_counts:
                    tot = sum(lang_counts.values())
                    palette = [TANGERINE, BUTTER, SAGE, BLUSH, "#9E9589"]
                    top5 = sorted(lang_counts.items(), key=lambda x: -x[1])[:5]
                    data["languages"] = [
                        (name, round(val * 100.0 / tot, 1), palette[i % len(palette)])
                        for i, (name, val) in enumerate(top5)
                    ]
        except Exception:
            pass

    # 2. GraphQL API when GITHUB_TOKEN is available
    if GITHUB_TOKEN:
        query = """
        query($login: String!) {
          user(login: $login) {
            createdAt
            followers { totalCount }
            repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
              totalCount
              nodes {
                stargazerCount
                languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
                  edges { size node { name } }
                }
              }
            }
            repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, PULL_REQUEST, ISSUE]) {
              totalCount
            }
            contributionsCollection {
              totalCommitContributions
              totalPullRequestContributions
              totalIssueContributions
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays { date contributionCount }
                }
              }
            }
          }
        }
        """
        gql = http_post_json(
            "https://api.github.com/graphql",
            {"query": query, "variables": {"login": username}},
            headers={"Authorization": f"Bearer {GITHUB_TOKEN}"},
        )
        user_node = ((gql or {}).get("data") or {}).get("user")
        if user_node:
            data["is_sample"] = False
            data["followers"] = user_node["followers"]["totalCount"]
            repo_nodes = user_node["repositories"]["nodes"]
            data["repos"] = user_node["repositories"]["totalCount"]
            data["stars"] = sum(r["stargazerCount"] for r in repo_nodes)
            data["contributed_to"] = user_node["repositoriesContributedTo"]["totalCount"]
            cc = user_node["contributionsCollection"]
            data["commits"] = cc["totalCommitContributions"]
            data["prs"] = cc["totalPullRequestContributions"]
            data["issues"] = cc["totalIssueContributions"]
            cal = cc["contributionCalendar"]
            data["total_contributions"] = cal["totalContributions"]
            weeks = []
            for w in cal["weeks"][-53:]:
                days = []
                for d in w["contributionDays"]:
                    days.append({"date": d["date"], "count": d["contributionCount"], "future": False})
                while len(days) < 7:
                    days.append({"date": "", "count": 0, "future": True})
                weeks.append(days)
            if weeks:
                data["calendar"] = weeks

            lang_bytes: dict[str, int] = {}
            for r in repo_nodes:
                for edge in (r.get("languages") or {}).get("edges") or []:
                    nm = edge["node"]["name"]
                    lang_bytes[nm] = lang_bytes.get(nm, 0) + edge["size"]
            if lang_bytes:
                tot = sum(lang_bytes.values())
                palette = [TANGERINE, BUTTER, SAGE, BLUSH, "#9E9589"]
                top5 = sorted(lang_bytes.items(), key=lambda x: -x[1])[:5]
                data["languages"] = [
                    (name, round(val * 100.0 / tot, 1), palette[i % len(palette)])
                    for i, (name, val) in enumerate(top5)
                ]

    # 3. Scrape Achievements from github.com/USERNAME?tab=achievements
    ach_html = http_get_bytes(f"https://github.com/{username}?tab=achievements")
    if ach_html:
        txt = ach_html.decode("utf-8", "ignore")
        found = re.findall(r'alt="Achievement:\s*([^"]+)"', txt)
        tiers = re.findall(r'achievement-tier-label[^>]*>\s*x(\d+)', txt)
        parsed = []
        seen = set()
        for idx, name in enumerate(found):
            if name in seen:
                continue
            seen.add(name)
            tier = f"x{tiers[idx]}" if idx < len(tiers) else ""
            parsed.append({"name": name, "tier": tier, "sample": False})
        if parsed:
            data["achievements"] = parsed[:6]

    if not data["achievements"]:
        data["achievements"] = [
            {"name": "Quickdraw", "tier": "", "sample": True},
            {"name": "Pull Shark", "tier": "x2", "sample": True},
            {"name": "YOLO", "tier": "", "sample": True},
            {"name": "Pair Extraordinaire", "tier": "x2", "sample": True},
            {"name": "Starstruck", "tier": "", "sample": True},
            {"name": "Galaxy Brain", "tier": "", "sample": True},
        ]

    # 4. Avatar download & ~450 colour tiles sampling with Pillow
    av_bytes = http_get_bytes(f"https://avatars.githubusercontent.com/{username}?s=240")
    if av_bytes:
        try:
            img = Image.open(io.BytesIO(av_bytes)).convert("RGBA").resize((210, 210), Image.Resampling.LANCZOS)
        except Exception:
            img = None
    else:
        img = None

    if img is None:
        # Clean generated fallback portrait if offline
        img = Image.new("RGBA", (210, 210), (22, 24, 28, 255))
        draw = ImageDraw.Draw(img)
        draw.ellipse((15, 15, 195, 195), fill=(38, 41, 46, 255))
        draw.ellipse((65, 45, 145, 125), fill=(255, 138, 61, 255))
        draw.pieslice((35, 125, 175, 225), 180, 360, fill=(255, 212, 92, 255))

    # Circular mask for embedded avatar PNG
    mask = Image.new("L", (210, 210), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 209, 209), fill=255)
    circ = Image.new("RGBA", (210, 210), (0, 0, 0, 0))
    circ.paste(img, (0, 0), mask)
    buf = io.BytesIO()
    circ.save(buf, format="PNG")
    data["avatar_b64"] = base64.b64encode(buf.getvalue()).decode("ascii")

    # Sample ~450 circular grid tiles (grid 24x24 inside circle -> ~452 tiles)
    rgb = img.convert("RGB")
    tiles = []
    rng = random.Random(101)
    step = 210.0 / 24.0
    for gy in range(24):
        for gx in range(24):
            cx = (gx + 0.5) * step
            cy = (gy + 0.5) * step
            dist = math.hypot(cx - 105.0, cy - 105.0)
            if dist <= 101.0:
                px = min(209, max(0, int(cx)))
                py = min(209, max(0, int(cy)))
                r, g, b = rgb.getpixel((px, py))
                ang = rng.uniform(0, 2 * math.pi)
                rad = rng.uniform(70, 165)
                tiles.append({
                    "x": round(gx * step, 1),
                    "y": round(gy * step, 1),
                    "s": round(step - 0.6, 1),
                    "c": f"#{r:02x}{g:02x}{b:02x}",
                    "dx": round(math.cos(ang) * rad, 1),
                    "dy": round(math.sin(ang) * rad, 1),
                    "rot": round(rng.uniform(-180, 180), 1),
                })
    data["avatar_tiles"] = tiles
    return data


def heat_color(count: int, max_c: int) -> str:
    if count <= 0:
        return HEAT_SCALE[0]
    ratio = count / max(1, max_c)
    if ratio < 0.20:
        return HEAT_SCALE[1]
    if ratio < 0.40:
        return HEAT_SCALE[2]
    if ratio < 0.65:
        return HEAT_SCALE[3]
    if ratio < 0.85:
        return HEAT_SCALE[4]
    return HEAT_SCALE[5]


# ---------------------------------------------------------------------------
# CARD 1: Header (1280 x 380)
# ---------------------------------------------------------------------------
def render_header(data: dict) -> str:
    doc = SvgDoc(1280, 380)
    cx, cy = 195.0, 190.0

    doc.add_def(
        f'<linearGradient id="hdr-ring" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="{TANGERINE}"/>'
        f'<stop offset="50%" stop-color="{BUTTER}"/>'
        f'<stop offset="100%" stop-color="{SAGE}"/>'
        f"</linearGradient>"
        f'<clipPath id="av-clip"><circle cx="{cx}" cy="{cy}" r="102"/></clipPath>'
        f'<linearGradient id="scan-grad" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.38"/>'
        f'<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f"</linearGradient>"
    )

    doc.add_css("""
    @keyframes hdr-spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    @keyframes hdr-orbit { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    @keyframes hdr-tile {
      0%, 100% { transform: translate(var(--dx), var(--dy)) rotate(var(--r)); opacity: 0; }
      18%, 68% { transform: translate(0px, 0px) rotate(0deg); opacity: 1; }
      82% { transform: translate(var(--dx), var(--dy)) rotate(var(--r)); opacity: 0; }
    }
    @keyframes hdr-photo {
      0%, 24%, 76%, 100% { opacity: 0; }
      32%, 66% { opacity: 1; }
    }
    @keyframes hdr-scan {
      0%, 33% { transform: translateX(-140px); opacity: 0; }
      38% { opacity: 1; }
      54% { transform: translateX(140px); opacity: 1; }
      58%, 100% { transform: translateX(140px); opacity: 0; }
    }
    @keyframes role-cycle {
      0%, 22% { opacity: 1; }
      25%, 97% { opacity: 0; }
      100% { opacity: 1; }
    }
    @keyframes blink-cur { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }
    .hdr-spin { transform-origin: 195px 190px; animation: hdr-spin 16s linear infinite; }
    .hdr-orbit { transform-origin: 195px 190px; animation: hdr-orbit 28s linear infinite; }
    .hdr-tile { animation: hdr-tile 14s cubic-bezier(0.22,1,0.36,1) infinite; }
    .hdr-photo { animation: hdr-photo 14s ease-in-out infinite; }
    .hdr-scan { animation: hdr-scan 14s ease-in-out infinite; }
    .cur-blink { animation: blink-cur 1s steps(1) infinite; }
    """)

    # 52 radial bars showing weekly contributions in heat colours
    weekly_totals = [sum(d["count"] for d in w) for w in data["calendar"][:52]]
    max_wk = max([1] + weekly_totals)
    bars_svg = []
    for i, tot in enumerate(weekly_totals):
        ang = (i / 52.0) * 2 * math.pi - math.pi / 2
        r0 = 118.0
        r1 = r0 + 5.0 + (tot / max_wk) * 22.0
        x1, y1 = cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)
        x2, y2 = cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)
        col = heat_color(tot, max_wk)
        bars_svg.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{col}" stroke-width="3.2" stroke-linecap="round"/>'
        )
    doc.add('<g opacity="0.92">' + "".join(bars_svg) + "</g>")

    # Dashed orbit circle + 8 orbiting tech logos
    doc.add(f'<circle cx="{cx}" cy="{cy}" r="158" stroke="{BORDER}" stroke-width="1.2" stroke-dasharray="4 6"/>')
    orbit_slugs = ["openjdk", "springboot", "react", "mysql", "javascript", "docker", "git", "hibernate"]
    orbit_items = []
    for idx, slug in enumerate(orbit_slugs):
        ang = (idx / 8.0) * 2 * math.pi
        ox = cx + 158.0 * math.cos(ang)
        oy = cy + 158.0 * math.sin(ang)
        orbit_items.append(
            f'<g transform="translate({ox:.1f},{oy:.1f})">'
            f'<circle r="13" fill="{BG_ELEVATED}" stroke="{BORDER}" stroke-width="1.2"/>'
            + icon_svg(slug, -7.5, -7.5, 15.0, fill=TEXT)
            + "</g>"
        )
    doc.add('<g class="hdr-orbit">' + "".join(orbit_items) + "</g>")

    # Spinning gradient ring
    doc.add(
        f'<circle cx="{cx}" cy="{cy}" r="110" stroke="url(#hdr-ring)" stroke-width="3.5" '
        f'stroke-dasharray="480 120" class="hdr-spin"/>'
    )

    # Avatar mosaic (~450 colour tiles) + real photo cross-fade + scan sweep
    tiles_g = []
    av_x0, av_y0 = cx - 105.0, cy - 105.0
    if not STATIC_MODE:
        for t in data["avatar_tiles"]:
            tx = av_x0 + t["x"]
            ty = av_y0 + t["y"]
            tiles_g.append(
                f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{t["s"]}" height="{t["s"]}" rx="1.5" '
                f'fill="{t["c"]}" class="hdr-tile" style="--dx:{t["dx"]}px;--dy:{t["dy"]}px;--r:{t["rot"]}deg"/>'
            )
    doc.add(f'<g clip-path="url(#av-clip)">')
    if tiles_g:
        doc.add("<g>" + "".join(tiles_g) + "</g>")
    photo_cls = ' class="hdr-photo"' if not STATIC_MODE else ""
    doc.add(
        f'<image href="data:image/png;base64,{data["avatar_b64"]}" '
        f'x="{av_x0}" y="{av_y0}" width="210" height="210"{photo_cls}/>'
    )
    if not STATIC_MODE:
        doc.add(
            f'<rect x="{cx - 35}" y="{cy - 105}" width="70" height="210" '
            f'fill="url(#scan-grad)" class="hdr-scan"/>'
        )
    doc.add("</g>")

    # Small status bubble
    st_text = PROFILE["status"]
    st_w = measure_text(st_text, "mono-400", 11) + 28
    doc.add(
        f'<rect x="{cx - st_w / 2:.1f}" y="286" width="{st_w:.1f}" height="24" rx="12" '
        f'fill="{BG_ELEVATED}" stroke="{BORDER}" stroke-width="1.2"/>'
    )
    doc.add(f'<circle cx="{cx - st_w / 2 + 13:.1f}" cy="298" r="4" fill="{SAGE}"/>')
    doc.add(doc.text(cx - st_w / 2 + 22, 302, st_text, "mono-400", 11, TEXT))

    # Right column
    rx = 410.0
    doc.add(doc.text(rx, 64, "~/github $ whoami", "mono-400", 15, TANGERINE))
    doc.add(doc.text(rx, 134, PROFILE["display_name"], "bricolage-800", 70, TEXT))

    # Typewriter cycling 4 roles with tangerine block cursor
    roles = PROFILE["roles"]
    for idx, role in enumerate(roles):
        rw = measure_text(role, "mono-400", 19)
        delay = idx * 3.5
        if STATIC_MODE and idx > 0:
            continue
        anim = (
            f'style="opacity:0;animation:role-cycle 14s {delay:.1f}s infinite"'
            if not STATIC_MODE
            else ""
        )
        doc.add(f'<g {anim}>')
        doc.add(doc.text(rx, 174, f"> {role}", "mono-400", 19, BUTTER))
        cur_x = rx + measure_text("> ", "mono-400", 19) + rw + 4
        doc.add(f'<rect x="{cur_x:.1f}" y="157" width="11" height="20" rx="2" fill="{TANGERINE}" class="cur-blink"/>')
        doc.add("</g>")

    # Location, college and learning lines with small drawn icons
    info_lines = [
        ("loc", PROFILE["location"], 216, TANGERINE),
        ("edu", PROFILE["college"], 244, BUTTER),
        ("learn", PROFILE["learning"], 272, SAGE),
    ]
    for kind, txt, iy, col in info_lines:
        if kind == "loc":
            doc.add(
                f'<path d="M{rx+7} {iy-11}a5 5 0 0 1 10 0c0 4-5 9-5 9s-5-5-5-9z" '
                f'stroke="{col}" stroke-width="1.6" fill="none"/>'
                f'<circle cx="{rx+12}" cy="{iy-11}" r="1.6" fill="{col}"/>'
            )
        elif kind == "edu":
            doc.add(
                f'<path d="M{rx+2} {iy-8}l10-5 10 5-10 5-10-5zm3 2v4c0 2 14 2 14 0v-4" '
                f'stroke="{col}" stroke-width="1.5" fill="none"/>'
            )
        else:
            doc.add(
                f'<path d="M{rx+4} {iy-12}h16v10H{rx+4}zM{rx+8} {iy-7}h8" '
                f'stroke="{col}" stroke-width="1.5" fill="none"/>'
            )
        doc.add(doc.text(rx + 28, iy - 3, txt, "bricolage-500", 15, MUTED))

    # Bottom stat pills: Followers, Stars, Repos, Yearly Contributions
    sample_tag = " (sample)" if data["is_sample"] else ""
    pills = [
        ("FOLLOWERS", str(data["followers"]), TANGERINE),
        ("STARS", str(data["stars"]), BUTTER),
        ("REPOS", str(data["repos"]), SAGE),
        (f"CONTRIBUTIONS{sample_tag.upper()}", str(data["total_contributions"]), BLUSH),
    ]
    px = rx
    for label, val, col in pills:
        lw = measure_text(label, "mono-400", 10.5)
        vw = measure_text(val, "bricolage-700", 18)
        pw = max(lw, vw) + 32
        doc.add(
            f'<rect x="{px:.1f}" y="298" width="{pw:.1f}" height="52" rx="12" '
            f'fill="{BG_ELEVATED}" stroke="{BORDER}" stroke-width="1.2"/>'
        )
        doc.add(f'<rect x="{px:.1f}" y="298" width="4" height="52" rx="2" fill="{col}"/>')
        doc.add(doc.text(px + 14, 317, label, "mono-400", 10.5, MUTED))
        doc.add(doc.text(px + 14, 340, val, "bricolage-700", 18, TEXT))
        px += pw + 14

    return doc.render()


# ---------------------------------------------------------------------------
# CARD 2: About as a Chat App (1280 x 520)
# ---------------------------------------------------------------------------
def render_about(data: dict) -> str:
    doc = SvgDoc(1280, 520)
    doc.add_def(f'<clipPath id="chat-av"><circle cx="48" cy="40" r="18"/></clipPath>')

    doc.add_css("""
    @keyframes chat-dot {
      0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
      30% { transform: translateY(-4px); opacity: 1; }
    }
    @keyframes bubble-pop {
      0% { opacity: 0; transform: translateY(8px) scale(0.97); }
      4%, 88% { opacity: 1; transform: translateY(0) scale(1); }
      95%, 100% { opacity: 0; transform: translateY(-4px) scale(0.98); }
    }
    @keyframes typing-show {
      0% { opacity: 0; }
      1%, 8% { opacity: 1; }
      10%, 100% { opacity: 0; }
    }
    """)

    # Header bar
    doc.add(f'<rect x="1" y="1" width="1278" height="78" rx="17" fill="{BG_ELEVATED}"/>')
    doc.add(f'<line x1="1" y1="79" x2="1279" y2="79" stroke="{BORDER}" stroke-width="1.2"/>')
    doc.add(
        f'<image href="data:image/png;base64,{data["avatar_b64"]}" '
        f'x="30" y="22" width="36" height="36" clip-path="url(#chat-av)"/>'
    )
    doc.add(f'<circle cx="61" cy="53" r="5.5" fill="{SAGE}" stroke="{BG_ELEVATED}" stroke-width="2"/>')
    doc.add(doc.text(80, 38, f"{PROFILE['display_name']} · @{PROFILE['username']}", "bricolage-700", 17, TEXT))
    doc.add(doc.text(80, 58, "online · usually replies in a commit", "mono-400", 12, SAGE))
    doc.add(doc.text(1240, 46, "CHAT // ABOUT ME", "mono-400", 12, MUTED, anchor="end"))

    # 8 alternating bubbles
    y = 102.0
    for idx, (side, msg) in enumerate(PROFILE["about_chat"]):
        tw = measure_text(msg, "bricolage-500", 14.5)
        bw = tw + 36
        bh = 38
        bx = 36.0 if side == "q" else 1244.0 - bw
        fill = "#1D2026" if side == "q" else TANGERINE
        t_col = TEXT if side == "q" else BG_CARD

        delay_t = idx * 2.3
        delay_b = delay_t + 0.65

        if not STATIC_MODE:
            # Typing indicator 3 bouncing dots
            tx = bx if side == "q" else 1244.0 - 58
            doc.add(
                f'<g style="opacity:0;animation:typing-show 22s {delay_t:.2f}s infinite">'
                f'<rect x="{tx:.1f}" y="{y:.1f}" width="58" height="32" rx="16" fill="{BG_ELEVATED}" stroke="{BORDER}"/>'
                f'<circle cx="{tx+17:.1f}" cy="{y+16:.1f}" r="3.5" fill="{MUTED}" style="animation:chat-dot 1s 0s infinite"/>'
                f'<circle cx="{tx+29:.1f}" cy="{y+16:.1f}" r="3.5" fill="{MUTED}" style="animation:chat-dot 1s 0.15s infinite"/>'
                f'<circle cx="{tx+41:.1f}" cy="{y+16:.1f}" r="3.5" fill="{MUTED}" style="animation:chat-dot 1s 0.30s infinite"/>'
                f"</g>"
            )

        b_style = (
            f' style="opacity:0;animation:bubble-pop 22s {delay_b:.2f}s infinite"'
            if not STATIC_MODE
            else ""
        )
        doc.add(f"<g{b_style}>")
        doc.add(f'<rect x="{bx:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh}" rx="18" fill="{fill}"/>')
        doc.add(doc.text(bx + 18, y + 24, msg, "bricolage-500", 14.5, t_col))
        doc.add("</g>")
        y += 50.0

    return doc.render()


# ---------------------------------------------------------------------------
# CARD 3: Tech Stack — 36 tools on 3 tilted 3D rings (1280 x 440)
# ---------------------------------------------------------------------------
def render_tech_stack() -> str:
    doc = SvgDoc(1280, 440)
    doc.add_def(
        f'<radialGradient id="cream-ball" cx="35%" cy="30%" r="68%">'
        f'<stop offset="0%" stop-color="#FFFFFF"/>'
        f'<stop offset="55%" stop-color="#EAE2D6"/>'
        f'<stop offset="100%" stop-color="#B7AD9E"/>'
        f"</radialGradient>"
        f'<filter id="ball-shadow" x="-30%" y="-30%" width="160%" height="160%">'
        f'<feDropShadow dx="0" dy="6" stdDeviation="4" flood-color="#000000" flood-opacity="0.55"/>'
        f"</filter>"
    )

    doc.add(doc.text(36, 44, "TECH STACK · 36 TOOLS", "bricolage-800", 24, TEXT))
    doc.add(doc.text(1244, 44, "3D ORBITAL RINGS", "mono-400", 12, MUTED, anchor="end"))

    centers = [235.0, 640.0, 1045.0]
    cy = 248.0
    rx, ry = 165.0, 58.0
    dur = 18.0

    for r_idx, ring in enumerate(PROFILE["tech_rings"]):
        rcx = centers[r_idx]
        direction = 1 if r_idx % 2 == 0 else -1
        doc.add(doc.text(rcx, 86, ring["title"], "mono-400", 13, ring["color"], anchor="middle"))

        # Tilted ellipse guide
        doc.add(
            f'<ellipse cx="{rcx}" cy="{cy}" rx="{rx}" ry="{ry}" '
            f'stroke="{ring["color"]}" stroke-opacity="0.28" stroke-width="1.5" stroke-dasharray="5 5"/>'
        )
        # Center core emblem
        doc.add(
            f'<circle cx="{rcx}" cy="{cy}" r="36" fill="{BG_ELEVATED}" stroke="{ring["color"]}" stroke-width="1.5"/>'
        )
        doc.add(doc.text(rcx, cy + 5, f"{len(ring['tools'])}", "bricolage-800", 20, ring["color"], anchor="middle"))

        # Back half & front half layers
        back_layer = []
        front_layer = []
        n = len(ring["tools"])
        steps = 24

        for t_idx, (label, slug) in enumerate(ring["tools"]):
            base_ang = (t_idx / n) * 2 * math.pi
            info = ICONS.get(slug) or ICONS["github"]
            brand_col = darken_if_light(info["hex"])

            if STATIC_MODE:
                ang = base_ang
                px = rcx + rx * math.cos(ang)
                py = cy + ry * math.sin(ang)
                sc = 0.72 + 0.34 * ((math.sin(ang) + 1) / 2)
                op = 0.45 + 0.55 * ((math.sin(ang) + 1) / 2)
                item = (
                    f'<g transform="translate({px:.1f},{py:.1f}) scale({sc:.2f})" opacity="{op:.2f}">'
                    f'<circle r="21" fill="url(#cream-ball)" filter="url(#ball-shadow)"/>'
                    f'<circle r="19.5" stroke="#FFFFFF" stroke-opacity="0.6" stroke-width="1"/>'
                    + icon_svg(slug, -11, -11, 22, fill=brand_col)
                    + "</g>"
                )
                if math.sin(ang) < 0:
                    back_layer.append(item)
                else:
                    front_layer.append(item)
                continue

            # SMIL keyframe values around the ellipse
            trans_vals = []
            scale_vals = []
            op_vals = []
            for s in range(steps + 1):
                frac = s / steps
                ang = base_ang + direction * frac * 2 * math.pi
                px = rcx + rx * math.cos(ang)
                py = cy + ry * math.sin(ang)
                depth = (math.sin(ang) + 1.0) / 2.0  # 0=back, 1=front
                sc = 0.68 + 0.38 * depth
                op = 0.42 + 0.58 * depth
                trans_vals.append(f"{px:.1f} {py:.1f}")
                scale_vals.append(f"{sc:.2f}")
                op_vals.append(f"{op:.2f}")

            t_str = ";".join(trans_vals)
            s_str = ";".join(scale_vals)
            o_str = ";".join(op_vals)

            item = (
                f"<g>"
                f'<animateTransform attributeName="transform" type="translate" values="{t_str}" dur="{dur}s" repeatCount="indefinite"/>'
                f'<g>'
                f'<animateTransform attributeName="transform" type="scale" values="{s_str}" dur="{dur}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="{o_str}" dur="{dur}s" repeatCount="indefinite"/>'
                f'<circle r="21" fill="url(#cream-ball)" filter="url(#ball-shadow)"/>'
                f'<ellipse cx="-6" cy="-8" rx="7" ry="4" fill="#FFFFFF" opacity="0.65"/>'
                + icon_svg(slug, -11, -11, 22, fill=brand_col)
                + f"<title>{esc(label)}</title>"
                + "</g></g>"
            )
            if math.sin(base_ang) < 0:
                back_layer.append(item)
            else:
                front_layer.append(item)

        # Draw back layer behind core, front layer in front of core
        doc.body_parts.insert(len(doc.body_parts) - 1, "<g>" + "".join(back_layer) + "</g>")
        doc.add("<g>" + "".join(front_layer) + "</g>")

        # Compact legend under each ring
        names_str = " · ".join(t[0] for t in ring["tools"][:6])
        names_str2 = " · ".join(t[0] for t in ring["tools"][6:])
        doc.add(doc.text(rcx, 382, names_str, "mono-400", 10.5, MUTED, anchor="middle"))
        doc.add(doc.text(rcx, 402, names_str2, "mono-400", 10.5, MUTED, anchor="middle"))

    return doc.render()


# ---------------------------------------------------------------------------
# CARD 4a: GitHub Stats — Isometric 3D Bars + Gold 3D Rank Coin (630 x 340)
# ---------------------------------------------------------------------------
def compute_rank(data: dict) -> str:
    score = data["commits"] * 1.2 + data["prs"] * 4 + data["stars"] * 5 + data["repos"] * 3 + data["followers"] * 4
    if score >= 800:
        return "S"
    if score >= 500:
        return "A+"
    if score >= 300:
        return "A"
    if score >= 180:
        return "A-"
    if score >= 90:
        return "B+"
    return "B"


def render_stats(data: dict) -> str:
    doc = SvgDoc(630, 340)
    doc.add_def(
        f'<linearGradient id="gold-coin" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0%" stop-color="#FFF2B2"/>'
        f'<stop offset="45%" stop-color="{BUTTER}"/>'
        f'<stop offset="100%" stop-color="#C98A1B"/>'
        f"</linearGradient>"
    )
    doc.add_css("""
    @keyframes coin-flip {
      0%, 72%, 100% { transform: scaleX(1); }
      84% { transform: scaleX(0.08); }
    }
    .coin-flip { transform-origin: 515px 175px; animation: coin-flip 6s ease-in-out infinite; }
    """)

    tag = "SAMPLE" if data["is_sample"] else "LIVE"
    doc.add(doc.text(28, 40, "GITHUB STATS", "bricolage-800", 20, TEXT))
    doc.add(doc.text(602, 40, tag, "mono-400", 11, TANGERINE, anchor="end"))

    metrics = [
        ("Commits", data["commits"], TANGERINE),
        ("PRs", data["prs"], BUTTER),
        ("Issues", data["issues"], SAGE),
        ("Stars", data["stars"], BLUSH),
        ("Repos", data["repos"], "#E6A15C"),
    ]
    floor_y = 268.0
    max_h = 155.0
    max_log = max(math.log1p(m[1]) for m in metrics) or 1.0

    for i, (lbl, val, col) in enumerate(metrics):
        bx = 42.0 + i * 74.0
        bw = 34.0
        h = 18.0 + (math.log1p(val) / max_log) * (max_h - 18.0)
        y_top = floor_y - h
        dx, dy = 14.0, -9.0

        # Isometric 3D bar (front, right, top)
        if STATIC_MODE:
            front = f'<rect x="{bx}" y="{y_top:.1f}" width="{bw}" height="{h:.1f}" fill="{col}"/>'
            side = (
                f'<polygon points="{bx+bw},{y_top:.1f} {bx+bw+dx},{y_top+dy:.1f} '
                f'{bx+bw+dx},{floor_y+dy:.1f} {bx+bw},{floor_y}" fill="{col}" opacity="0.65"/>'
            )
            top = (
                f'<polygon points="{bx},{y_top:.1f} {bx+dx},{y_top+dy:.1f} '
                f'{bx+bw+dx},{y_top+dy:.1f} {bx+bw},{y_top:.1f}" fill="#FFFFFF" opacity="0.35"/>'
            )
            doc.add(front + side + top)
        else:
            delay = f"{i * 0.08:.2f}s"
            doc.add(
                f'<rect x="{bx}" y="{floor_y}" width="{bw}" height="0" fill="{col}">'
                f'<animate attributeName="y" from="{floor_y}" to="{y_top:.1f}" dur="0.7s" begin="{delay}" fill="freeze"/>'
                f'<animate attributeName="height" from="0" to="{h:.1f}" dur="0.7s" begin="{delay}" fill="freeze"/>'
                f"</rect>"
            )
            doc.add(
                f'<polygon points="{bx+bw},{y_top:.1f} {bx+bw+dx},{y_top+dy:.1f} '
                f'{bx+bw+dx},{floor_y+dy:.1f} {bx+bw},{floor_y}" fill="{col}" opacity="0">'
                f'<animate attributeName="opacity" from="0" to="0.65" dur="0.3s" begin="{0.45+i*0.08:.2f}s" fill="freeze"/>'
                f"</polygon>"
            )
            doc.add(
                f'<polygon points="{bx},{y_top:.1f} {bx+dx},{y_top+dy:.1f} '
                f'{bx+bw+dx},{y_top+dy:.1f} {bx+bw},{y_top:.1f}" fill="#FFFFFF" opacity="0">'
                f'<animate attributeName="opacity" from="0" to="0.35" dur="0.3s" begin="{0.45+i*0.08:.2f}s" fill="freeze"/>'
                f"</polygon>"
            )

        doc.add(doc.text(bx + bw / 2 + 4, y_top - 14, str(val), "bricolage-700", 14, TEXT, anchor="middle"))
        doc.add(doc.text(bx + bw / 2, floor_y + 24, lbl, "mono-400", 11, MUTED, anchor="middle"))

    # Gold 3D rank coin
    rank = compute_rank(data)
    doc.add('<g class="coin-flip">')
    doc.add('<circle cx="515" cy="175" r="56" fill="#9E6B12"/>')
    doc.add('<circle cx="515" cy="171" r="54" fill="url(#gold-coin)" stroke="#FFF5C8" stroke-width="2"/>')
    doc.add('<circle cx="515" cy="171" r="44" stroke="#8F5D0B" stroke-width="1.5" stroke-dasharray="4 3"/>')
    doc.add(doc.text(515, 184, rank, "bricolage-800", 40, BG_CARD, anchor="middle"))
    doc.add("</g>")
    doc.add(doc.text(515, 255, "DEV RANK", "mono-400", 11, BUTTER, anchor="middle"))
    return doc.render()


# ---------------------------------------------------------------------------
# CARD 4b: Most Used Languages — Tilted 3D Donut (630 x 340)
# ---------------------------------------------------------------------------
def render_languages(data: dict) -> str:
    doc = SvgDoc(630, 340)
    doc.add(doc.text(28, 40, "MOST USED LANGUAGES", "bricolage-800", 20, TEXT))
    doc.add(doc.text(602, 40, "BY REPO BYTES", "mono-400", 11, MUTED, anchor="end"))

    doc.add_css("""
    @keyframes slice-lift {
      0%, 100% { transform: translateY(0px); }
      50% { transform: translateY(-9px); }
    }
    .top-slice { animation: slice-lift 4s ease-in-out infinite; }
    """)

    cx, cy = 205.0, 185.0
    rx, ry = 128.0, 74.0
    irx, iry = 66.0, 38.0
    depth = 22.0

    langs = data["languages"]
    total = sum(l[1] for l in langs) or 100.0
    ang = -math.pi / 2

    for idx, (name, pct, col) in enumerate(langs):
        span = (pct / total) * 2 * math.pi
        a0, a1 = ang, ang + span
        ang = a1
        large = 1 if span > math.pi else 0

        x0, y0 = cx + rx * math.cos(a0), cy + ry * math.sin(a0)
        x1, y1 = cx + rx * math.cos(a1), cy + ry * math.sin(a1)
        ix0, iy0 = cx + irx * math.cos(a0), cy + iry * math.sin(a0)
        ix1, iy1 = cx + irx * math.cos(a1), cy + iry * math.sin(a1)

        cls = ' class="top-slice"' if idx == 0 and not STATIC_MODE else ""
        doc.add(f"<g{cls}>")
        # Extruded front wall
        wall = (
            f"M{x0:.1f},{y0:.1f} A{rx},{ry} 0 {large} 1 {x1:.1f},{y1:.1f} "
            f"L{x1:.1f},{y1+depth:.1f} A{rx},{ry} 0 {large} 0 {x0:.1f},{y0+depth:.1f} Z"
        )
        doc.add(f'<path d="{wall}" fill="{col}" opacity="0.58"/>')
        # Top donut slice
        top_path = (
            f"M{x0:.1f},{y0:.1f} A{rx},{ry} 0 {large} 1 {x1:.1f},{y1:.1f} "
            f"L{ix1:.1f},{iy1:.1f} A{irx},{iry} 0 {large} 0 {ix0:.1f},{iy0:.1f} Z"
        )
        doc.add(f'<path d="{top_path}" fill="{col}" stroke="{BG_CARD}" stroke-width="1.5"/>')
        doc.add("</g>")

    # Legend on the right
    ly = 105.0
    for name, pct, col in langs:
        doc.add(f'<rect x="382" y="{ly-11}" width="12" height="12" rx="3" fill="{col}"/>')
        doc.add(doc.text(404, ly, name, "bricolage-700", 14.5, TEXT))
        doc.add(doc.text(596, ly, f"{pct:.1f}%", "mono-400", 13.5, MUTED, anchor="end"))
        doc.add(f'<rect x="382" y="{ly+10}" width="214" height="5" rx="2.5" fill="{BG_MUTED}"/>')
        doc.add(f'<rect x="382" y="{ly+10}" width="{214 * pct / 100.0:.1f}" height="5" rx="2.5" fill="{col}"/>')
        ly += 44.0

    return doc.render()


# ---------------------------------------------------------------------------
# CARD 5: Streak Card (1280 x 220)
# ---------------------------------------------------------------------------
def compute_streaks(calendar: list[list[dict]]) -> tuple[int, str, str, int, str, str]:
    flat = [d for w in calendar for d in w if d["date"] and not d["future"]]
    if not flat:
        return 0, "-", "-", 0, "-", "-"
    best, cur = 0, 0
    best_s = best_e = cur_s = flat[0]["date"]
    for d in flat:
        if d["count"] > 0:
            if cur == 0:
                cur_s = d["date"]
            cur += 1
            if cur > best:
                best = cur
                best_s, best_e = cur_s, d["date"]
        else:
            cur = 0
    # current streak from end (allow today=0 if yesterday>0)
    c_streak = 0
    c_s = c_e = flat[-1]["date"]
    idx = len(flat) - 1
    if flat[idx]["count"] == 0 and idx > 0 and flat[idx - 1]["count"] > 0:
        idx -= 1
    while idx >= 0 and flat[idx]["count"] > 0:
        c_s = flat[idx]["date"]
        if c_streak == 0:
            c_e = flat[idx]["date"]
        c_streak += 1
        idx -= 1
    return c_streak, c_s, c_e, best, best_s, best_e


def render_streak(data: dict) -> str:
    doc = SvgDoc(1280, 220)
    c_str, c_s, c_e, b_str, b_s, b_e = compute_streaks(data["calendar"])
    flat = [d for w in data["calendar"] for d in w if d["date"] and not d["future"]]
    start_d = flat[0]["date"] if flat else "—"
    end_d = flat[-1]["date"] if flat else "—"

    doc.add_css("""
    @keyframes flame-flicker {
      0%, 100% { transform: scaleY(1) rotate(-2deg); }
      50% { transform: scaleY(1.1) rotate(2deg); }
    }
    .flame { transform-origin: 640px 58px; animation: flame-flicker 1.4s ease-in-out infinite; }
    """)

    # Dividers
    doc.add(f'<line x1="426" y1="34" x2="426" y2="186" stroke="{BORDER}" stroke-width="1.2"/>')
    doc.add(f'<line x1="854" y1="34" x2="854" y2="186" stroke="{BORDER}" stroke-width="1.2"/>')

    # Left: Total Contributions
    doc.add(doc.text(213, 56, "TOTAL CONTRIBUTIONS", "mono-400", 12, MUTED, anchor="middle"))
    doc.add(doc.text(213, 122, str(data["total_contributions"]), "bricolage-800", 54, TANGERINE, anchor="middle"))
    doc.add(doc.text(213, 166, f"{start_d} → {end_d}", "mono-400", 12, MUTED, anchor="middle"))

    # Center: Current Streak with animated flame & progress ring
    ring_r = 58.0
    circ = 2 * math.pi * ring_r
    pct = min(1.0, c_str / 30.0)
    doc.add(f'<circle cx="640" cy="112" r="{ring_r}" stroke="{BG_MUTED}" stroke-width="7"/>')
    doc.add(
        f'<circle cx="640" cy="112" r="{ring_r}" stroke="{TANGERINE}" stroke-width="7" '
        f'stroke-dasharray="{circ * pct:.1f} {circ:.1f}" stroke-linecap="round" '
        f'transform="rotate(-90 640 112)"/>'
    )
    doc.add(
        f'<path d="M640 34c6 8 10 14 7 21-2 4-7 6-10 3-4-4-2-12 3-24z" '
        f'fill="{BUTTER}" class="flame"/>'
    )
    doc.add(doc.text(640, 126, str(c_str), "bricolage-800", 40, TEXT, anchor="middle"))
    doc.add(doc.text(640, 192, f"CURRENT STREAK · {c_s} → {c_e}", "mono-400", 11.5, SAGE, anchor="middle"))

    # Right: Longest Streak
    doc.add(doc.text(1067, 56, "LONGEST STREAK", "mono-400", 12, MUTED, anchor="middle"))
    doc.add(doc.text(1067, 122, str(b_str), "bricolage-800", 54, BUTTER, anchor="middle"))
    doc.add(doc.text(1067, 166, f"{b_s} → {b_e}", "mono-400", 12, MUTED, anchor="middle"))

    return doc.render()


# ---------------------------------------------------------------------------
# CARD 6: Contribution Tetris (1280 x 320)
# ---------------------------------------------------------------------------
def render_tetris(data: dict) -> str:
    doc = SvgDoc(1280, 320)
    doc.add(doc.text(34, 38, "CONTRIBUTION TETRIS", "bricolage-800", 22, TEXT))
    doc.add(doc.text(1246, 38, "53×7 YEARLY GRID · 16s LOOP", "mono-400", 11.5, MUTED, anchor="end"))

    doc.add_def(
        f'<linearGradient id="tet-sweep" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.45"/>'
        f'<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f"</linearGradient>"
    )

    doc.add_css("""
    @keyframes tet-drop {
      0% { transform: translateY(-90px); opacity: 0; }
      10% { transform: translateY(4px); opacity: 1; }
      14%, 82% { transform: translateY(0px); opacity: 1; }
      92% { transform: scale(1.22); opacity: 0; }
      100% { transform: translateY(-90px); opacity: 0; }
    }
    @keyframes crane-ride {
      0%, 6% { transform: translateX(0px); }
      68%, 84% { transform: translateX(1092px); }
      95%, 100% { transform: translateX(0px); }
    }
    @keyframes today-pulse {
      0%, 100% { stroke-opacity: 1; }
      50% { stroke-opacity: 0.25; }
    }
    .crane-g { animation: crane-ride 16s linear infinite; }
    .today-cell { animation: today-pulse 1.6s ease-in-out infinite; }
    """)

    gx0, gy0 = 92.0, 108.0
    cell, gap = 17.0, 4.0
    step = cell + gap  # 21px per column

    # Gantry crane rail above grid
    doc.add(f'<rect x="{gx0}" y="66" width="{53*step}" height="5" rx="2.5" fill="{BORDER}"/>')
    crane_cls = ' class="crane-g"' if not STATIC_MODE else ""
    doc.add(
        f'<g{crane_cls}>'
        f'<rect x="{gx0-8}" y="57" width="32" height="14" rx="3" fill="{BUTTER}"/>'
        f'<line x1="{gx0+8}" y1="71" x2="{gx0+8}" y2="94" stroke="{MUTED}" stroke-width="2"/>'
        f'<path d="M{gx0+2} 94h12l-3 7h-6z" fill="{TANGERINE}"/>'
        f"</g>"
    )

    # Weekday labels
    for r, lbl in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        doc.add(doc.text(44, gy0 + r * step + 13, lbl, "mono-400", 11, MUTED))

    # Month labels
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    for m_idx, m_lbl in enumerate(months):
        doc.add(doc.text(gx0 + m_idx * (53 * step / 12.0), gy0 - 12, m_lbl, "mono-400", 11, MUTED))

    # Find busiest day & today
    weeks = data["calendar"]
    max_c = max([1] + [d["count"] for w in weeks for d in w])
    busiest = (0, 0, 0, "")
    today_pos = None
    for wi, w in enumerate(weeks):
        for di, d in enumerate(w):
            if d["count"] > busiest[2]:
                busiest = (wi, di, d["count"], d["date"])
            if d["date"] and not d["future"]:
                today_pos = (wi, di)

    # Render 53x7 cells
    cells_svg = []
    for wi, w in enumerate(weeks[:53]):
        col_delay = (wi / 53.0) * 10.5
        for di, d in enumerate(w[:7]):
            if d["future"]:
                continue
            cx = gx0 + wi * step
            cy = gy0 + di * step
            col = heat_color(d["count"], max_c)
            is_today = today_pos == (wi, di)
            extra = f' stroke="{TEXT}" stroke-width="1.8" class="today-cell"' if is_today else ""
            if STATIC_MODE:
                cells_svg.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="3.5" fill="{col}"{extra}/>')
            else:
                delay = col_delay + di * 0.04
                cells_svg.append(
                    f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="3.5" fill="{col}"{extra} '
                    f'style="animation:tet-drop 16s {delay:.2f}s ease-out infinite"/>'
                )
    doc.add("<g>" + "".join(cells_svg) + "</g>")

    # Busiest day highlight + non-overlapping bottom-left badge
    bx = gx0 + busiest[0] * step
    by = gy0 + busiest[1] * step
    doc.add(f'<rect x="{bx-1:.1f}" y="{by-1:.1f}" width="{cell+2}" height="{cell+2}" rx="4" stroke="{BUTTER}" stroke-width="1.6"/>')
    tip = f"Busiest day: {busiest[2]} contributions ({busiest[3]})"
    tw = measure_text(tip, "mono-400", 11) + 18
    doc.add(f'<rect x="{gx0:.1f}" y="274" width="{tw:.1f}" height="22" rx="6" fill="{BG_ELEVATED}" stroke="{BORDER}"/>')
    doc.add(doc.text(gx0 + 9, 289, tip, "mono-400", 11, BUTTER))

    # Less-to-More legend
    lx = 1045.0
    doc.add(doc.text(lx - 10, 290, "Less", "mono-400", 11, MUTED, anchor="end"))
    for idx, hc in enumerate(HEAT_SCALE):
        doc.add(f'<rect x="{lx + idx * 21}" y="278" width="15" height="15" rx="3" fill="{hc}"/>')
    doc.add(doc.text(lx + len(HEAT_SCALE) * 21 + 8, 290, "More", "mono-400", 11, MUTED))

    return doc.render()


# ---------------------------------------------------------------------------
# CARD 7: Contribution Activity — 3D Extruded Ribbon (1280 x 300)
# ---------------------------------------------------------------------------
def render_activity(data: dict) -> str:
    doc = SvgDoc(1280, 300)
    doc.add(doc.text(34, 38, "CONTRIBUTION ACTIVITY · LAST 60 DAYS", "bricolage-800", 22, TEXT))

    doc.add_def(
        f'<linearGradient id="rib-front" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{TANGERINE}" stop-opacity="0.92"/>'
        f'<stop offset="100%" stop-color="{BG_CARD}" stop-opacity="0.25"/>'
        f"</linearGradient>"
    )

    flat = [d for w in data["calendar"] for d in w if d["date"] and not d["future"]][-60:]
    if not flat:
        flat = [{"date": "", "count": i % 7} for i in range(60)]
    max_c = max([1] + [d["count"] for d in flat])

    # Isometric floor grid
    x0, y0 = 60.0, 248.0
    w_span = 1140.0
    dx, dy = 24.0, -16.0
    for g in range(5):
        gy = y0 - g * 35.0
        doc.add(f'<line x1="{x0}" y1="{gy}" x2="{x0+w_span}" y2="{gy}" stroke="{BORDER}" stroke-width="0.9"/>')

    pts = []
    peak_i = 0
    for i, d in enumerate(flat):
        px = x0 + (i / max(1, len(flat) - 1)) * w_span
        py = y0 - (d["count"] / max_c) * 140.0
        pts.append((px, py, d["count"]))
        if d["count"] >= pts[peak_i][2]:
            peak_i = i

    # Front face polygon
    front_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in pts) + f" {pts[-1][0]:.1f},{y0} {pts[0][0]:.1f},{y0}"
    doc.add(f'<polygon points="{front_pts}" fill="url(#rib-front)"/>')

    # Roof quads shaded butter to tangerine by height
    for i in range(len(pts) - 1):
        x1, y1, c1 = pts[i]
        x2, y2, c2 = pts[i + 1]
        col = BUTTER if (c1 + c2) / (2 * max_c) > 0.5 else TANGERINE
        quad = f"{x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f} {x2+dx:.1f},{y2+dy:.1f} {x1+dx:.1f},{y1+dy:.1f}"
        doc.add(f'<polygon points="{quad}" fill="{col}" stroke="{BG_CARD}" stroke-width="0.6"/>')

    # Ridge path + dot riding ridge via animateMotion
    ridge_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y, _ in pts)
    doc.add(f'<path d="{ridge_d}" stroke="{TEXT}" stroke-width="2" fill="none"/>')
    if not STATIC_MODE:
        doc.add(
            f'<circle r="6" fill="{BUTTER}" stroke="{BG_CARD}" stroke-width="2">'
            f'<animateMotion path="{ridge_d}" dur="8s" repeatCount="indefinite"/>'
            f"</circle>"
        )

    # Peak tag
    px_p, py_p, pk_v = pts[peak_i]
    doc.add(f'<circle cx="{px_p:.1f}" cy="{py_p:.1f}" r="5" fill="{TEXT}"/>')
    tag = f"Peak: {pk_v} commits"
    tw = measure_text(tag, "mono-400", 11) + 18
    tx = min(1220 - tw, max(60, px_p - tw / 2))
    doc.add(f'<rect x="{tx:.1f}" y="{max(52, py_p-34):.1f}" width="{tw:.1f}" height="22" rx="6" fill="{BUTTER}"/>')
    doc.add(doc.text(tx + 9, max(52, py_p - 34) + 15, tag, "mono-400", 11, BG_CARD))

    return doc.render()


# ---------------------------------------------------------------------------
# CARD 8: Trophy Cabinet — 7 Auto-Ranked 3D Metal Trophies (1280 x 280)
# ---------------------------------------------------------------------------
def trophy_tier(val: float, gold: float, silver: float) -> tuple[str, str, str, float]:
    if val >= gold:
        return "GOLD", "#FFE27A", "#B87A14", 1.0
    if val >= silver:
        return "SILVER", "#F0F2F5", "#8B939E", min(1.0, val / gold)
    return "BRONZE", "#F2A87E", "#8F4A24", min(1.0, val / silver)


def render_trophies(data: dict) -> str:
    doc = SvgDoc(1280, 280)
    doc.add(doc.text(34, 38, "TROPHY CABINET", "bricolage-800", 22, TEXT))
    doc.add(doc.text(1246, 38, "7 AUTO-RANKED MILESTONES", "mono-400", 11.5, MUTED, anchor="end"))

    doc.add_css("""
    @keyframes tr-float {
      0%, 100% { transform: translateY(0px); }
      50% { transform: translateY(-6px); }
    }
    .tr-float { animation: tr-float 3.6s ease-in-out infinite; }
    """)

    specs = [
        ("COMMITS", data["commits"], 500, 150),
        ("STARS", data["stars"], 50, 10),
        ("PRs", data["prs"], 50, 15),
        ("REPOS", data["repos"], 30, 10),
        ("FOLLOWERS", data["followers"], 50, 10),
        ("ISSUES", data["issues"], 30, 10),
        ("YEARS", data["years"], 3.0, 1.0),
    ]

    for i, (lbl, val, g_th, s_th) in enumerate(specs):
        tier, c_hi, c_lo, prog = trophy_tier(val, g_th, s_th)
        gid = f"tr-grad-{i}"
        doc.add_def(
            f'<linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0%" stop-color="{c_lo}"/>'
            f'<stop offset="35%" stop-color="{c_hi}"/>'
            f'<stop offset="65%" stop-color="{c_lo}"/>'
            f'<stop offset="100%" stop-color="{c_hi}"/>'
            f"</linearGradient>"
        )

        cx = 104.0 + i * 178.0
        # Spotlight cone
        doc.add(f'<polygon points="{cx-16},54 {cx+16},54 {cx+46},206 {cx-46},206" fill="{c_hi}" opacity="0.06"/>')
        # 3D Pedestal
        doc.add(f'<rect x="{cx-36}" y="202" width="72" height="14" rx="4" fill="{BG_ELEVATED}" stroke="{BORDER}"/>')

        f_style = f' style="animation-delay:{i*0.25:.2f}s"' if not STATIC_MODE else ""
        doc.add(f'<g class="tr-float"{f_style}>')
        # Cup + handles + stem + base
        doc.add(
            f'<path d="M{cx-26} 94h52l-7 42c-2 12-10 18-19 18s-17-6-19-18z" fill="url(#{gid})"/>'
            f'<path d="M{cx-26} 102c-12 0-12 22 0 22M{cx+26} 102c12 0 12 22 0 22" '
            f'stroke="{c_hi}" stroke-width="3" fill="none"/>'
            f'<rect x="{cx-5}" y="154" width="10" height="24" fill="{c_lo}"/>'
            f'<rect x="{cx-18}" y="178" width="36" height="9" rx="3" fill="url(#{gid})"/>'
        )
        doc.add(doc.text(cx, 126, tier[0], "bricolage-800", 20, BG_CARD, anchor="middle"))
        doc.add("</g>")

        doc.add(doc.text(cx, 234, f"{lbl} · {val}", "mono-400", 11, TEXT, anchor="middle"))
        doc.add(f'<rect x="{cx-42}" y="244" width="84" height="5" rx="2.5" fill="{BG_MUTED}"/>')
        doc.add(f'<rect x="{cx-42}" y="244" width="{84*prog:.1f}" height="5" rx="2.5" fill="{c_hi}"/>')

    return doc.render()


# ---------------------------------------------------------------------------
# CARD 9: GitHub Achievements — Hexagon Badges (1280 x 240)
# ---------------------------------------------------------------------------
def render_achievements(data: dict) -> str:
    doc = SvgDoc(1280, 240)
    is_sample = any(a.get("sample") for a in data["achievements"])
    doc.add(doc.text(34, 38, "GITHUB ACHIEVEMENTS", "bricolage-800", 22, TEXT))
    doc.add(
        doc.text(
            1246,
            38,
            "SAMPLE BADGES (UNLOCKS ON GITHUB)" if is_sample else "SCRAPED FROM PROFILE",
            "mono-400",
            11.5,
            MUTED,
            anchor="end",
        )
    )

    doc.add_css("""
    @keyframes hex-flip {
      0%, 78%, 100% { transform: scaleX(1); }
      89% { transform: scaleX(0.1); }
    }
    .hex-b { animation: hex-flip 7s ease-in-out infinite; }
    """)

    colors = [TANGERINE, BUTTER, SAGE, BLUSH, TANGERINE, BUTTER]
    achs = data["achievements"][:6]
    spacing = 200.0
    start_x = 640.0 - ((len(achs) - 1) * spacing) / 2.0
    for i, ach in enumerate(achs):
        cx = start_x + i * spacing
        cy = 130.0
        col = colors[i % len(colors)]
        pts = " ".join(
            f"{cx + 52 * math.cos(math.radians(60 * k - 30)):.1f},{cy + 52 * math.sin(math.radians(60 * k - 30)):.1f}"
            for k in range(6)
        )
        style = f' style="transform-origin:{cx}px {cy}px;animation-delay:{i*0.6:.1f}s"' if not STATIC_MODE else ""
        doc.add(f'<g class="hex-b"{style}>')
        doc.add(f'<polygon points="{pts}" fill="{BG_ELEVATED}" stroke="{col}" stroke-width="2.5"/>')
        # Original drawn glyph inside hex
        doc.add(
            f'<path d="M{cx-16} {cy+6}l10-16 8 10 8-14 10 20z" fill="{col}" opacity="0.9"/>'
            f'<circle cx="{cx}" cy="{cy-20}" r="4.5" fill="{TEXT}"/>'
        )
        if ach.get("tier"):
            doc.add(f'<rect x="{cx+20}" y="{cy+22}" width="28" height="18" rx="9" fill="{col}"/>')
            doc.add(doc.text(cx + 34, cy + 35, ach["tier"], "mono-400", 11, BG_CARD, anchor="middle"))
        doc.add("</g>")
        doc.add(doc.text(cx, 206, ach["name"], "bricolage-700", 13.5, TEXT, anchor="middle"))

    return doc.render()


# ---------------------------------------------------------------------------
# CARD 10: Competitive Programming — 4 Solid-Colour Cards (1280 x 230)
# ---------------------------------------------------------------------------
def render_cp() -> str:
    doc = SvgDoc(1280, 230)
    doc.add(doc.text(34, 36, "COMPETITIVE PROGRAMMING", "bricolage-800", 20, TEXT))
    doc.add(doc.text(1246, 36, "PLATFORMS & TARGETS", "mono-400", 11.5, MUTED, anchor="end"))

    doc.add_css("""
    @keyframes cp-float { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-4px); } }
    .cp-c { animation: cp-float 4.2s ease-in-out infinite; }
    """)

    for i, cp in enumerate(PROFILE["cp_platforms"]):
        x = 34.0 + i * 308.0
        y = 56.0
        w, h = 288.0, 148.0
        st = f' style="animation-delay:{i*0.3:.1f}s"' if not STATIC_MODE else ""
        doc.add(f'<g class="cp-c"{st}>')
        doc.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{cp["color"]}"/>')
        # Big faded logo watermark
        doc.add(icon_svg(cp["slug"], x + w - 96, y + 24, 84, fill=BG_CARD, opacity=0.14))
        doc.add(doc.text(x + 20, y + 36, cp["name"], "bricolage-800", 20, BG_CARD))
        doc.add(doc.text(x + 20, y + 58, cp["handle"], "mono-400", 12, BG_CARD))
        doc.add(doc.text(x + 20, y + 96, cp["metric"], "bricolage-700", 22, BG_CARD))
        doc.add(doc.text(x + 20, y + 116, cp["sub"], "mono-400", 11, BG_CARD))
        doc.add(f'<rect x="{x+20}" y="{y+128}" width="{w-40}" height="6" rx="3" fill="{BG_CARD}" opacity="0.2"/>')
        doc.add(f'<rect x="{x+20}" y="{y+128}" width="{(w-40)*cp["progress"]:.1f}" height="6" rx="3" fill="{BG_CARD}"/>')
        doc.add("</g>")

    return doc.render()


# ---------------------------------------------------------------------------
# CARD 11a-d: 4 Pinned-Repo Project Cards (630 x 220 each)
# ---------------------------------------------------------------------------
def render_project(proj: dict) -> str:
    doc = SvgDoc(630, 220, bg=proj["color"])
    # Subtle watermark icon
    doc.add(icon_svg(proj["tech"][0], 505, 118, 92, fill=BG_CARD, opacity=0.10))

    # Repo name + Public chip
    doc.add(doc.text(28, 44, proj["title"], "bricolage-800", 24, BG_CARD))
    pub_x = 28 + measure_text(proj["title"], "bricolage-800", 24) + 14
    doc.add(f'<rect x="{pub_x:.1f}" y="25" width="66" height="22" rx="11" fill="{BG_CARD}" opacity="0.16"/>')
    doc.add(doc.text(pub_x + 33, 40, "Public", "mono-400", 11, BG_CARD, anchor="middle"))

    doc.add(doc.text(28, 66, f"Erormaker/{proj['name']}", "mono-400", 12, BG_CARD))

    # Two-line description
    doc.add(doc.text(28, 106, proj["desc_1"], "bricolage-500", 15, BG_CARD))
    doc.add(doc.text(28, 128, proj["desc_2"], "bricolage-500", 15, BG_CARD))

    # Language pill + tech-logo chips
    lw = measure_text(proj["lang"], "mono-400", 12) + 34
    doc.add(f'<rect x="28" y="164" width="{lw:.1f}" height="30" rx="15" fill="{BG_CARD}"/>')
    doc.add(f'<circle cx="44" cy="179" r="5" fill="{proj["color"]}"/>')
    doc.add(doc.text(56, 183, proj["lang"], "mono-400", 12, TEXT))

    cx = 28 + lw + 12
    for slug in proj["tech"]:
        doc.add(f'<rect x="{cx:.1f}" y="164" width="32" height="30" rx="10" fill="{BG_CARD}" opacity="0.18"/>')
        doc.add(icon_svg(slug, cx + 7, 170, 18, fill=BG_CARD))
        cx += 40

    return doc.render()


# ---------------------------------------------------------------------------
# CARD 12a-g: 7 Link Buttons (170 x 72 each)
# ---------------------------------------------------------------------------
def render_link_button(link: dict) -> str:
    doc = SvgDoc(170, 72)
    doc.add_css("""
    @keyframes u-glow { 0%, 100% { opacity: 0.45; } 50% { opacity: 1; } }
    .u-glow { animation: u-glow 2.8s ease-in-out infinite; }
    """)
    doc.add(icon_svg(link["slug"], 18, 22, 24, fill=link["color"]))
    doc.add(doc.text(52, 40, link["label"], "bricolage-700", 16, TEXT))
    doc.add(
        f'<rect x="18" y="57" width="134" height="3.5" rx="1.75" fill="{link["color"]}" class="u-glow"/>'
    )
    return doc.render()


# ---------------------------------------------------------------------------
# CARD 13: Monospace Footer (1280 x 64)
# ---------------------------------------------------------------------------
def render_footer() -> str:
    doc = SvgDoc(1280, 64)
    msg = "Thanks for stopping by — let's build something that scales."
    tw = measure_text(msg, "mono-400", 16)
    sx = 640.0 - tw / 2.0

    doc.add_css("""
    @keyframes ft-cur { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }
    .ft-cur { animation: ft-cur 1s steps(1) infinite; }
    """)
    doc.add(doc.text(sx, 38, msg, "mono-400", 16, TEXT))
    doc.add(f'<rect x="{sx + tw + 6:.1f}" y="22" width="10" height="19" rx="2" fill="{TANGERINE}" class="ft-cur"/>')
    return doc.render()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    data = fetch_github_data(PROFILE["username"])

    outputs = {
        "01-header.svg": render_header(data),
        "02-about.svg": render_about(data),
        "03-tech-stack.svg": render_tech_stack(),
        "04a-stats.svg": render_stats(data),
        "04b-languages.svg": render_languages(data),
        "05-streak.svg": render_streak(data),
        "06-tetris.svg": render_tetris(data),
        "07-activity.svg": render_activity(data),
        "08-trophies.svg": render_trophies(data),
        "09-achievements.svg": render_achievements(data),
        "10-cp.svg": render_cp(),
        "13-footer.svg": render_footer(),
    }

    for i, proj in enumerate(PROFILE["projects"], start=1):
        outputs[f"11{chr(96 + i)}-project-{i}.svg"] = render_project(proj)

    for i, link in enumerate(PROFILE["links"], start=1):
        outputs[f"12{chr(96 + i)}-link-{i}.svg"] = render_link_button(link)

    for fname, svg in outputs.items():
        (CARDS_DIR / fname).write_text(svg, encoding="utf-8")

    mode_lbl = "STATIC=1" if STATIC_MODE else "ANIMATED"
    src_lbl = "SAMPLE FALLBACK" if data["is_sample"] else "GITHUB GRAPHQL"
    print(f"Rendered {len(outputs)} cards into {CARDS_DIR} [{mode_lbl}, {src_lbl}]")


if __name__ == "__main__":
    main()
