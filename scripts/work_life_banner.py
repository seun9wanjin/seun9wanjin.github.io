"""Draw the GitHub profile banner with an animated pixel companion."""
from math import ceil, sqrt
from random import Random

USER = "seun9wanjin"
START_YEAR = 2026
GREENS = ("#aff4b0", "#63df86", "#2fbd68", "#16814b")
TOPICS = (
    ("personal-sensing", ("#fff3ae", "#ffda64", "#eeb438", "#bd8323")),
    ("user-representation", ("#a6f2ff", "#59d8ff", "#2aabed", "#1476b7")),
    ("longitudinal-personalization", ("#afffd5", "#65e8a9", "#31bd80", "#138157")),
    ("ai-for-science", ("#e4d3ff", "#c2a3ff", "#9b75ef", "#7251bd")),
    ("web-and-tools", ("#ffdac2", "#ff987c", "#ef7057", "#ba4e41")),
)
GROW_SECONDS = 3
HOLD_SECONDS = 3
GROWTH_STAGES = 25
TREE_X = 483


def growth_css():
    """One clock for the whole tree so later buds never linger after a reset."""
    # Start at the roots, then hold the completed tree before growing again.
    period = GROW_SECONDS + HOLD_SECONDS
    timing = f"{period}s infinite"
    grown = 100 * GROW_SECONDS / period
    step = grown / GROWTH_STAGES
    keys, rules = [], []
    for stage in range(GROWTH_STAGES):
        begin, end = (stage + .1) * step, (stage + 1) * step
        keys.append(f"@keyframes bud{stage} {{0%,{begin:g}% {{opacity:0}} {end:g}%,100% {{opacity:1}}}}")
        rules.append(f"  .age{stage} {{animation:bud{stage} {timing} linear}}")
    # The animated group has its own origin at the root. The pot stays still.
    keys.append(f"""@keyframes grow {{
  0% {{transform:scale(.48)}}
  {grown:g}%,100% {{transform:scale(1)}}
}}""")
    rules.append(f"  .tree {{animation:grow {timing} ease-out}}")
    return "\n".join([*keys, "@media (prefers-reduced-motion: no-preference) {", *rules, "}", ""])

# The SVG stays fully drawn even when an image viewer ignores CSS animation.
BANNER_CSS = """
text {font-family:'SFMono-Regular',Consolas,'Liberation Mono',monospace}
/* Eight drawings per stride. The first one is also the still illustration. */
.sprint {--cycle:.48s; --lift:-2.1px}
.run {--cycle:.72s; --lift:-1.6px}
.walk {--cycle:1.28s; --lift:-.8px}
.stand {--cycle:5.6s; --lift:-.5px}
.rest {--cycle:7.2s; --lift:-.4px}
@keyframes dash {
  0% {transform:translateX(1px);opacity:0}
  25%,60% {opacity:1}
  100% {transform:translateX(-5px);opacity:0}
}
@keyframes flipbook {0% {opacity:1} 12.5%,100% {opacity:0}}
@keyframes stride {
  0%,100% {transform:translateY(var(--lift))}
  50% {transform:translateY(0)}
}
@keyframes scarf {
  0%,100% {transform:rotate(-10deg)}
  50% {transform:rotate(8deg)}
}
@keyframes trail {
  0%,100% {transform:translate(0,0);opacity:.65}
  50% {transform:translate(-2px,-1.5px);opacity:1}
}
@keyframes blink {
  0%,47%,51%,100% {transform:scaleY(1)}
  49% {transform:scaleY(.16)}
}
@keyframes drowse {
  0%,60%,76%,100% {transform:scaleY(1)}
  66%,70% {transform:scaleY(.25)}
}
@keyframes shade {
  0%,100% {transform:scaleX(.87); opacity:.78}
  50% {transform:scaleX(1); opacity:1}
}
@keyframes twinkle {0%,65%,100% {opacity:1} 80% {opacity:0.28}}
@keyframes shimmer {0%,66%,100% {opacity:1} 82% {opacity:0.72}}
@media (prefers-reduced-motion: no-preference) {
  .frame {animation:flipbook var(--cycle) steps(1,end) infinite}
  .f1 {animation-delay:calc(var(--cycle) * -0.875)}
  .f2 {animation-delay:calc(var(--cycle) * -0.75)}
  .f3 {animation-delay:calc(var(--cycle) * -0.625)}
  .f4 {animation-delay:calc(var(--cycle) * -0.5)}
  .f5 {animation-delay:calc(var(--cycle) * -0.375)}
  .f6 {animation-delay:calc(var(--cycle) * -0.25)}
  .f7 {animation-delay:calc(var(--cycle) * -0.125)}
  .stride {animation:stride calc(var(--cycle) / 2) ease-in-out infinite}
  .sprint .scarf {transform-origin:-6px 21px; animation:scarf .24s ease-in-out -.04s infinite}
  .sprint .shadow {animation:shade .24s ease-in-out infinite}
  .streaks path {animation:dash .48s linear infinite}
  .streaks path:nth-child(2) {animation-delay:-.24s}
  .streaks path:nth-child(3) {animation-delay:-.12s}
  .run .scarf {transform-origin:-6px 21px; animation:scarf .36s ease-in-out -.08s infinite}
  .walk .scarf {transform-origin:-6px 21px; animation:scarf .64s ease-in-out -.12s infinite}
  .eyes {transform-origin:0 15px; animation:blink 4.3s linear infinite}
  .eyes.soft {animation:drowse 5.2s ease-in-out infinite}
  .run .shadow {animation:shade .36s ease-in-out infinite}
  .trail path {animation:trail 1.2s ease-in-out infinite}
  .trail path:nth-child(even) {animation-delay:-.6s}
  .trail path:nth-child(3n) {animation-delay:-.3s}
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


POSES = ("rest", "stand", "walk", "run", "sprint")


def robot(pose, eyes="round", trail=None):
    """Movement, sleep and active energy have independent visual channels."""
    pace = POSES.index(pose) - 1
    resting = pose == "rest"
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
    def start(name):
        parts.append(f'<g class="{name}">')

    def frame(i):
        # Static viewers without a CSS engine show only the first drawing.
        parts.append(f'<g class="frame f{i}" opacity="{int(i == 0)}">')

    start("shadow")
    span = 20 if resting else 14
    box(-span,37,span*2,1,'#263c53')
    box(2-span,36,span*2-4,1,'#39566f')
    box(4-span,37,span*2-8,1,'#466684')
    end()
    if trail:
        # A segmented ellipse under the feet and a matching wake of pixels.
        # The preset controls both, independent of the stride.
        level = ("low", "mid", "high").index(trail)
        color = ("#86dafe", "#49e7d8", "#7effb5")[level]
        # Distribute the segments along the visible front arc. No coloured
        # pixels are drawn when the optional activity preset is absent.
        if resting:
            parts.append('<g transform="scale(1.24 1)">')
        start("activity-ring")
        segments = ("M-1 34 C-21.6 34 -23.2 39 -8.5 40",
                    "M-6.6 40.18 Q0 40.75 6.6 40.18",
                    "M8.5 40 C23.2 39 21.6 34 1 34")
        for i, segment in enumerate(segments):
            shade = color if i <= level else "#435870"
            parts.append(f'<path d="{segment}" fill="none" stroke="{shade}" stroke-linecap="round" stroke-width="1.08"/>')
        end()
        if resting:
            end()
        start("trail")
        pixels = ([(18,18,1.6),(20,15,1.3),(22,19,1.1),(23,12,1.5),(25,16,1),(19,11,1)]
                  if resting else [(-15,31,1.6),(-18.5,28,1.3),(-21,32,1.1),
                                   (-22,25,1.5),(-25,29,1),(-17,24,1)])
        for x,y,size in pixels[:(1,3,6)[level]]:
            parts.append(f'<path fill="{color}" d="M{x} {y}h{size}v{size}h-{size}z"/>')
        end()
    if pose == "sprint":
        start("streaks")
        for x, y, width in [(-18,10,5),(-21,14,7),(-17,17,5)]:
            parts.append(f'<path fill="#ffc367" d="M{x} {y}h{width}v.7h-{width}z"/>')
        end()

    # Knee and ankle positions stay in ground coordinates so the planted
    # shoe moves backwards at a fixed height while the torso bobs above it.
    legs = [
        (-5,31,-9,31), (-3,31,-8,29), (1,31,-4,31), (4,30,1,32),
        (6,29,7,32), (5,30,5,34), (2,32,0,34), (-3,31,-5,34),
    ]
    # Elbow and wrist positions run opposite to the same side's foot.
    arms = [
        (0,28,4,25), (-1,28,3,26), (-4,28,0,28), (-7,27,-5,30),
        (-9,26,-10,29), (-8,27,-8,30), (-5,28,-3,30), (-2,28,1,27),
    ]

    if pose == "sprint":
        legs = [
            (-6,31,-11,29), (-4,31,-9,27), (1,31,-4,29), (5,29,2,32),
            (7,28,9,31), (6,30,6,34), (2,32,0,34), (-4,31,-6,34),
        ]
        arms = [
            (0,28,5,24), (-1,28,4,25), (-4,28,0,28), (-7,27,-5,30),
            (-10,25,-11,28), (-9,26,-9,30), (-5,28,-3,30), (-2,28,1,27),
        ]
    elif pace==1:
        legs = [
            (-3,31,-6,34), (-1,31,-4,33), (2,31,-1,32), (3,31,2,33),
            (4,31,5,34), (3,31,3,34), (1,31,0,34), (-1,31,-3,34),
        ]
        arms = [
            (-3,27,0,29), (-4,27,-1,29), (-5,27,-4,30), (-7,27,-6,30),
            (-8,27,-8,29), (-7,27,-6,30), (-5,27,-4,30), (-4,27,-2,29),
        ]

    def limb(start, joint, tip, near):
        # Fill a small three-tone pixel grid along an articulated polyline.
        cells = {}
        for (x,y),(u,v) in ((start,joint),(joint,tip)):
            steps=max(abs(x-u), abs(y-v), 1)
            for i in range(steps+1):
                a=round(x+(u-x)*i/steps)
                b=round(y+(v-y)*i/steps)
                for dx,dy in ((0,0),(-1,0),(0,-1),(1,0),(0,1)):
                    cells[a+dx,b+dy] = 's' if near else 'o'
                cells[a,b-1] = 'm' if near else 's'
        border = {(x+dx,y+dy):'d' for x,y in cells for dx,dy in ((-1,0),(1,0),(0,-1),(0,1))}
        grid={**border,**cells}
        for c in sorted(set(grid.values())):
            path=''.join(f'M{x} {y}h1v1h-1z' for (x,y),tone in grid.items() if tone==c)
            parts.append(f'<path fill="{colors[c]}" d="{path}"/>')

    if resting:
        # Reclined torso, one bent knee and one outstretched leg.
        limb((9,32), (13,26), (16,32), False)
        sprite(14,30, ".fu...\nflmm..\nfsmmms\n.uffff")
        limb((9,33), (14,34), (19,34), True)
        sprite(18,30, "..ff.\n.flws\n.flms\n.flms\nfflms\n.fttf")
        sprite(-20,32,"..ooooooooooooo\n.ollllllllllllllo\nosmmmmmmmmmmmmmmso\n.sssssssssssssss")
    elif not pace:
        for x in (-6,1):
            sprite(x,30,".dosd.\n.dmsd.\n.dood.\ndflifd\ndillms\nfttttf")

    for i in range(8 if pace > 0 else 0):
        frame(i)
        for near in (False,True):
            phase=i if near else (i+4)%8
            k,h,x,y=legs[phase]
            limb((-1 if near else 1,28), (k,h),(x,y),near)
            if pace>=2 and phase in (0,1,2):
                sprite(x-3,y-2,".ftt.\nflils\nflmmd\n.fts.\n..fd.")
            else:
                sprite(x-2,y-2,".ff...\nflwll.\nflmmls\n.ftttf" if near else
                               ".fu...\nflmm..\nfsmmms\n.uffff")
        end()

    def arms_layer(near):
        if resting:
            if near:
                limb((1,31), (5,33), (9,30), True)
                sprite(7,28, ".ctt.\ndwiil\ndillm\ndllms\n.dsd.")
            return
        if not pace:
            if near:
                sprite(-9,23,".....dood\n....dliio\n...dilmso\n..dmsosd\n.dcttfd\ndiwilmd\ndillmsd\n.dmssd")
            else:
                sprite(5,22,"dd\ndssd\n.dmod\n..dod\n..cftd\n..ilms\n..lmmd\n...dd")
            return
        for i in range(8):
            frame(i)
            a,b,x,y=arms[i if near else (i+4)%8]
            if not near:
                a,x=8+a,8+x
            limb((-5 if near else 4,24),(a,b),(x,y),near)
            sprite(x-2,y-2,".ctt.\ndwiil\ndillm\ndllms\n.dsd.")
            end()

    start("stride")
    if pose == "sprint":
        parts.append('<g transform="rotate(11 0 28)">')
    arms_layer(False)
    # Vest, utility pack and scarf
    if resting:
        parts.append('<g transform="translate(6 29) rotate(-68) translate(0 -25)">')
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
    start("scarf")
    if pose == "sprint":
        sprite(-19,19,"..yyyaaaaaaaaaaa\n.yyaaaxxxxyyaaaxx\n.aaxx....xxaaxxxr\n.xr.......rrr")
    elif pace==2:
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
    end()
    sprite(-7,20,"""
.yyyyyyyyyaaa
.aaayyyyyaaaax
..xxaaaaaaxxx
...rrrrrrr
""")
    if resting:
        end()
    arms_layer(True)
    # Ear pads, pearl shell and inset display
    if resting:
        parts.append('<g transform="translate(-7 25) rotate(-17) translate(0 -14)">')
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
    # The three eyelid shapes stay distinct with motion disabled.
    group(1,0)
    start("eyes " + eyes)
    for x in (-5,4):
        if eyes == "soft":
            # Lowered lids with a short outer corner, readable at phone size.
            sprite(x-2,14,"u...u\ncbbbc\n.fff.")
        elif eyes == "wide":
            sprite(x-2,12,".bbb.\nbbwwb\nbwwwb\nbcwbc\ncbccc\n.ttt.")
        else:
            box(x-1,13,4,5,'u')
            box(x,13,2,5,'c');box(x,13,2,3,'b');box(x,13,1,1,'w')
    end()
    box(-8,17,2,.78,'r');box(6,17,2,.78,'r')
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
    if pace>=2:
        sprite(-1,-2,"""
.ya
yaax
.ax
""")
    if resting or pose == "sprint":
        end()
    end()
    # Star, ring and diamond.
    group(9 if resting else 21 if pose == "sprint" else 16, 9 if resting else 6, .78, "star")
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
    return f'<g class="{pose}" transform="translate(725 61) scale({pitch})">'+''.join(parts)+'</g>'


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


CENTERS = tuple(((spans[0][0]+spans[0][1])/2, top+(len(spans)-1)/2)
                for top, spans in (CROWNS[i] for i in (4,5,1,0,3,2,6)))


def branch_order(item):
    """Keep colors together along branches, independent of the growth timeline."""
    x, y, _, width, height = item
    x, y = (x + width/2 - 3)/7.15, (y + height/2 - 3)/7.15
    i = min(range(len(CENTERS)), key=lambda j:
            (x-CENTERS[j][0])**2 + (y-CENTERS[j][1])**2)
    left, right = CENTERS[max(0,i-1)], CENTERS[min(len(CENTERS)-1,i+1)]
    return i, x*(right[0]-left[0]) + y*(right[1]-left[1]), x, y


def tint(buds, shares):
    """Allocate every leaf once using only coarsely rounded aggregate shares."""
    if (not isinstance(shares, (list, tuple)) or len(shares) != len(TOPICS)
            or any(type(n) is not int or n < 0 or n % 5 for n in shares) or sum(shares) != 100):
        raise ValueError("Expected five nonnegative shares in steps of five")
    leaves = sorted((leaf for stage in buds for leaf in stage), key=branch_order)
    units = [divmod(len(leaves)*s, 100) for s in shares]
    counts = [n for n, _ in units]
    priority = sorted(range(len(TOPICS)), key=lambda i: -units[i][1])
    for i in priority[:len(leaves)-sum(counts)]:
        counts[i] += 1
    palettes = (TOPICS[i][1] for i in (4, 0, 2, 1, 3) for _ in range(counts[i]))
    for leaf, palette in zip(leaves, palettes):
        leaf[2] = palette[GREENS.index(leaf[2])]


def render(count: int, style=None, shares=None) -> str:
    """Render a deterministic, self-contained SVG. Nothing is fetched by the SVG."""
    if not isinstance(count, int) or count < 0:
        raise ValueError("Expected a nonnegative contribution count")
    if style is not None:
        choices = {"pose": POSES, "eyes": ("soft", "round", "wide"),
                   "trail": ("low", "mid", "high")}
        if (not isinstance(style, dict) or "pose" not in style or
                any(k not in choices or v not in choices[k] for k, v in style.items())):
            raise ValueError("Unexpected appearance preset")
    slots, info = canopy()
    # Split full cells into smaller leaves. At high counts group units to bound file size.
    unit = 1
    while count > len(slots) * 9 * unit:
        unit *= 4
    pixels = (count + unit - 1) // unit
    height_scale = min(0.985, 0.52 + 0.48 * sqrt(count / 198))
    width_scale = min(1.24, 0.56 + 0.44 * sqrt(count / 198))
    chunks = [f"""<svg xmlns="http://www.w3.org/2000/svg" id="still" width="860" height="276" viewBox="0 0 860 276" role="img" aria-labelledby="t d">
<title id="t">Seungwan Jin · Digital Self</title>
<desc id="d">{count:,} GitHub contributions since {START_YEAR}. Each leaf represents up to {unit}. Colors estimate the project mix from commit activity.</desc>
<style>{BANNER_CSS}{growth_css()}</style>
<rect width="860" height="276" fill="#0d1117" rx="12"/>
<circle cx="23" cy="18" r="5.25" fill="#ff6b64"/>
<circle cx="41" cy="18" r="5.25" fill="#f3bd4e"/>
<circle cx="59" cy="18" r="5.25" fill="#45c559"/>
<text x="430" y="23" font-size="13" fill="#9ba9b9" text-anchor="middle">{USER} ~ zsh</text>
<text x="836" y="23" font-size="13" fill="#71df9a" text-anchor="end">{count:,} contribution{'s' if count != 1 else ''}</text>
<path stroke="#27303b" d="M0 36.5h860"/>
<g font-size="17" fill="#d3deea">
<text x="29" y="69"><tspan fill="#4ce19d">❯</tspan><tspan x="52">whoami</tspan></text>
<text x="29" y="111" font-weight="bold" font-size="41" fill="#f6f8fa" letter-spacing="-1.5">Seungwan Jin</text>
<text x="29" y="146"><tspan fill="#4ce19d">❯</tspan><tspan x="52">tree</tspan><tspan x="103" fill="#ebf2fa">digital-self/</tspan></text>
</g>"""]
    for i, (field, palette) in enumerate(TOPICS):
        branch = "└──" if i == len(TOPICS) - 1 else "├──"
        chunks.append(f'<text x="31" y="{166+i*21.5:g}" font-size="17" fill="#7290a9">{branch}<tspan x="67" fill="{palette[1]}">{field}</tspan></text>')

    def pixel(x, y, color, width=6.05, height=None, leaf=False):
        height = width if height is None else height
        tag = ' class="leaf"' if leaf else ""
        chunks.append(f'<rect{tag} x="{x:.2f}" y="{y:.2f}" width="{width:.2f}" height="{height:.2f}" rx="{min(width,height)*0.18:.2f}" fill="{color}"/>')

    if style:
        chunks.append(f'<g transform="translate({TREE_X} 136) scale(.765) translate(-654 -154)">')
    step = 7.15
    chunks.append(f'<g transform="translate(654 229.75) scale({width_scale:.4f} {height_scale:.4f})">')
    chunks.append('<g class="tree"><g transform="translate(-139 -178.75)">')
    # Group pixels into a fixed number of stages, independent of the number
    # of contributions. Use only the total, never a day-by-day playback.
    wood = [[] for _ in range(10)]
    for shade, points in WOOD.items():
        for x, y in points:
            stage = min(len(wood) - 1, int((24 - y + 0.45 * abs(x - 19)) * .41))
            wood[stage].append((x, y, shade))
    for stage, branches in enumerate(wood):
        chunks.append(f'<g class="age{stage}">')
        for x, y, shade in branches:
            pixel(x * step, y * step, shade, 6.4)
        chunks.append('</g>')
    base, extra = divmod(pixels, len(slots))
    # Distribute extra leaves across the entire crown with a stable permutation.
    order = list(range(len(slots)))
    Random(31).shuffle(order)
    buds = [[] for _ in range(GROWTH_STAGES)]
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
            # Let the lower branches bud first. Within each crown preserve the
            # existing order, growing from the branch tip out to the edges.
            first = 10 - min(3, max(0, y // 5))
            progress = (k * len(slots) + (rank if k == base else i)) / pixels
            stage = first + int((GROWTH_STAGES - first) * progress)
            buds[stage].append([x*step + 6.6*col/cols, y*step + 6.6*row/rows,
                                color, 6.05/cols, 6.05/rows])
    if shares is not None:
        tint(buds, shares)
    for stage, leaves in enumerate(buds):
        if leaves:
            chunks.append(f'<g class="age{stage}">')
            for leaf in leaves:
                pixel(*leaf, leaf=True)
            chunks.append('</g>')
    chunks.append("</g></g></g>")
    for row, color in enumerate(("#a5b8c7", "#526a7d", "#354a5e")):
        for x in range(12 + row, 27 - row):
            pixel(515+x*step, 51+(25+row)*step, color)
    for x in (15, 23):
        pixel(515+x*step, 51+28*step, "#7590a0")
    if style:
        chunks.append("</g>")
        chunks.append(robot(**style))
        for x, label, color in [(TREE_X, "work", "#7ee39e"), (725, "life", "#8adbec")]:
            chunks.append(f'<text x="{x}" y="257" text-anchor="middle" font-size="15" fill="{color}">{label}</text>')
    chunks.append("</svg>\n")
    return "\n".join(chunks)
