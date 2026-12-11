# Build the "most used languages" bar for the profile README from stats/progress.json.
#
# Run:    python3 stats/langs.py          (Python 3 standard library only; works from any directory)
# Input:  stats/progress.json
#           {"repos": {"<md5 of owner/name>": {"langs": {"Java": 362119, "Shell": 12919, ...}, ...}, ...}}
#         "langs" = lines of code I added, per language. All repos are summed.
# Output: langs-dark.svg / langs-light.svg in the repo root (shown under "GitHub Activity").
#         Top 7 languages + "Other" in a 4-column legend; percentages show 2 decimals, anything
#         below 0.01% is shown as 0.01%. Language colors follow GitHub, text follows the dark / light theme.
#         Width 830 and fonts match the streak card above it, so it displays 1:1.
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROGRESS = os.path.join(ROOT, "stats", "progress.json")

TOP = 7
W, H = 830, 80
BAR_X, BAR_Y, BAR_H = 24, 8, 8
COLS = [44, 240, 435, 631]    # legend columns: four equal quarters of the bar width
ROWS = [44, 68]          # legend text baselines
FONT = 'font-family="&quot;Segoe UI&quot;, Ubuntu, sans-serif" font-size="13px"'
THEMES = {"dark": ("#F0F6FC", "#8B949E"), "light": ("#1F2328", "#656D76")}   # text, muted
OTHER_COLOR = "#8B949E"

# GitHub (linguist) language colors
COLORS = {
    "Java": "#b07219", "Kotlin": "#A97BFF", "Groovy": "#4298b8", "Scala": "#c22d40",
    "Python": "#3572A5", "Jupyter Notebook": "#DA5B0B", "TypeScript": "#3178c6", "JavaScript": "#f1e05a",
    "Vue": "#41b883", "Rust": "#dea584", "Go": "#00ADD8", "C": "#555555", "C++": "#f34b7d", "C#": "#178600",
    "Swift": "#F05138", "Objective-C": "#438eff", "Ruby": "#701516", "PHP": "#4F5D95", "Dart": "#00B4AB",
    "Lua": "#000080", "Shell": "#89e051", "Batchfile": "#C1F12E", "PowerShell": "#012456",
    "HTML": "#e34c26", "CSS": "#663399", "SCSS": "#c6538c", "Less": "#1d365d", "FreeMarker": "#0050b2",
    "Dockerfile": "#384d54", "Makefile": "#427819",
}


def load_items():
    with open(PROGRESS) as f:
        repos = json.load(f)["repos"]
    sizes = {}
    for entry in repos.values():
        for lang, n in entry.get("langs", {}).items():
            sizes[lang] = sizes.get(lang, 0) + n
    total = sum(sizes.values())
    if not total:
        raise SystemExit(f"no language data in {PROGRESS}")
    ranked = sorted(sizes.items(), key=lambda kv: -kv[1])
    items = [(name, n / total * 100, COLORS.get(name, OTHER_COLOR)) for name, n in ranked[:TOP]]
    rest = sum(n for _, n in ranked[TOP:])
    if rest:
        items.append(("Other", rest / total * 100, OTHER_COLOR))
    return items


def fmt(p):
    return f"{max(p, 0.01):.2f}%"


def build(items, text, muted):
    bar_w = W - 2 * BAR_X
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         # rounded bar as a clip path; it grows from 0 to full width once on load
         f'<clipPath id="bar"><rect x="{BAR_X}" y="{BAR_Y}" width="0" height="{BAR_H}" rx="{BAR_H / 2:g}">'
         f'<animate attributeName="width" from="0" to="{bar_w}" dur=".8s" fill="freeze" '
         f'calcMode="spline" keySplines=".25 .1 .25 1" keyTimes="0;1"/></rect></clipPath>',
         '<g clip-path="url(#bar)">']
    x = BAR_X
    for i, (_, p, color) in enumerate(items):
        w = bar_w - (x - BAR_X) if i == len(items) - 1 else bar_w * p / 100
        s.append(f'<rect x="{x:.2f}" y="{BAR_Y}" width="{w:.2f}" height="{BAR_H}" fill="{color}"/>')
        x += w
    s.append('</g>')
    s.append(f'<g {FONT}>')
    for i, (name, p, color) in enumerate(items):
        cx, y = COLS[i % len(COLS)], ROWS[i // len(COLS)]
        s.append(f'<circle cx="{cx + 5}" cy="{y - 4.5}" r="5" fill="{color}"/>'
                 f'<text x="{cx + 18}" y="{y}" fill="{text}">{name} <tspan fill="{muted}">{fmt(p)}</tspan></text>')
    s.append('</g></svg>')
    return "\n".join(s)


if __name__ == "__main__":
    items = load_items()
    for theme, (text, muted) in THEMES.items():
        out = os.path.join(ROOT, f"langs-{theme}.svg")
        with open(out, "w") as f:
            f.write(build(items, text, muted))
    print("  ".join(f"{name} {fmt(p)}" for name, p, _ in items))
