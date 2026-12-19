"""Post-build step for this profile: monochrome theme, no fish tank.

Run after build.py:  python scripts/mono.py
- remaps the builder's fixed colours in assets/*.svg and scripts/city.py to greys
- makes the city's buildings and language ring greyscale
- makes city.py write UTF-8 (needed on Windows)
- removes the fish tank from README.md, the workflow and the repo
Safe to run more than once.
"""
import pathlib
import re

MAP = {
    # backgrounds (navy -> charcoal)
    "#161c4e": "#1f1f24", "#0b1030": "#111114", "#060a16": "#08080a",
    "#1a1f48": "#1c1c21", "#0a0b1f": "#0d0d10", "#03030a": "#050506",
    # glow blobs and secondary accents
    "#3de0ff": "#cfd2d8", "#8b6cff": "#7c7f88", "#ff7a45": "#a8abb3", "#1aa6c4": "#55585f",
    # tinted text
    "#c9cde6": "#cfcfd4", "#9aa0c4": "#9a9aa2", "#a9adc6": "#ababb2", "#6d7190": "#707078",
    "#5b6078": "#5e5e66", "#8b949e": "#5e5e66",
    # link, status and language colours
    "#ff5c8a": "#e8e8ef", "#ff4444": "#e8e8ef", "#4ea3ff": "#e8e8ef", "#3ddc84": "#e8e8ef",
    "#3572a5": "#bfbfc6", "#d7ff3c": "#e8e8ef",
}

CITY_PATCHES = [
    ('col = f"hsl({hue:.0f},72%,', 'col = f"hsl({hue:.0f},0%,'),
    ('hsl({hue:.0f},100%,{min(lt + 38, 92)}%)', 'hsl({hue:.0f},0%,{min(lt + 38, 92)}%)'),
    ('parts = [(nm, v[0], v[1]) for nm, v in top]',
     'parts = [(nm, v[0], ["#f2f2f5", "#c4c4cb", "#9a9aa2", "#76767e", "#55555c"][i]) for i, (nm, v) in enumerate(top)]'),
    ('with open(out, "w") as f:', 'with open(out, "w", encoding="utf-8") as f:'),
]

root = pathlib.Path(__file__).resolve().parent.parent


def edit(path, fn):
    if path.exists():
        t = path.read_text(encoding="utf-8")
        n = fn(t)
        if n != t:
            path.write_text(n, encoding="utf-8")


pat = re.compile("|".join(MAP), re.I)
recolor = lambda t: pat.sub(lambda m: MAP[m.group(0).lower()], t)
for f in (root / "assets").glob("*.svg"):
    edit(f, recolor)


def city(t):
    for old, new in CITY_PATCHES:
        t = t.replace(old, new)
    return recolor(t)


edit(root / "scripts/city.py", city)

# no fish tank
edit(root / "README.md", lambda t: re.sub(r'\n*<p align="center">\s*<img src="profile/fish\.svg"[^>]*>\s*</p>', "", t))
edit(root / ".github/workflows/profile.yml", lambda t: re.sub(
    r"\n      - name: Fish tank on the contribution graph\n.*?GITHUB_TOKEN: \$\{\{ secrets\.GITHUB_TOKEN \}\}\n", "", t, flags=re.S
).replace("city and fish", "city"))
for f in ("scripts/fish.py", "profile/fish.svg"):
    (root / f).unlink(missing_ok=True)

print("post-build done: monochrome, no fish")


# skills from profile.json as grey pills under the tool icons
def skills_row(t):
    import json
    skills = json.loads((root / "profile.json").read_text(encoding="utf-8")).get("skills", [])
    if not skills or 'id="skills"' in t:
        return t
    H = float(re.search(r'height="([\d.]+)"', t).group(1))
    rows, row, w = [], [], 0
    for s in skills:
        cw = len(s) * 9.2 + 40
        if row and w + cw + 12 > 1120:
            rows.append((row, w)); row, w = [], 0
        row.append((s, cw)); w += cw + (12 if len(row) > 1 else 0)
    rows.append((row, w))
    y0 = H - 25
    out = []
    for i, (row, w) in enumerate(rows):
        x, y = (1200 - w) / 2, y0 + i * 54
        for s, cw in row:
            out.append(f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="40" rx="20" fill="#ffffff" fill-opacity=".04" stroke="#ffffff" stroke-opacity=".22"/>'
                       f'<text x="{x + cw / 2:.1f}" y="{y + 26}" class="in" font-size="16" fill="#cfcfd4" text-anchor="middle">{s}</text>')
            x += cw + 12
    NH = y0 + len(rows) * 54 + 20
    t = t.replace(f'height="{H}"', f'height="{NH}"').replace(f'viewBox="0 0 1200 {H}"', f'viewBox="0 0 1200 {NH}"')
    t = t.replace(f'height="{H - 1.5}"', f'height="{NH - 1.5}"')
    t = t.replace('aria-label="Tools I use:', 'aria-label="Skills: ' + ", ".join(skills) + '. Tools I use:')
    return t.replace("</g><rect x=\".75\"", f'<g id="skills">{"".join(out)}</g></g><rect x=".75"', 1)


edit(root / "assets/tools.svg", skills_row)
