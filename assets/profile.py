"""Draws the profile art: one hero and one scene per project.

    pip install fonttools brotli && python assets/profile.py

GitHub shows these files as images, so each one carries its own font subset and
its own CSS animation. Readers who ask for reduced motion get the finished frame.
Font: Mona Sans (SIL Open Font License).
"""
import base64
import io
import pathlib
from functools import lru_cache

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

HERE = pathlib.Path(__file__).parent
W = 1280
AXES = {"D": {"wdth": 125, "wght": 800}, "T": {"wdth": 100, "wght": 500}}


@lru_cache
def face(key):
    return instancer.instantiateVariableFont(TTFont(HERE / "fonts/MonaSans.ttf"), AXES[key])


def width(text, key, size):
    font = face(key)
    cmap, hmtx = font.getBestCmap(), font["hmtx"]
    return sum(hmtx[cmap[ord(c)]][0] for c in text) * size / font["head"].unitsPerEm


def embed(key, text):
    buf = io.BytesIO()
    face(key).save(buf)
    buf.seek(0)
    font = TTFont(buf)
    opts = subset.Options(flavor="woff2", layout_features=["kern"], hinting=False)
    sub = subset.Subsetter(opts)
    sub.populate(text="".join(sorted(set(text))))
    sub.subset(font)
    out = io.BytesIO()
    font.flavor = "woff2"
    font.save(out)
    return f"@font-face{{font-family:{key};src:url(data:font/woff2;base64,{base64.b64encode(out.getvalue()).decode()})}}"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;")


class Sheet:
    def __init__(self, name, h, ground, ink, title):
        self.name, self.h, self.ground, self.ink, self.title = name, h, ground, ink, title
        self.body, self.css, self.used = [], [], {"D": "", "T": ""}

    def text(self, x, y, s, key, size, fill=None, cls="", anchor="start"):
        self.used[key] += s
        track = -0.035 if key == "D" else -0.01
        self.body.append(f'<text x="{x}" y="{y}" font-family="{key}" font-size="{size}" letter-spacing="{size * track:.1f}" fill="{fill or self.ink}" text-anchor="{anchor}" class="{cls}">{esc(s)}</text>')

    def add(self, *parts):
        self.body += parts

    def save(self):
        fonts = "".join(embed(k, t) for k, t in self.used.items() if t)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.h}" role="img" aria-label="{esc(self.title)}"><title>{esc(self.title)}</title>'
               f"<style>{fonts}*{{transform-box:view-box}}{''.join(self.css)}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
               f'<rect width="{W}" height="{self.h}" fill="{self.ground}"/>{"".join(self.body)}</svg>')
        (HERE / f"{self.name}.svg").write_text(svg)
        print(self.name, len(svg) // 1024, "KB")


def hero():
    """The name brakes at a gate, the decision is made, the gate lifts."""
    s = Sheet("gate", 620, "#FFC21A", "#1A1206", "Hassaan. I build AI agents that decide before they act.")
    s.css.append("""
.name{animation:name 11s infinite}.gate{animation:gate 11s infinite;transform:translateY(-392px)}
.no{opacity:0;animation:no 11s infinite steps(1)}.yes{animation:yes 11s infinite steps(1)}
@keyframes name{0%{transform:translateX(-1240px);animation-timing-function:cubic-bezier(.2,.7,.3,1)}8%{transform:translateX(16px) skewX(5deg)}
10%{transform:translateX(-7px) skewX(-2deg)}12%,88%{transform:none;animation-timing-function:cubic-bezier(.7,0,.9,.4)}97%,100%{transform:translateX(1320px)}}
@keyframes gate{0%,8%{transform:none}9%{transform:translateX(5px)}10%,34%{transform:none;animation-timing-function:cubic-bezier(.3,0,.1,1)}35.5%{transform:translateY(9px)}
43%,97%{transform:translateY(-392px);animation-timing-function:cubic-bezier(.6,0,1,.6)}100%{transform:none}}
@keyframes no{0%{opacity:1}33%{opacity:0}}@keyframes yes{0%{opacity:0}33%{opacity:1}}""")
    size = 100 * 905 / (width("Hassaan", "D", 100) - 7 * 3.5)
    s.text(62, 92, "Muhammad Hassaan-ul-Mustafa", "T", 38)
    s.text(1218, 92, "Islamabad, Pakistan", "T", 38, anchor="end")
    s.add('<g class="name">'); s.text(56, 440, "Hassaan", "D", round(size)); s.add("</g>")
    s.add('<clipPath id="c"><rect x="990" y="130" width="300" height="312"/></clipPath><g clip-path="url(#c)"><g class="gate"><rect x="1010" y="50" width="64" height="392" fill="#1A1206"/>')
    s.add("".join(f'<path d="M1010 {y}l64 -46v46l-64 46z" fill="#FFF6DC"/>' for y in range(96, 440, 92)), "</g></g>")
    s.add('<rect x="0" y="440" width="1280" height="12" fill="#1A1206"/>')
    s.add('<circle cx="1166" cy="250" r="52" fill="#1A1206"/><circle class="no" cx="1166" cy="250" r="38" fill="#E3311D"/><circle class="yes" cx="1166" cy="250" r="38" fill="#19B65B"/>')
    s.text(1166, 352, "Decide", "T", 34, cls="no", anchor="middle"); s.text(1166, 352, "Go", "T", 34, cls="yes", anchor="middle")
    s.text(62, 548, "I build AI agents that decide before they act.", "T", 53)
    s.save()


def tile(name, title, lines, ground, ink, draw):
    s = Sheet(name, 340, ground, ink, f"{title}. {' '.join(lines)}")
    size = min(128, 128 * 720 / (width(title, "D", 128) * 0.95))
    s.text(58, 150, title, "D", round(size))
    for i, line in enumerate(lines):
        s.text(62, 222 + i * 52, line, "T", 41)
    draw(s)
    s.save()


def forge(s):  # each decision is stamped onto the chain
    s.css.append(""".h{transform-origin:1226px 96px;animation:h 5s infinite}.n{transform-origin:1112px 262px;animation:n 5s infinite}
@keyframes h{0%,40%{transform:rotate(0);animation-timing-function:cubic-bezier(.4,0,.6,1)}56%{transform:rotate(14deg);animation-timing-function:cubic-bezier(.8,0,1,.5)}62%{transform:rotate(-42deg)}66%{transform:rotate(-37deg)}70%{transform:rotate(-42deg)}88%,100%{transform:rotate(0)}}
@keyframes n{0%,61%{transform:scale(1,0)}62%{transform:scale(1.18,.72)}67%{transform:scale(.96,1.06)}72%,100%{transform:none}}""")
    s.add('<rect x="850" y="262" width="430" height="10" fill="#FFF1E6"/><path d="M880 224h270" stroke="#FFF1E6" stroke-width="14"/>')
    s.add('<rect x="858" y="186" width="76" height="76" fill="#FFF1E6"/><rect x="966" y="186" width="76" height="76" fill="#FFF1E6"/><rect class="n" x="1074" y="186" width="76" height="76" fill="#FFC21A"/>')
    s.add('<g class="h"><rect x="1090" y="86" width="150" height="20" fill="#2A0D05"/><rect x="1068" y="48" width="58" height="98" fill="#2A0D05"/></g>')


def asme(s):  # a wall of headlines falls away until five are left
    keep = {2, 6, 10, 14, 18}
    s.css.append("""@keyframes d{0%,14%{transform:none}30%,92%{transform:scaleX(0)}100%{transform:none}}@keyframes k{0%,38%{transform:none}48%,92%{transform:scaleY(2.6)}100%{transform:none}}""")
    for i in range(20):
        y, w = 34 + i * 14, 250 + (i * 67) % 120
        if i in keep:
            s.add(f'<rect x="850" y="{y}" width="370" height="8" fill="#FFC21A" style="transform-origin:850px {y + 4}px;transform:scaleY(2.6);animation:k 6s infinite cubic-bezier(.3,1.4,.5,1) {i * .02:.2f}s backwards"/>')
        else:
            s.add(f'<rect x="850" y="{y}" width="{w}" height="8" fill="#fff" style="transform-origin:850px {y}px;transform:scaleX(0);animation:d 6s infinite cubic-bezier(.7,0,.3,1) {(i * 7 % 11) * .06:.2f}s backwards"/>')


def sky(s):  # places you cannot reach drop out, three remain
    best = {3: 1, 6: 1.35, 13: 1}
    s.css.append("@keyframes o{0%,12%{transform:none}22%,92%{transform:scale(.22)}100%{transform:none}}" + "".join(f"@keyframes b{i}{{0%,34%{{transform:none}}44%,92%{{transform:scale({1.25 * v})}}100%{{transform:none}}}}" for i, v in best.items()))
    for i in range(15):
        x, y = 880 + (i % 5) * 80, 78 + (i // 5) * 92
        if i in best:
            s.add(f'<circle cx="{x}" cy="{y}" r="30" fill="#FFC21A" style="transform-origin:{x}px {y}px;transform:scale({1.25 * best[i]});animation:b{i} 6s infinite cubic-bezier(.3,1.5,.5,1)"/>')
        else:
            s.add(f'<circle cx="{x}" cy="{y}" r="30" fill="#EAF7DC" style="transform-origin:{x}px {y}px;transform:scale(.22);animation:o 6s infinite cubic-bezier(.7,0,.3,1) {(i * 5 % 13) * .07:.2f}s backwards"/>')


def quake(s):  # the trace runs, four of ten sensor sites are chosen
    pts = [(850, 236), (930, 236), (948, 214), (966, 258), (984, 150), (1004, 306), (1024, 178), (1044, 276), (1062, 218), (1082, 246), (1102, 236), (1280, 236)]
    s.css.append(".t{stroke-dasharray:1000;animation:t 6s infinite linear}@keyframes t{0%{stroke-dashoffset:1000}34%,94%{stroke-dashoffset:0}100%{stroke-dashoffset:-1000}}@keyframes u{0%,36%{transform:none}44%,94%{transform:scaleY(9)}100%{transform:none}}")
    s.add(f'<polyline class="t" points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="#FFE9DA" stroke-width="9" stroke-linejoin="round"/>')
    for i in range(10):
        x, on = 856 + i * 40, i in (1, 3, 4, 7)
        s.add(f'<rect x="{x}" y="{96}" width="18" height="8" fill="{"#FF9E6B" if on else "#FFE9DA"}" style="transform-origin:{x}px 104px;{f"transform:scaleY(9);animation:u 6s infinite cubic-bezier(.3,1.4,.5,1) {i * .05:.2f}s backwards" if on else ""}"/>')


def bedaar(s):  # seven nights light up under the new moon
    s.css.append(".m{animation:m 7s infinite cubic-bezier(.3,0,.2,1)}@keyframes m{0%{transform:translate(-26px,150px)}26%,92%{transform:none}100%{transform:translate(26px,150px)}}@keyframes l{0%,8%{fill:#28456F}12%,92%{fill:#F6E7B2}100%{fill:#28456F}}")
    s.add('<clipPath id="s"><rect x="840" y="0" width="440" height="236"/></clipPath><g clip-path="url(#s)"><path class="m" d="M1064 44a84 84 0 1 0 62 130a70 70 0 1 1 -62 -130z" fill="#F6E7B2"/></g><rect x="850" y="236" width="430" height="8" fill="#F6E7B2"/>')
    s.add("".join(f'<rect x="{858 + i * 56}" y="268" width="32" height="32" fill="#F6E7B2" style="animation:l 7s infinite {i * .32:.2f}s backwards"/>' for i in range(7)))


def mesh(s):  # a message hops phone to phone with no tower
    xs = [872, 966, 1060, 1154]
    s.css.append(".p{animation:p 5s infinite}@keyframes p{" + "".join(f"{a}%{{transform:translate({x - 872}px,{y}px);animation-timing-function:{t}}}" for a, x, y, t in [
        (0, 872, 0, "cubic-bezier(.2,.6,.4,1)"), (9, 919, -72, "cubic-bezier(.6,0,.8,.4)"), (18, 966, 0, "linear"), (26, 966, 0, "cubic-bezier(.2,.6,.4,1)"), (35, 1013, -72, "cubic-bezier(.6,0,.8,.4)"), (44, 1060, 0, "linear"),
        (52, 1060, 0, "cubic-bezier(.2,.6,.4,1)"), (61, 1107, -72, "cubic-bezier(.6,0,.8,.4)"), (70, 1154, 0, "linear"), (100, 1154, 0, "linear")]) + "}")
    s.add("".join(f'<rect x="{x}" y="138" width="66" height="124" rx="12" fill="#14200A"/><rect x="{x + 8}" y="150" width="50" height="92" fill="#C7E83A"/>' for x in xs), '<rect class="p" x="885" y="176" width="40" height="40" fill="#E3311D" transform="translate(282 0)"/>', '<rect x="850" y="262" width="430" height="10" fill="#14200A"/>')


def onramp(s):  # scattered records settle into one checked set
    s.css.append("@keyframes r{0%,16%{transform:translate(var(--x),var(--y)) rotate(var(--r))}38%,92%{transform:none}100%{transform:translate(var(--x),var(--y)) rotate(var(--r))}}")
    away = [(-30, 60, 24), (60, -30, -31), (-80, 90, 48), (90, 20, 12), (-20, -34, -52), (40, 84, 33), (-90, -20, 17), (70, 60, -44), (10, -60, 61), (-60, 30, -18), (30, -80, 38), (80, -50, -27)]
    for i, (dx, dy, rot) in enumerate(away):
        x, y = 880 + (i % 4) * 84, 62 + (i // 4) * 76
        s.add(f'<rect x="{x}" y="{y}" width="64" height="56" fill="{"#2B0616" if i % 5 else "#D9381E"}" style="--x:{dx}px;--y:{dy}px;--r:{rot}deg;transform-origin:{x + 32}px {y + 28}px;animation:r 6s infinite cubic-bezier(.5,0,.1,1) {i * .05:.2f}s backwards"/>')


def flow(s):  # one request splits into three and comes back as one
    s.css.append(".q{animation:q 6s infinite cubic-bezier(.6,0,.2,1)}" + "".join(f"@keyframes w{i}{{0%,16%{{transform:translate(-128px,{-d}px)}}32%,58%{{transform:none}}76%,94%{{transform:translate(128px,{-d}px)}}100%{{transform:translate(-128px,{-d}px)}}}}" for i, d in enumerate((-92, 0, 92))))
    s.add('<path d="M916 170h260M916 170L1044 78l132 92M916 170l128 92l132 -92" fill="none" stroke="#04211F" stroke-width="9"/>')
    for i, d in enumerate((-92, 0, 92)):
        s.add(f'<rect x="1012" y="{138 + d}" width="64" height="64" fill="#FFF3D6" style="animation:w{i} 6s infinite cubic-bezier(.6,0,.2,1)"/>')
    s.add('<rect x="872" y="126" width="24" height="88" fill="#04211F"/><rect x="1196" y="126" width="24" height="88" fill="#04211F"/>')


def finder(s):  # a lens passes over eighteen sources, three leads stand up
    good = {4, 9, 15}
    s.css.append(".z{animation:z 6s infinite cubic-bezier(.5,0,.5,1)}@keyframes z{0%,6%{transform:translateX(-190px)}50%,100%{transform:translateX(200px)}}" + "".join(f"@keyframes g{i}{{0%,{10 + i * 2.1:.0f}%{{transform:none}}{18 + i * 2.1:.0f}%,94%{{transform:scaleY(5.2)}}100%{{transform:none}}}}" for i in good))
    for i in range(18):
        x = 852 + i * 21
        style = f' style="transform-origin:{x}px 272px;transform:scaleY(5.2);animation:g{i} 6s infinite cubic-bezier(.3,1.4,.5,1)"' if i in good else ""
        s.add(f'<rect x="{x}" y="240" width="13" height="32" fill="{"#FFC21A" if i in good else "#FFE7C7"}"{style}/>')
    s.add('<rect x="850" y="272" width="430" height="10" fill="#FFE7C7"/><g class="z"><circle cx="1036" cy="226" r="62" fill="none" stroke="#FFE7C7" stroke-width="13"/><path d="M1080 270l34 34" stroke="#FFE7C7" stroke-width="20"/></g>')


def kit(s):  # thirty-one checks fill in, and the last one opens the gate
    s.css.append("@keyframes c{0%,4%{transform:scale(.3)}9%,94%{transform:none}100%{transform:scale(.3)}}@keyframes e{0%,58%{fill:#E3311D}60%,96%{fill:#19B65B}100%{fill:#E3311D}}")
    for i in range(31):
        x, y, last = 862 + (i % 8) * 46, 74 + (i // 8) * 52, i == 30
        s.add(f'<rect x="{x}" y="{y}" width="34" height="34" fill="{"#19B65B" if last else "#F4F1D8" if i < 18 else "#FFC21A"}" style="transform-origin:{x + 17}px {y + 17}px;animation:{"e 7s infinite steps(1)" if last else f"c 7s infinite cubic-bezier(.3,1.5,.5,1) {i * .11:.2f}s backwards"}"/>')


def shelf(s):  # loose skills sort themselves into bundles
    colours = ["#FFC21A", "#FF8FB8", "#12B5A6", "#D9381E"]
    s.css.append("@keyframes v{0%,14%{transform:translate(var(--x),var(--y))}40%,92%{transform:none}100%{transform:translate(var(--x),var(--y))}}")
    order = [(i * 11 + 5) % 28 for i in range(28)]
    for i in range(28):
        x, y = 862 + (i % 7) * 52, 58 + (i // 7) * 58
        o = order[i]
        dx, dy = 862 + (o % 7) * 52 - x, 58 + (o // 7) * 58 - y
        s.add(f'<rect x="{x}" y="{y}" width="38" height="44" fill="{colours[i // 7]}" style="--x:{dx}px;--y:{dy}px;animation:v 7s infinite cubic-bezier(.6,0,.2,1) {(i % 7) * .05:.2f}s backwards"/>')


if __name__ == "__main__":
    hero()
    tile("work-forge", "Forge", ["A Claude Code plugin that blocks", "code until you make the decision."], "#D9381E", "#FFF1E6", forge)
    tile("work-skyelite", "SkyElite", ["Rules out trips you can't take,", "then ranks the ones you can."], "#0E6B52", "#EAF7DC", sky)
    tile("work-asme", "Asme", ["Reads 164 AI news sites", "and keeps five stories."], "#1F5BFF", "#FFFFFF", asme)
    tile("work-quakenet", "QuakeNet-Q", ["Picks where earthquake sensors", "go first, with a quantum circuit."], "#5A2A82", "#FFE9DA", quake)
    tile("work-bedaar", "Bedaar", ["Three minutes a night to spot", "propaganda, one lesson at a time."], "#0B2447", "#F6E7B2", bedaar)
    tile("work-bitmadwall", "BitMadWall", ["The website for a chat app that", "works with no network."], "#C7E83A", "#14200A", mesh)
    tile("work-onramp", "Onramp", ["Messy customer data in,", "a checked AI deployment out."], "#FF8FB8", "#2B0616", onramp)
    tile("work-workflow", "Workflow", ["Splits a messy request between", "agents, then checks the answer."], "#12B5A6", "#04211F", flow)
    tile("work-finder", "Client Finder", ["Searches 18 sources and drafts", "the first message."], "#6B3A1E", "#FFE7C7", finder)
    tile("work-survival-kit", "Survival Kit", ["31 checks before you ship", "an app that AI helped you build."], "#3B4A1F", "#F4F1D8", kit)
    tile("work-skills", "Claude Skills", ["Hundreds of skills, sorted into", "bundles you can install."], "#231A4D", "#F1ECFF", shelf)
