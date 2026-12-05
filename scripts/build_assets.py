"""Draws every image of the profile README (banner, buttons, cards, stack, stats).

No third-party services: plain Python, standard library only.
Run:  python scripts/build_assets.py                    -> writes assets/*.svg
      GITHUB_TOKEN=... python scripts/build_assets.py   (stats from the GitHub API)
The GitHub Action in .github/workflows/assets.yml runs this once a day.
"""
import json
import os
import urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
USER = "Kapejkooo"
SITE = "kapejkostudio.de"

# ---------------------------------------------------------------- colours
# Same palette as kapejkostudio.de: black, warm gold, violet, green.
LIGHT = dict(bg="#fbf8f2", card="#fffdf8", card2="#f3ecdf", line="#e3d7c3", text="#17140f",
             muted="#5e564a", accent="#9a6b22", accent2="#5b47d6", green="#1f8a5a",
             chip="#f3e6cf", onChip="#17140f")
DARK = dict(bg="#000000", card="#0b0b0f", card2="#15151c", line="#26262f", text="#f4f2ee",
            muted="#b5b1a9", accent="#e0b573", accent2="#8f7bff", green="#5fd39a",
            chip="#1c1c25", onChip="#f4f2ee")


def style(extra=""):
    light = ";".join(f"--{k}:{v}" for k, v in LIGHT.items())
    dark = ";".join(f"--{k}:{v}" for k, v in DARK.items())
    return (f"<style>svg{{{light}}}@media (prefers-color-scheme:dark){{svg{{{dark}}}}}"
            "text{font-family:'Segoe UI',Inter,Helvetica,Arial,sans-serif}"
            ".mono{font-family:'JetBrains Mono',Consolas,'Courier New',monospace}"
            f"{extra}</style>")


def svg(w, h, body, title, desc="", extra_css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-labelledby="t d"><title id="t">{escape(title)}</title>'
            f'<desc id="d">{escape(desc or title)}</desc>{style(extra_css)}{body}</svg>')


def frame(w, h, r=22):
    return (f'<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="{r}" '
            'style="fill:var(--card);stroke:var(--line);stroke-width:1.5"/>')


def write(name, content):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(content, encoding="utf-8")
    print("wrote", name)


# ---------------------------------------------------------------- banner
def banner():
    w, h = 1200, 400
    # pixel "studio" mark on the right: squares that pulse one after another
    pattern = ["0011111100", "0111111110", "1100110011", "1100110011", "1111111111",
               "1111111111", "1101111011", "1110000111", "0111111110", "0011111100"]
    grid = []
    for y, row in enumerate(pattern):
        for x, c in enumerate(row):
            if c == "1":
                grid.append(f'<rect class="px" x="{860 + x*26}" y="{70 + y*26}" width="22" height="22" rx="4" '
                            f'style="animation-delay:{(x + y) * 0.12:.2f}s"/>')
    body = (frame(w, h, 26)
            + '<text x="70" y="120" style="fill:var(--accent);font-size:22px;font-weight:600;letter-spacing:4px">KAPEJKO STUDIO · HAMBURG</text>'
            + '<text x="66" y="200" style="fill:var(--text);font-size:66px;font-weight:800">Hi, I’m Kacper.</text>'
            + '<text x="70" y="255" style="fill:var(--muted);font-size:26px">Software engineer – Python, full-stack web, automation.</text>'
            + '<text x="70" y="292" style="fill:var(--muted);font-size:26px">In my free time I build games in Godot 4 and Unity.</text>'
            + f'<text x="70" y="345" class="mono" style="fill:var(--accent2);font-size:20px">→ {SITE}</text>'
            + "".join(grid))
    css = (".px{fill:var(--accent);opacity:.35;animation:pulse 3.2s ease-in-out infinite}"
           "@keyframes pulse{0%,100%{opacity:.25}50%{opacity:1}}"
           "@media (prefers-reduced-motion:reduce){.px{animation:none;opacity:.8}}")
    write("banner.svg", svg(w, h, body, "Hi, I’m Kacper.",
          "Software engineer from Hamburg: Python, full-stack web and automation. "
          "Game development in Godot 4 and Unity in my free time.", css))


# ---------------------------------------------------------------- typing line
LINES = [
    "automates Windows setup for up to 300 laptops a day",
    "builds a live-map web app with a PHP API and SQLite",
    "writes a Discord trading bot with pytest and Docker",
    "tracks cars in a small CRM with a JSON API",
    "writes an ASCII roguelike in C++ with CMake",
    "builds a 3D ship game in Unity with a friend",
]


def typing():
    w, h = 1200, 64
    cw = 13.3          # width of one monospace character at 22px
    per = 4.0          # seconds per line
    total = per * len(LINES)
    parts = []
    for i, line in enumerate(LINES):
        full = len(line) * cw + 4
        # each line: hidden -> types in (1.6 s) -> stays -> hidden
        t = [0, i * per, i * per + 1.6, (i + 1) * per - 0.4, (i + 1) * per, total]
        v = [0, 0, full, full, 0, 0]
        pts = sorted(dict(zip(t, v)).items())      # merge duplicate times
        kt = ";".join(f"{a / total:.4f}" for a, _ in pts)
        vals = ";".join(f"{b:.1f}" for _, b in pts)
        parts.append(
            f'<clipPath id="c{i}"><rect x="250" y="0" width="0" height="{h}">'
            f'<animate attributeName="width" values="{vals}" keyTimes="{kt}" dur="{total:g}s" '
            f'repeatCount="indefinite"/></rect></clipPath>'
            f'<text x="250" y="40" class="mono" clip-path="url(#c{i})" '
            f'style="fill:var(--text);font-size:22px">{escape(line)}</text>')
    body = (frame(w, h, 16)
            + '<text x="28" y="40" class="mono" style="fill:var(--accent);font-size:22px">kacper@studio:~$</text>'
            + "".join(parts))
    write("typing.svg", svg(w, h, body, "What Kacper builds", "Kacper " + ", ".join(LINES) + "."))


# ---------------------------------------------------------------- buttons
ICONS = {
    "web": '<circle cx="10" cy="10" r="9"/><path d="M1 10h18M10 1c3 3 3 15 0 18M10 1c-3 3-3 15 0 18"/>',
    "code": '<path d="M6 4l-6 6 6 6M14 4l6 6-6 6"/>',
    "play": '<path d="M4 2l13 8-13 8z"/>',
    "chat": '<path d="M2 3h16v11H8l-5 4v-4H2z"/>',
    "games": '<rect x="0" y="5" width="20" height="11" rx="5"/><path d="M5 8v5M2.5 10.5h5"/>',
    "download": '<path d="M10 1v12M5 8l5 5 5-5M2 18h16"/>',
}


def button(name, label, icon, primary=False):
    w = 58 + int(len(label) * 9.4) + 24
    h = 44
    fill = "var(--accent)" if primary else "var(--card)"
    txt = "var(--bg)" if primary else "var(--text)"
    body = (f'<rect x="1.5" y="1.5" width="{w-3}" height="{h-3}" rx="12" '
            f'style="fill:{fill};stroke:var(--accent);stroke-width:1.5"/>'
            f'<g transform="translate(24 12)" style="fill:none;stroke:{txt};stroke-width:2;'
            f'stroke-linecap:round;stroke-linejoin:round">{icon}</g>'
            f'<text x="58" y="28" style="fill:{txt};font-size:16px;font-weight:600">{escape(label)}</text>')
    write(f"btn-{name}.svg", svg(w, h, body, label))


def buttons():
    button("website", SITE, ICONS["web"], primary=True)
    button("projects", "Projects", ICONS["code"])
    button("games", "Games", ICONS["games"])
    button("contact", "Contact", ICONS["chat"])
    button("github", "Source code", ICONS["code"])
    button("demo", "Live demo", ICONS["play"], primary=True)
    button("play", "Play in browser", ICONS["play"], primary=True)
    button("download", "Free download", ICONS["download"], primary=True)


# ---------------------------------------------------------------- project cards
def wrap(text, width):
    lines, cur = [], ""
    for wd in text.split():
        if cur and len(cur) + len(wd) + 1 > width:
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    return lines + ([cur] if cur else [])


def card(name, title, tag, kind, text, tech, wide):
    w = 1200 if wide else 590
    lines = wrap(text, 92 if wide else 44)
    h = 180 + (len(lines) if wide else 4) * 30   # half cards share one height so rows line up
    col = {"live": "var(--green)", "wip": "var(--accent)", "private": "var(--accent2)"}[kind]
    tag_w = int(len(tag) * 8.2) + 40
    body = frame(w, h)
    body += f'<rect x="1.5" y="1.5" width="8" height="{h-3}" rx="4" style="fill:{col}"/>'
    body += f'<text x="40" y="62" style="fill:var(--text);font-size:30px;font-weight:700">{escape(title)}</text>'
    body += (f'<rect x="40" y="80" width="{tag_w}" height="28" rx="14" style="fill:var(--chip)"/>'
             f'<circle cx="56" cy="94" r="5" style="fill:{col}"/>'
             f'<text x="68" y="99" style="fill:var(--onChip);font-size:14px;font-weight:600">{escape(tag)}</text>')
    for i, ln in enumerate(lines):
        body += f'<text x="40" y="{145 + i*30}" style="fill:var(--muted);font-size:20px">{escape(ln)}</text>'
    body += (f'<text x="40" y="{h-26}" class="mono" style="fill:var(--accent2);font-size:16px">'
             f'{escape(" · ".join(tech))}</text>')
    write(f"card-{name}.svg", svg(w, h, body, f"{title} – {tag}", text))


CARDS = [
    ("findkruszka", "FindKruszka", "live · in production", "live",
     "Real-time web app for group searches: a live map with positions, a PHP REST API, SQLite, "
     "an offline queue for weak mobile signal and an admin area.",
     ["PHP", "SQLite", "JavaScript", "REST API"], True),
    ("car-crm", "Car CRM", "live demo · open source", "live",
     "Small CRM for a car search: 10 cars and 5 dealers in a pipeline board, list and dealer view, "
     "activity log, CSV export, German and English.",
     ["PHP", "PDO SQLite", "JSON API", "JS"], False),
    ("trading-bot", "Discord Trading Bot", "open source · rebuilt 2026", "wip",
     "Verification button, role picker, regional price lists, trade log, leaderboard and Excel export "
     "for a trading community.",
     ["Python", "SQLite", "pytest", "Docker"], False),
    ("void-serpent", "Void Serpent", "play in browser", "live",
     "Snake with a twist: the void loop. The board wraps around, and the whole mechanic is short, "
     "commented code you can read.",
     ["JavaScript", "Canvas"], False),
    ("simple-anomaly", "Simple Anomaly", "play in browser · for learners", "live",
     "A tiny Carrion-like creature written for junior developers: plain classes, simple numbers, "
     "every line commented.",
     ["JavaScript", "OOP", "Canvas"], False),
    ("kdc", "KDungeonCrawler", "free download", "live",
     "ASCII roguelike in C++: 6 classes, 18 monsters with their own rules, 4 boss minigames "
     "and 38 achievements.",
     ["C++", "CMake", "GitHub Actions"], False),
    ("space-fights", "Space Fights", "free download", "live",
     "Space shooter made in Unity: fly, dodge and shoot your way through enemy ships.",
     ["Unity", "C#"], False),
    ("anomalistics", "Anomalistics · Void Loop", "private · in development", "private",
     "Sci-fi roguelike in Godot 4: you play the anomaly on a spaceship, with mutations, crew weapons, "
     "minigames and online co-op.",
     ["Godot 4", "GDScript"], False),
]


# ---------------------------------------------------------------- stack
STACK = [
    ("Languages", ["Python", "JavaScript", "TypeScript", "SQL", "PHP", "HTML/CSS", "C#", "GDScript", "C/C++", "Java"]),
    ("Data & infra", ["MySQL", "SQLite", "MongoDB", "Docker", "Azure", "Oracle VM"]),
    ("Tools & quality", ["Git/GitHub", "pytest", "Jira", "Confluence", "BluePrism RPA", "JTL ERP"]),
    ("Learning", ["Bash", "GitHub Actions", "Agile/Scrum"]),
    ("Game dev", ["Godot 4", "Unity", "Pixel art", "Claude Code"]),
]


def stack():
    w, y, body = 1200, 36, ""
    for label, items in STACK:
        body += f'<text x="40" y="{y+23}" style="fill:var(--accent);font-size:17px;font-weight:700">{escape(label)}</text>'
        x = 250
        for it in items:
            cw = int(len(it) * 9.3) + 30
            if x + cw > w - 40:
                x, y = 250, y + 44
            body += (f'<rect x="{x}" y="{y}" width="{cw}" height="34" rx="10" style="fill:var(--chip);stroke:var(--line)"/>'
                     f'<text x="{x+15}" y="{y+23}" style="fill:var(--onChip);font-size:16px">{escape(it)}</text>')
            x += cw + 10
        y += 56
    h = y + 12
    desc = ". ".join(f"{l}: {', '.join(i)}" for l, i in STACK)
    write("stack.svg", svg(w, h, frame(w, h) + body, "What I work with", desc))


# ---------------------------------------------------------------- stats
def api(path):
    req = urllib.request.Request(f"https://api.github.com{path}",
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": USER})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def stats():
    """Public repos and their languages. Offline or rate limited: the last stats.svg is kept."""
    try:
        repos = [r for r in api(f"/users/{USER}/repos?per_page=100&type=owner")
                 if not r["fork"] and r["name"] != USER]
        langs = {}
        for r in repos:
            for k, v in api(f"/repos/{USER}/{r['name']}/languages").items():
                langs[k] = langs.get(k, 0) + v
        latest = max(repos, key=lambda r: r["pushed_at"])
    except Exception as e:
        print("stats skipped:", e)
        return
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:6]
    cols = ["var(--accent)", "var(--accent2)", "var(--green)", "var(--muted)", "var(--line)", "var(--text)"]
    w, h = 1200, 230
    body = frame(w, h)
    body += f'<text x="40" y="70" style="fill:var(--text);font-size:44px;font-weight:800">{len(repos)}</text>'
    body += '<text x="40" y="98" style="fill:var(--muted);font-size:16px">public repositories</text>'
    body += f'<text x="260" y="70" style="fill:var(--text);font-size:26px;font-weight:700">{escape(latest["name"])}</text>'
    body += '<text x="260" y="98" style="fill:var(--muted);font-size:16px">most recently pushed</text>'
    x = 40
    for i, (k, v) in enumerate(top):
        bw = (w - 80) * v / total
        body += f'<rect x="{x:.1f}" y="130" width="{max(bw, 2):.1f}" height="16" style="fill:{cols[i]}"/>'
        x += bw
    lx = 40
    for i, (k, v) in enumerate(top):
        label = f"{k} {100 * v / total:.0f}%"
        body += (f'<circle cx="{lx+6}" cy="182" r="6" style="fill:{cols[i]}"/>'
                 f'<text x="{lx+18}" y="188" style="fill:var(--muted);font-size:16px">{escape(label)}</text>')
        lx += int(len(label) * 9) + 40
    desc = (f"{len(repos)} public repositories, most recently pushed: {latest['name']}. Languages: "
            + ", ".join(f"{k} {100 * v / total:.0f}%" for k, v in top))
    write("stats.svg", svg(w, h, body, "On GitHub", desc))


# ---------------------------------------------------------------- contact
def contact():
    w, h = 1200, 170
    body = (frame(w, h)
            + '<text x="40" y="70" style="fill:var(--text);font-size:34px;font-weight:800">Let’s talk.</text>'
            + '<text x="40" y="108" style="fill:var(--muted);font-size:20px">Open to software engineering roles in Hamburg or remote, and to freelance work.</text>'
            + f'<text x="40" y="140" class="mono" style="fill:var(--accent2);font-size:18px">Contact form → {SITE}</text>')
    write("contact.svg", svg(w, h, body, "Contact",
          f"Open to software engineering roles in Hamburg or remote, and to freelance work. Contact form on {SITE}."))


if __name__ == "__main__":
    banner()
    typing()
    buttons()
    for c in CARDS:
        card(*c)
    stack()
    stats()
    contact()
