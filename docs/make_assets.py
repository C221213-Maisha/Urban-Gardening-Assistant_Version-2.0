# Rebuilds the README artwork in docs/assets. Run with: python docs/make_assets.py
# Plain SVG with CSS keyframes, which GitHub renders inside <img>. No packages needed.
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
os.makedirs(os.path.join(OUT, "icons"), exist_ok=True)

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
SERIF = "Georgia,'Times New Roman',serif"


def save(name, text):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


# The same mark as templates/partials/logo.html: a roof over a seedling.
MARK = ('<rect width="40" height="40" rx="10" fill="#123d2c"/>'
        '<path d="M8 21.5 L20 11.5 L32 21.5" stroke="#f2c14e" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
        '<path d="M20 31 V22.5" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>'
        '<g class="leaf"><path d="M20 25.2 C20 21.6 23.2 19.4 27 19.8 C27.1 23.3 24 25.7 20 25.2 Z" fill="#9fd3a7"/>'
        '<path d="M20 27.4 C20 23.9 16.9 21.8 13.2 22.2 C13.1 25.6 16.1 27.9 20 27.4 Z" fill="#9fd3a7"/></g>'
        '<path d="M11.5 31 H28.5" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>')

# ---------- Logo header ----------
for name, ink, sub in [("light", "#123d2c", "#4b5a50"), ("dark", "#EEF4EF", "#A7B8AC")]:
    save(f"logo-{name}.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="700" height="120" viewBox="0 0 700 120" role="img" aria-label="Urban Gardening Assistant">
<style>
  .w{{font:700 38px {SERIF};letter-spacing:-1px;fill:{ink}}}
  .s{{font:500 16px {SANS};fill:{sub}}}
  .leaf{{animation:sway 4s ease-in-out infinite;transform-origin:20px 27px}}
  @keyframes sway{{0%,100%{{transform:rotate(0)}}50%{{transform:rotate(-5deg)}}}}
  @media (prefers-reduced-motion:reduce){{.leaf{{animation:none}}}}
</style>
<g transform="translate(16 16) scale(2.2)">{MARK}</g>
<text class="w" x="118" y="62">Urban Gardening Assistant</text>
<text class="s" x="120" y="92">Grow more food in the space you already have.</text>
</svg>''')

# ---------- Animated demo: the planner making a plan ----------
P = {
    "light": dict(bg="#F5F1EA", card="#FFFFFF", line="#D8D1C4", ink="#18211C", ink2="#4B5A50", ink3="#8A968D",
                  pri="#2E6B45", prisoft="#E4ECDF", butter="#F2C14E", buttersoft="#FBF0D2", shadow="rgba(24,33,28,.10)", btn="#123d2c", btnink="#FFFFFF"),
    "dark": dict(bg="#0E1A14", card="#15241C", line="#26392E", ink="#E8EFE9", ink2="#A7B8AC", ink3="#6E8475",
                 pri="#7CC99A", prisoft="#1D3326", butter="#F2C14E", buttersoft="#3A3220", shadow="rgba(0,0,0,.45)", btn="#7CC99A", btnink="#0E1A14"),
}
CROPS = [("Lemon", "15 m²  ·  $25  ·  low water", "50 kg"),
         ("Spinach, 3 beds", "9 m²  ·  $60  ·  high water", "45 kg"),
         ("Radish, 3 beds", "6 m²  ·  $45  ·  low water", "30 kg")]
T = 9  # loop seconds


def pct(sec):
    return f"{sec / T * 100:.2f}%"


def show(start, end=8.3):
    return (f"0%,{pct(start - 0.01)}{{opacity:0;transform:translateY(8px)}}{pct(start + 0.35)},{pct(end)}{{opacity:1;transform:none}}"
            f"{pct(end + 0.4)},100%{{opacity:0;transform:none}}")


def step(a, b):
    return f"0%,{pct(a - 0.01)}{{opacity:0}}{pct(a)},{pct(b)}{{opacity:1}}{pct(b + 0.01)},100%{{opacity:0}}"


for name, c in P.items():
    W, H = 880, 420
    fields = [("Space you can plant", "30", "m²"), ("Budget", "150", "$"), ("People at home", "4", "")]
    left = []
    for i, (label, value, unit) in enumerate(fields):
        y = 88 + i * 66
        left.append(f'<text class="lbl" x="40" y="{y}">{label}</text>'
                    f'<rect x="40" y="{y + 10}" width="250" height="36" rx="8" fill="{c["card"]}" stroke="{c["line"]}"/>'
                    f'<text class="val" x="54" y="{y + 33}">{value}</text>'
                    + (f'<text class="unit" x="276" y="{y + 33}" text-anchor="end">{unit}</text>' if unit else ""))
    seasons = [("Winter", True), ("Summer", False), ("All year", False)]
    sx = 40
    for s, on in seasons:
        w = 78
        fill, stroke, ink = (c["btn"], c["btn"], c["btnink"]) if on else (c["card"], c["line"], c["ink"])
        left.append(f'<rect x="{sx}" y="298" width="{w:.0f}" height="32" rx="8" fill="{fill}" stroke="{stroke}"/>'
                    f'<text class="seg" x="{sx + w / 2:.0f}" y="319" text-anchor="middle" fill="{ink}">{s}</text>')
        sx += w + 8
    left.append(f'<text class="lbl" x="40" y="288">Season</text>')
    left.append(f'<g class="press"><rect x="40" y="348" width="250" height="40" rx="20" fill="{c["btn"]}"/>'
                f'<text class="btn" x="165" y="373" text-anchor="middle">Make my plan</text></g>')

    items = []
    for k, (crop, detail, kg) in enumerate(CROPS):
        y = 128 + k * 62
        items.append(f'''<g class="it" style="animation-name:it{k}">
  <rect x="340" y="{y}" width="500" height="52" rx="10" fill="{c["card"]}" stroke="{c["line"]}"/>
  <text class="crop" x="360" y="{y + 22}">{crop}</text>
  <text class="dt" x="360" y="{y + 40}">{detail}</text>
  <rect x="768" y="{y + 14}" width="56" height="24" rx="12" fill="{c["prisoft"]}"/>
  <text class="kg" x="796" y="{y + 31}" text-anchor="middle">{kg}</text>
</g>''')

    days = [(0, 2.6, 3.1), (26, 3.1, 3.35), (52, 3.35, 3.6), (78, 3.6, 8.7)]
    nums = "".join(f'<text class="big n" style="animation-name:n{v}" x="364" y="352">{v} days</text>' for v, a, b in days)
    kf_nums = " ".join(f"@keyframes n{v}{{{step(a, b)}}}" for v, a, b in days)

    save(f"demo-{name}.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="The crop planner turning 30 square metres, 150 dollars and a winter season into a plan of lemon, spinach and radish that feeds four people for 78 days">
<style>
  text{{font-family:{SANS}}}
  .lbl{{font-size:13px;font-weight:600;fill:{c["ink"]}}}
  .val{{font-size:14px;fill:{c["ink"]}}}
  .unit{{font-size:13px;font-weight:600;fill:{c["ink2"]}}}
  .seg{{font-size:13px;font-weight:600}}
  .btn{{font-size:14px;font-weight:700;fill:{c["btnink"]}}}
  .hd{{font:700 22px {SERIF};fill:{c["ink"]}}}
  .crop{{font:700 15px {SERIF};fill:{c["ink"]}}}
  .dt{{font-size:12px;fill:{c["ink2"]}}}
  .kg{{font-size:12px;font-weight:700;fill:{c["pri"]}}}
  .proof{{font-size:12.5px;font-weight:700;fill:{c["pri"]}}}
  .big{{font:700 26px {SERIF};fill:{c["ink"]}}}
  .sub{{font-size:12.5px;fill:{c["ink2"]}}}
  .chip{{font-size:12px;font-weight:600;fill:{c["ink2"]}}}
  .it,.pf,.dy,.n,.wait{{opacity:0;animation-duration:{T}s;animation-iteration-count:infinite}}
  .it,.pf,.dy{{animation-timing-function:cubic-bezier(.2,.7,.2,1)}}
  .n{{animation-timing-function:steps(1,end)}}
  .press{{animation:press {T}s ease infinite;transform-origin:165px 370px}}
  .bar{{animation:bar {T}s cubic-bezier(.2,.7,.2,1) infinite;transform-origin:364px 0}}
  @keyframes press{{0%,{pct(0.8)}{{transform:none}}{pct(0.95)}{{transform:scale(.96)}}{pct(1.15)},100%{{transform:none}}}}
  @keyframes it0{{{show(1.3)}}} @keyframes it1{{{show(1.7)}}} @keyframes it2{{{show(2.1)}}}
  @keyframes pf{{{show(1.0)}}} @keyframes dy{{{show(2.5)}}}
  @keyframes wait{{0%,{pct(1.0)}{{opacity:1}}{pct(1.2)},{pct(8.7)}{{opacity:0}}100%{{opacity:1}}}}
  @keyframes bar{{0%,{pct(2.6)}{{transform:scaleX(0)}}{pct(3.6)},{pct(8.3)}{{transform:scaleX(1)}}{pct(8.7)},100%{{transform:scaleX(0)}}}}
  {kf_nums}
  @media (prefers-reduced-motion:reduce){{.it,.pf,.dy,.n78{{opacity:1!important;animation:none!important}}.n0,.n26,.n52,.wait{{display:none}}.bar,.press{{animation:none}}}}
</style>
<defs><filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="{c["shadow"]}"/></filter></defs>
<rect width="{W}" height="{H}" rx="18" fill="{c["bg"]}"/>
<g filter="url(#sh)"><rect x="12" y="12" width="{W - 24}" height="{H - 24}" rx="14" fill="{c["card"]}" stroke="{c["line"]}"/></g>
<rect x="24" y="24" width="282" height="{H - 48}" rx="10" fill="{c["bg"]}"/>
<text class="hd" x="40" y="56" style="font-size:18px">Plan a season</text>
{chr(10).join(left)}
<text class="hd" x="340" y="60">Your winter plan</text>
<rect x="720" y="40" width="120" height="26" rx="13" fill="{c["prisoft"]}"/><text class="chip" x="780" y="57" text-anchor="middle" style="fill:{c["pri"]}">Healthy diet</text>
<text class="sub wait" style="animation-name:wait" x="340" y="104">Choose your space, budget and season.</text>
<g class="pf" style="animation-name:pf"><circle cx="348" cy="99" r="7" fill="{c["pri"]}"/><path d="M344.6 99.2l2.3 2.3 4-4.3" stroke="{c["card"]}" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<text class="proof" x="362" y="104">This is the best possible mix for your space and budget</text></g>
{chr(10).join(items)}
<g class="dy" style="animation-name:dy">
  <rect x="340" y="318" width="500" height="64" rx="10" fill="{c["buttersoft"]}"/>
  {nums}
  <text class="sub" x="364" y="371">of healthy eating for 4 people  ·  125 kg in total</text>
  <rect x="600" y="338" width="216" height="8" rx="4" fill="{c["card"]}"/>
  <rect class="bar" x="600" y="338" width="216" height="8" rx="4" fill="{c["butter"]}" style="transform-origin:600px 0"/>
</g>
</svg>''')

# ---------- Icons (24px, single stroke, a leaf green that reads on both themes) ----------
GREEN = "#3C9A5F"
ICONS = {
    "sprout": '<path d="M12 20.5V11"/><path d="M12 13c0-3.6 2.8-6 6.5-5.6.2 3.5-2.8 6-6.5 5.6z"/><path d="M12 15.5c0-3.4-2.8-5.6-6.3-5.2-.1 3.3 2.7 5.6 6.3 5.2z"/><path d="M7 20.5h10"/>',
    "bug": '<rect x="7.5" y="8" width="9" height="12" rx="4.5"/><path d="M9.5 8a2.5 2.5 0 0 1 5 0M12 11v9M4 12h3.5M16.5 12H20M4.5 17.5l3-1.5M19.5 17.5l-3-1.5M5 7.5l3 2M19 7.5l-3 2"/>',
    "pair": '<path d="M8 20.5V12M8 14c0-2.8-2.2-4.6-5-4.3-.1 2.7 2.2 4.6 5 4.3z"/><path d="M16 20.5V9M16 11c0-3 2.4-5 5.4-4.7.1 2.9-2.4 5-5.4 4.7z"/><path d="M5 20.5h14"/>',
    "account": '<circle cx="12" cy="8.5" r="3.8"/><path d="M4.5 20c1.2-3.6 4-5.5 7.5-5.5s6.3 1.9 7.5 5.5"/>',
    "check": '<circle cx="12" cy="12" r="8.5"/><path d="M8.5 12.3l2.4 2.4 4.6-5"/>',
    "scale": '<path d="M12 4.5v15M7 19.5h10M5 8h14M12 4.5l-1 3.5h2z"/><path d="M5 8l-2.5 6a2.5 2.5 0 0 0 5 0zM19 8l-2.5 6a2.5 2.5 0 0 0 5 0z"/>',
    "question": '<path d="M5 18.5h14M7 18.5V10l5-4 5 4v8.5"/><path d="M10.6 11.2a1.5 1.5 0 0 1 2.9.5c0 1-1.5 1.2-1.5 2.2M12 16v.01"/>',
    "heart": '<path d="M12 19.5S4.5 15 4.5 9.5a3.8 3.8 0 0 1 7.5-1 3.8 3.8 0 0 1 7.5 1c0 5.5-7.5 10-7.5 10z"/>',
    "drop": '<path d="M12 3.5s6 6.5 6 10.5a6 6 0 0 1-12 0c0-4 6-10.5 6-10.5z"/><path d="M9.5 14.5a2.5 2.5 0 0 0 2.5 2.5"/>',
    "target": '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r="1" fill="' + GREEN + '"/>',
    "phone": '<rect x="7" y="3.5" width="10" height="17" rx="2.5"/><path d="M11 17.5h2"/>',
    "rocket": '<path d="M14.5 4.5c3 0 5 2 5 5-1.5 4-5 7-9 8.5l-4-4C8 10 11 6.5 14.5 4.5z"/><circle cx="14.5" cy="9.5" r="1.6"/><path d="M6.5 13.5l-3 1 1.5 3.5M10.5 17.5l-1 3-3.5-1.5"/>',
    "palette": '<path d="M12 3.5a8.5 8.5 0 1 0 0 17c1.2 0 1.8-.8 1.8-1.7 0-1.3-1.3-1.7-1.3-3 0-1 .8-1.8 1.8-1.8h2.2a4 4 0 0 0 4-4c0-3.7-3.8-6.5-8.5-6.5z"/><circle cx="7.8" cy="11" r="1"/><circle cx="10.5" cy="7.3" r="1"/><circle cx="15" cy="7.6" r="1"/>',
    "shield": '<path d="M12 3.5l7 3v5.5c0 4.2-3 7.4-7 8.5-4-1.1-7-4.3-7-8.5V6.5z"/><path d="M9 12l2 2 4-4"/>',
    "code": '<path d="M8.5 7.5 4 12l4.5 4.5M15.5 7.5 20 12l-4.5 4.5M13.5 5.5l-3 13"/>',
    "chart": '<path d="M4.5 19.5v-6M9.5 19.5v-10M14.5 19.5v-8M19.5 19.5v-14"/>',
    "user": '<circle cx="12" cy="8.5" r="3.8"/><path d="M4.5 20c1.2-3.6 4-5.5 7.5-5.5s6.3 1.9 7.5 5.5"/>',
    "lock": '<rect x="5" y="10.5" width="14" height="10" rx="2"/><path d="M8 10.5V7.8a4 4 0 0 1 8 0v2.7M12 14.5v2"/>',
}
for k, body in ICONS.items():
    save(f"icons/{k}.svg",
         f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{GREEN}" '
         f'stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{body}</svg>\n')


# ---------- Badges (self-made, so the README needs no outside service) ----------
def badge(label, value, color, fname):
    lw = 8 + len(label) * 6.6 + 8
    vw = 8 + len(value) * 6.8 + 8
    w = lw + vw
    save(f"badge-{fname}.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="22" viewBox="0 0 {w:.0f} 22" role="img" aria-label="{label}: {value}">
<rect width="{w:.0f}" height="22" rx="6" fill="#1F2A24"/><rect x="{lw:.0f}" width="{vw:.0f}" height="22" rx="6" fill="{color}"/><rect x="{lw:.0f}" width="8" height="22" fill="{color}"/>
<g font-family="{SANS}" font-size="11.5" font-weight="600" fill="#fff"><text x="{lw / 2:.1f}" y="15" text-anchor="middle" fill="#D1D9D3">{label}</text><text x="{lw + vw / 2:.1f}" y="15" text-anchor="middle">{value}</text></g>
</svg>''')


badge("built with", "Django 5.2", "#2E6B45", "django")
badge("python", "3.10 or later", "#2E6B45", "python")
badge("works on", "phone | desktop", "#3F7F57", "devices")
badge("tests", "30 passing", "#3F7F57", "tests")
badge("API key", "not needed", "#8A6A12", "nokey")
badge("deploy", "PythonAnywhere", "#1E6F8C", "deploy")

print("Artwork written to", OUT)
