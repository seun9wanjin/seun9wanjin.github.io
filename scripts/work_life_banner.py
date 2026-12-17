"""Draw the GitHub README version of the interactive work/life garden."""
from math import ceil, sqrt
from random import Random

USER = "seun9wanjin"
START_YEAR = 2026
GREENS = ("#aff4b0", "#63df86", "#2fbd68", "#16814b")

# The SVG stays fully drawn even when an image viewer ignores CSS animation.
BANNER_CSS = """
text {font-family:'SFMono-Regular',Consolas,'Liberation Mono',monospace}
@keyframes stride {0%,100% {transform:translateY(0)} 50% {transform:translateY(-0.55px)}}
@keyframes twinkle {0%,65%,100% {opacity:1} 80% {opacity:0.28}}
@keyframes shimmer {0%,66%,100% {opacity:1} 82% {opacity:0.82;fill:#b3ffaf}}
@media (prefers-reduced-motion: no-preference) {
  .stride {animation:stride 2.4s ease-in-out infinite}
  .star {animation:twinkle 3.8s ease-in-out infinite}
  .ring {animation:twinkle 4.4s ease-in-out -2s infinite}
  .diamond {animation:twinkle 4.8s ease-in-out -3s infinite}
  .leaf:nth-child(19n+3) {animation:shimmer 5s ease-in-out infinite}
  .leaf:nth-child(19n+9) {animation:shimmer 5s ease-in-out -1.6s infinite}
  .leaf:nth-child(19n+15) {animation:shimmer 5s ease-in-out -3.2s infinite}
}
/* A picture source explicitly requests #still in browsers that isolate image media queries. */
:root:target * {animation:none !important}
"""


# Each pair describes an inclusive horizontal span on one row of a leaf cluster.
CROWNS = [
    (0, [(21, 25), (19, 27), (18, 28), (17, 29), (20, 26)]),
    (4, [(9, 12), (7, 14), (6, 15), (5, 16), (8, 14)]),
    (5, [(33, 34), (31, 36), (30, 37), (29, 39), (32, 38)]),
    (7, [(23, 25), (22, 27), (21, 27), (23, 26)]),
    (10, [(4, 6), (2, 8), (1, 9), (0, 7), (2, 5)]),
    (14, [(10, 11), (8, 13), (8, 12)]),
    (14, [(30, 33), (28, 35), (28, 36), (30, 34)]),
]

# Light, middle and dark wooden pixels.
WOOD = {
    "#bd9062": [
        (17, 24), (18, 23), (19, 22), (19, 21), (18, 20), (17, 19), (17, 18), (18, 17),
        (19, 17), (20, 16), (21, 15), (21, 14), (20, 13), (19, 12), (18, 11), (18, 10),
        (19, 9), (20, 8), (21, 7), (22, 6), (22, 5), (23, 4), (22, 15), (20, 14),
        (19, 14), (18, 14), (17, 14), (16, 13), (15, 13), (14, 12), (13, 12), (12, 12),
        (11, 12), (10, 13), (9, 13), (8, 13), (7, 12), (23, 14), (24, 13), (26, 12),
        (27, 12), (28, 12), (29, 12), (30, 11), (31, 10), (32, 10), (33, 9), (34, 8),
        (35, 7), (21, 18), (22, 18), (23, 18), (24, 17), (25, 16), (26, 16), (27, 16),
        (28, 16), (29, 15), (30, 15),
    ],
    "#966a48": [
        (18, 24), (19, 23), (20, 23), (20, 22), (20, 21), (19, 20), (18, 19), (18, 18),
        (19, 18), (20, 17), (21, 16), (22, 14), (21, 13), (20, 12), (19, 11), (19, 10),
        (13, 8), (14, 9), (15, 10), (16, 10), (17, 11), (18, 12), (19, 13), (15, 11),
        (17, 17), (16, 17), (15, 16), (14, 16), (13, 16), (12, 16), (11, 15), (25, 12),
        (24, 11), (25, 10), (25, 9), (21, 19), (22, 19), (23, 19), (24, 18), (25, 17),
        (26, 17), (27, 17),
    ],
    "#6f5341": [
        (21, 23), (22, 24), (20, 24), (19, 24), (21, 22), (21, 21), (20, 20), (19, 19),
        (20, 18), (21, 17), (22, 16), (19, 15), (20, 15), (16, 14), (15, 14), (14, 13),
        (13, 13), (12, 13), (11, 13), (23, 15), (24, 14), (25, 13), (26, 13), (27, 13),
        (28, 13), (29, 13), (30, 12), (31, 11), (32, 11),
    ],
}


colors={
 'k':'#101a2c','n':'#18263a','d':'#283a55','o':'#465d7d','s':'#708cb1','m':'#92adcf',
 'l':'#c0d8f0','i':'#deedfb','w':'#f4fbff','b':'#adfff5','c':'#49e7d8','t':'#16b6af',
 'f':'#157e85','u':'#1d535d','j':'#4c6afd','q':'#8473ce','v':'#b7a1fa','p':'#efc8ff',
 'r':'#f78170','x':'#fc9b62','a':'#ffca64','y':'#ffe99d','g':'#69e387','e':'#2bb26e',
 'h':'#c1fc8d','z':'#18855c','0':'#111e30','1':'#0c1522','2':'#0a1120','3':'#22364e'
}


def robot(pose):
    """Three visual presets. No health, location or device data is loaded."""
    pace = ("stand", "walk", "run").index(pose)
    parts=[]
    pitch=4.45
    def box(x,y,w,h,c):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{colors.get(c,c)}"/>')
    def sprite(x,y,art):
        for j,line in enumerate(art.strip('\n').splitlines()):
            a=0
            while a<len(line):
                b=a+1
                while b<len(line) and line[b]==line[a]: b+=1
                if line[a] not in ' .': box(x+a,y+j,b-a,1,line[a])
                a=b
    def group(x, y, s=1, name=None):
        tag = f' class="{name}"' if name else ""
        parts.append(f'<g{tag} transform="translate({x} {y}) scale({s})">')
    def end():
        parts.append('</g>')
    # Ground plane
    box(-13,37,25,1,'#192b3a')
    box(-10,36,20,1,'#1e3546')
    box(-8,37,15,1,'#233c4d')
    if pace==2:
        box(-22,25,6,.8,'f');box(-20,28,5,.8,'t');box(-23,28,2,.8,'u')
        box(-17,35,3,.8,'f');box(-15,33,2,.8,'t')
    elif pace==1:
        box(-18,30,3,.7,'f');box(-20,32,4,.7,'u')
    # Individual paths and shoes.
    if pace==2:
        sprite(-13,29,"""
..........dodd
..tcc....dsod
..clis..dsood
..fillsoood
...tissod
....ftfd
""")
        sprite(1,28,"""
.ddodd
.dmsso
..doso....ff
...doooodtiic
....dossclllc
.....dffllmsf
......cttttf
.......ffff
""")
    elif pace==1:
        sprite(-9,28,"""
....dooood
....dsmso
...dmsso
..dsood
.difffd
.immmcc
.dffffd
""")
        sprite(1,29,"""
doosd
dmsso
.dmsod
.ddfffd
.ddliiil
.ddllllls
..ftttttf
""")
    else:
        for x in [-6,1]:
            sprite(x,30,"""
.dosd.
.dmsd.
.dood.
dflifd
dillms
fttttf
""")
    # Keep feet grounded. An inner group preserves the pose's original offset.
    group(0,[-0.3,-.5,-1.1][pace])
    parts.append('<g class="stride">')
    # Far arm and mitten
    if pace==2:
        sprite(5,19,"""
......dwwd
.....dwiil
.dd..cllms
dlsdddtss
dmlosood
.dooodd
""")
    else:
        sprite(5,22,"""
dd
dssd
.dmod
..dod
..cftd
..ilms
..lmmd
...dd
""")
    # Vest, utility pack and scarf
    sprite(-9,20,"""
..ddddddddddd
.dfccffollllso
dtcfosliiiiiilo
dtfdolllwwwwiiso
dtfdollllddddilo
dffdomllldccdlmo
dffdooilldttdlmo
.dodomlllddddmso
..dddosmmmmmssd
....dddooooodd
""")
    if pace==2:
        sprite(-16,19,"""
...aaaxxx
.yyaaayyaaaxx
.aaaxxxaaxxxr
...xr..rrr
..rx
""")
    elif pace==1:
        sprite(-13,21,"""
....aaxxxx
...yyaaxx
..yaaxxr
.aaxx
..rr
""")
    else:
        sprite(-10,22,"""
...axx
..aax
..aax
.aax
.xx
""")
    sprite(-7,20,"""
.yyyyyyyyyaaa
.aaayyyyyaaaax
..xxaaaaaaxxx
...rrrrrrr
""")
    sprite(-11 if pace==2 else -9,22 if pace==2 else 23,"""
.....dood
....dliio
...dilmso
..dmsosd
.dcttfd
diwilmd
dillmsd
.dmssd
""")
    # Ear pads, pearl shell and inset display
    sprite(-13,7,"""
.....sssssssssssssssss
...sllwwwwwwwwwwwwwwwwls
..sliiiiiiiiiiiiiiiiiiils
..miiilllllllllllllllllim
.slliisooooooooooooooooilm
.sllimdddddddddddddddddsim
.sllionnnnnnnnnnnnnnnnnoim
.sllionnnnnnnnnnnnnnnnnoim
.sllionnnnnnnnnnnnnnnnnoim
.sllionnnnnnnnnnnnnnnnnoim
.sllimonnnnnnnnnnnnnnnnoim
..sllimooooooooooooooomil
..oslliillllllllllllliils
...osmmllllllllllllllmmo
.....oosssssssssssssso
""")
    sprite(-15,12,"""
..ffff
.ftcctf
.ftcccf
.fctctf
.fttttf
.uffffu
..uuuu
""")
    sprite(12,12,"""
.ftf
.ftcf
.ftcf
.fttf
.fuf
""")
    # Glowing eyes and fixed friendly expression. No affect signal here.
    group(1,0)
    for x in (-5,4):
        box(x-1,13,4,5,'u')
        box(x,13,2,5,'c');box(x,13,2,3,'b');box(x,13,1,1,'w')
    box(-7,17,2,.78,'r');box(6,17,2,.78,'r')
    box(-1,17,1,1,'b');box(2,17,1,1,'b');box(0,18,2,1,'c')
    end()
    # A sprout to echo the work tree.
    box(-2,6,4,1,'f');box(-1,3,2,3,'e');box(0,3,1,3,'g')
    sprite(-7,0,"""
.hhhg
.gghhgg
..egggg
...zeeeg
""")
    if pace>=1:
        sprite(0,-1,"""
....ghhh
..ghhhgg
.gggggez
.gggee
.ezz
""")
    else:
        box(0,2,1,2,'g')
    if pace==2:
        sprite(-1,-2,"""
.ya
yaax
.ax
""")
    end()
    end()
    # Star, ring and diamond.
    group(16, 6, .78, "star")
    sprite(0,0,"""
...y
...y
..aya
yywwwyy
..aya
...a
...a
""");end()
    if pace>=1:
        group(-21, 5, .87, "ring")
        sprite(0,0,"""
..vv
.vppv
vp..pv
vq..qv
.qvvq
..qq
""");end()
    if pace>=2:
        group(17, 25, .75, "diamond")
        sprite(0,0,"""
..x
.xyx
xyyyx
.rxr
..r
""")
        end()
        box(-16,3,.9,.9,'v')
        box(16,14,.9,.9,'a')
    return f'<g transform="translate(725 61) scale({pitch})">'+''.join(parts)+'</g>'


def canopy(colors=GREENS):
    """Stable growth order. Buds spread from each branch tip towards the edge."""
    rng = Random(6394)
    slots = {}
    wood = {pt for points in WOOD.values() for pt in points}
    for top, spans in CROWNS:
        for j, (left, right) in enumerate(spans):
            for x in range(left, right + 1):
                dx = abs(2 * x - left - right) / (right - left + 1)
                dy = j / (len(spans) - 1)
                priority = 0.7 * dx + abs(dy - 0.55) + rng.random() * 0.23
                distance = min(abs(x-a) + abs(top+j-b) for a,b in wood)
                priority += 0.13 * distance
                tone = min(3, int(2.4 * dy + 1.55 * rng.random()))
                slots[x, top + j] = priority, colors[tone]
    # Mature branches also sprout around the outside of the original clusters.
    for x, y in list(slots):
        for pt in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if pt not in slots and pt not in wood:
                slots[pt] = 2 + rng.random(), colors[rng.randrange(1, 4)]
    return sorted(slots, key=lambda pt: slots[pt][0]), slots


def render(count: int, style=None) -> str:
    """Render a deterministic, self-contained SVG. Nothing is fetched by the SVG."""
    if not isinstance(count, int) or count < 0:
        raise ValueError("Expected a nonnegative contribution count")
    if style is not None:
        if (not isinstance(style, dict) or set(style) != {"pose"} or
                style["pose"] not in ("stand", "walk", "run")):
            raise ValueError("Expected exactly one preset")
    slots, info = canopy()
    # Split full cells into smaller leaves. At high counts group units to bound file size.
    unit = 1
    while count > len(slots) * 9 * unit:
        unit *= 4
    pixels = (count + unit - 1) // unit
    height_scale = min(0.985, 0.52 + 0.48 * sqrt(count / 198))
    width_scale = min(1.24, 0.56 + 0.44 * sqrt(count / 198))
    chunks = [f"""<svg xmlns="http://www.w3.org/2000/svg" id="still" width="860" height="276" viewBox="0 0 860 276" role="img" aria-labelledby="t d">
<title id="t">Seungwan Jin · Research</title>
<desc id="d">{count:,} GitHub contributions since {START_YEAR}. Green pixels represent the cumulative total in units of {unit}.</desc>
<style>{BANNER_CSS}</style>
<rect width="860" height="276" fill="#0d1117" rx="12"/>
<circle cx="23" cy="18" r="5.25" fill="#ff6b64"/>
<circle cx="41" cy="18" r="5.25" fill="#f3bd4e"/>
<circle cx="59" cy="18" r="5.25" fill="#45c559"/>
<text x="430" y="23" font-size="13" fill="#9ba9b9" text-anchor="middle">{USER} ~ zsh</text>
<text x="836" y="23" font-size="13" fill="#71df9a" text-anchor="end">{count:,} contribution{'s' if count != 1 else ''}</text>
<path stroke="#27303b" d="M0 36.5h860"/>
<g font-size="17" fill="#d3deea">
<text x="29" y="73"><tspan fill="#4ce19d">❯</tspan><tspan x="52">whoami</tspan></text>
<text x="29" y="117" font-weight="bold" font-size="41" fill="#f6f8fa" letter-spacing="-1.5">Seungwan Jin</text>
<text x="29" y="158"><tspan fill="#4ce19d">❯</tspan><tspan x="52">tree </tspan><tspan fill="#8abbfa">research/</tspan></text>
</g>"""]
    for i, field in enumerate(["personal-sensing", "longitudinal-modeling", "human-ai-interaction"]):
        branch = "├──" if i < 2 else "└──"
        chunks.append(f'<text x="31" y="{186+i*26}" font-size="18" fill="#7290a9">{branch}<tspan x="72" fill="#b6ceea">{field}</tspan></text>')

    def pixel(x, y, color, width=6.05, height=None, leaf=False):
        height = width if height is None else height
        tag = ' class="leaf"' if leaf else ""
        chunks.append(f'<rect{tag} x="{x:.2f}" y="{y:.2f}" width="{width:.2f}" height="{height:.2f}" rx="{min(width,height)*0.18:.2f}" fill="{color}"/>')

    if style:
        chunks.append('<g transform="translate(463 136) scale(.765) translate(-654 -154)">')
    step = 7.15
    chunks.append(f'<g transform="translate(654 229.75) scale({width_scale:.4f} {height_scale:.4f}) translate(-139 -178.75)">')
    for shade, points in WOOD.items():
        for x, y in points:
            pixel(x * step, y * step, shade, 6.4)
    base, extra = divmod(pixels, len(slots))
    # Distribute extra leaves across the entire crown with a stable permutation.
    order = list(range(len(slots)))
    Random(31).shuffle(order)
    for i, (x, y) in enumerate(slots):
        rank = order[i] if base else i
        n = base + int(rank < extra)
        if not n:
            continue
        color = info[x, y][1]
        cols = ceil(sqrt(n))
        rows = ceil(n / cols)
        for k in range(n):
            col, row = k % cols, k // cols
            pixel(x*step + 6.6*col/cols, y*step + 6.6*row/rows,
                  color, 6.05/cols, 6.05/rows, True)
    chunks.append("</g>")
    for row, color in enumerate(("#a5b8c7", "#526a7d", "#354a5e")):
        for x in range(12 + row, 27 - row):
            pixel(515+x*step, 51+(25+row)*step, color)
    for x in (15, 23):
        pixel(515+x*step, 51+28*step, "#7590a0")
    if style:
        chunks.append("</g>")
        chunks.append(robot(style["pose"]))
        for x, label, color in [(463, "work", "#7ee39e"), (725, "life", "#8adbec")]:
            chunks.append(f'<text x="{x}" y="257" text-anchor="middle" font-size="15" fill="{color}">{label}</text>')
    chunks.append("</svg>\n")
    return "\n".join(chunks)
