"""Flat vector scenes for the 13 illustrated stories, drawn by hand in SVG.

Hero scenes use a 324 x 108 canvas, card scenes 191 x 70 (from y = -8). Every scene fills its canvas.
The top-left corner holds the story number and the top-right corner the metric pill,
so nothing that matters is drawn there.
"""

import math

NAVY, RED, AMBER, TEAL = "#13233A", "#C8322B", "#F2A93B", "#2F7F86"
SKY, SEA, SAND, CREAM = "#CFE3EE", "#3E7CA6", "#E8D3A9", "#F7F4EC"
STONE, SLATE, GREEN, WHITE = "#B9B4A6", "#5C6B7E", "#5E8C61", "#FFFFFF"


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'


def circle(x, y, r, fill, extra=""):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" {extra}/>'


def shape(d, fill, extra=""):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def line(d, stroke, width, extra=""):
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def kyiv():
    out = [rect(0, 0, 324, 108, "#BFD5E3"), rect(0, 90, 324, 18, SLATE)]
    # Distant apartment blocks and the golden domes that place the scene in Kyiv.
    for x, h in ((4, 34), (30, 46), (270, 40), (298, 52)):
        out.append(rect(x, 90 - h, 22, h, "#93A9BA"))
    for x in (60, 76):
        out.append(rect(x, 66, 9, 24, "#93A9BA") + shape(f"M{x - 1} 66q5.5 -16 11 0z", AMBER))
    # Smoke rising from the struck roof.
    for x, y, r, tone in ((178, 46, 15, "#3C4654"), (168, 31, 16, "#4A5563"), (153, 22, 15, "#667180"),
                          (134, 17, 12, "#818C99"), (118, 15, 8, "#9BA5B0")):
        out.append(circle(x, y, r, tone))
    # The shopping centre, three storeys with a broken roofline.
    out.append(shape("M94 90V44H154L162 54L170 47L176 66L188 52L196 62L204 44H262V90Z", SAND))
    for row in (52, 66):
        for col in range(9):
            x = 100 + col * 18
            broken = col in (4, 5)
            out.append(rect(x, row, 12, 9, NAVY if broken else SEA))
    out.append(rect(94, 78, 168, 12, CREAM) + rect(164, 78, 28, 12, NAVY))
    out.append(rect(106, 46, 40, 5, RED))
    out.append(shape("M168 62q5 -14 11 -3q3 -12 8 1q7 -6 6 9q-12 8 -25 -7z", RED))
    out.append(shape("M176 64q3 -9 7 -2q4 -6 5 4q-7 5 -12 -2z", AMBER))
    # Rubble and a fire engine.
    out.append(shape("M150 90l10 -8l7 4l9 -7l8 11z M190 90l9 -9l13 9z", STONE))
    out.append(rect(34, 80, 42, 14, RED) + rect(62, 74, 14, 7, RED) + rect(65, 76, 8, 5, SKY))
    out.append(line("M36 77L66 68", WHITE, 2.5) + circle(44, 95, 5, NAVY) + circle(66, 95, 5, NAVY))
    out.append(line("M246 100h60 M18 102h46", "#8794A6", 2, 'stroke-dasharray="9 7"'))
    return "".join(out)


def india():
    out = [rect(0, 0, 324, 108, "#F6E3C4"), rect(0, 94, 324, 14, "#C98F63")]
    # Parliament: a domed hall behind a colonnade.
    out.append(shape("M28 56q38 -42 76 0z", "#B4623F") + rect(64, 17, 4, 12, NAVY) + shape("M68 17h13l-3 4l3 4h-13z", AMBER))
    out.append(rect(14, 56, 104, 8, "#8F4A30") + rect(18, 64, 96, 30, "#E9C9A0"))
    for x in range(22, 112, 11):
        out.append(rect(x, 64, 5, 30, "#B4623F"))
    out.append(rect(10, 92, 112, 5, "#8F4A30"))
    # The chamber: 550 seats today in navy, the 300 added seats in red (one dot is ten seats).
    seats = []
    for row, count in enumerate((11, 14, 17, 20, 23)):
        radius = 26 + row * 10.8
        for index in range(count):
            angle = math.pi - math.pi * index / (count - 1)
            seats.append((angle, 193 + radius * math.cos(angle), 94 - radius * math.sin(angle)))
    seats.sort(key=lambda seat: -seat[0])
    for index, (_, x, y) in enumerate(seats):
        out.append(circle(x, y, 3.8, NAVY if index < 55 else RED))
    out.append(shape("M183 94a10 10 0 0 1 20 0z", AMBER))
    return "".join(out)


def climate():
    out = [rect(0, 0, 324, 108, NAVY)]
    for x, y in ((18, 40), (44, 88), (70, 20), (96, 70), (250, 92), (300, 62), (282, 100), (22, 70)):
        out.append(circle(x, y, 1.3, CREAM))
    # A Pacific-centred globe with the warm tongue along the equator.
    out.append(circle(150, 56, 48, SEA))
    out.append('<clipPath id="globe"><circle cx="150" cy="56" r="48"/></clipPath><g clip-path="url(#globe)">')
    out.append('<ellipse cx="162" cy="58" rx="52" ry="17" fill="#F2A93B"/>')
    out.append('<ellipse cx="172" cy="58" rx="36" ry="11" fill="#E4572E"/>')
    out.append('<ellipse cx="180" cy="58" rx="19" ry="6" fill="#A91F1A"/>')
    out.append(shape("M102 10q22 12 14 24q14 10 2 18q-8 -8 -16 -4z M196 14q-12 14 -2 24q-4 12 8 16l8 -30z", GREEN))
    out.append(shape("M108 74q18 -6 22 8q-4 14 -14 20q-10 -12 -8 -28z M176 78q16 2 12 16l-14 8z", GREEN))
    out.append("</g>")
    out.append(line("M102 56h96", CREAM, 0.8, 'stroke-dasharray="3 3"'))
    # Thermometer running hot.
    out.append(rect(228, 34, 14, 48, CREAM, 'rx="7"') + circle(235, 86, 13, CREAM))
    out.append(circle(235, 86, 9, RED) + rect(231.5, 44, 7, 40, RED))
    for y in (42, 50, 58, 66, 74):
        out.append(line(f"M246 {y}h8", CREAM, 1.5))
    # Waves of heat.
    for x in (268, 282, 296):
        out.append(line(f"M{x} 90q-7 -10 0 -20t0 -20", AMBER, 3, 'stroke-linecap="round"'))
    return "".join(out)


def hormuz():
    out = [rect(0, -8, 191, 70, "#F3D9B1"), shape("M0 30l18 -9l15 6l22 -12l20 15z", "#B98E66"),
           rect(0, 30, 191, 32, SEA)]
    for x, y, r in ((136, 20, 9), (146, 12, 8), (130, 10, 6)):
        out.append(circle(x, y, r, "#454F5C"))
    # Tanker hull, deck pipes and bridge.
    out.append(shape("M26 30H156L146 43H40Z", NAVY) + shape("M33 39H149L146 43H40Z", RED))
    out.append(rect(36, 17, 18, 13, CREAM) + rect(39, 20, 12, 3, SEA) + rect(42, 11, 6, 6, RED))
    out.append(line("M60 27h70 M70 27v-5 M92 27v-5 M114 27v-5", CREAM, 2))
    out.append(shape("M142 34l7 -13l3 9l11 -7l-4 11l12 1l-11 6l7 8l-13 -3l-3 9l-4 -10l-9 2l7 -7z", AMBER))
    out.append(circle(151, 33, 4.5, RED))
    # A moored mine below the waterline.
    out.append(line("M172 52v10", NAVY, 1.3) + circle(172, 50, 5.5, NAVY))
    out.append(line("M172 41v18 M163 50h18 M166 44l12 12 M178 44l-12 12", NAVY, 1.4))
    out.append(line("M8 48q7 -4 14 0t14 0 M60 54q7 -4 14 0t14 0 M104 50q7 -4 14 0t14 0", "#9CC3D8", 1.4))
    return "".join(out)


def jobless():
    out = [rect(0, -8, 191, 70, "#E4ECE6"), line("M10 54H182", NAVY, 1.5)]
    heights = (40, 36, 38, 31, 33, 27, 24, 20, 16)
    for index, height in enumerate(heights):
        x = 36 + index * 14
        out.append(rect(x, 54 - height, 10, height, RED if index == len(heights) - 1 else TEAL))
    out.append(line("M38 10L74 17L102 20L152 35", NAVY, 2.2) + shape("M158 37l-11 1l5 -9z", NAVY))
    # A briefcase.
    out.append(rect(9, 34, 21, 17, NAVY, 'rx="2"') + line("M15 34v-4h9v4", NAVY, 2) + rect(9, 40, 21, 2.5, AMBER))
    out.append(circle(172, 46, 7, AMBER) + line("M172 42v8 M169 44h5 M170 48h5", NAVY, 1.3))
    return "".join(out)


def visas():
    out = [rect(0, -8, 191, 70, "#1F4E8C")]
    for index in range(12):
        angle = math.tau * index / 12
        x, y = 40 + 21 * math.cos(angle), 37 + 19 * math.sin(angle)
        out.append(shape(f"M{x:.1f} {y - 3.2:.1f}l1 2.2h2.3l-1.8 1.6l.7 2.4l-2.2 -1.4l-2.2 1.4l.7 -2.4l-1.8 -1.6h2.3z", AMBER))
    # An open passport with a refusal stamp.
    out.append(rect(78, 9, 46, 48, CREAM) + rect(125, 9, 46, 48, CREAM) + line("M124.5 9v48", STONE, 1.5))
    out.append(rect(84, 16, 16, 19, STONE) + circle(92, 22, 4, SLATE) + shape("M85 35q7 -13 14 0z", SLATE))
    out.append(line("M104 19h15 M104 26h15 M104 33h11 M84 42h35 M84 49h28", SLATE, 2))
    out.append('<g transform="rotate(-14 148 33)">' + circle(148, 33, 17, "none", f'stroke="{RED}" stroke-width="3"') +
               line("M136 45L160 21", RED, 3.5) + "</g>")
    return "".join(out)


def court():
    out = [rect(0, -8, 191, 70, "#E7E0F0"), rect(0, 55, 191, 7, SLATE)]
    out.append(shape("M38 21L82 5L126 21Z", NAVY) + rect(40, 21, 84, 5, SLATE) + rect(42, 26, 80, 25, CREAM))
    for x in range(47, 120, 14):
        out.append(rect(x, 26, 7, 25, STONE))
    out.append(rect(36, 51, 92, 4, NAVY) + circle(82, 15, 3.5, AMBER))
    # Scales of justice.
    out.append(line("M155 20v31 M139 24h32 M148 52h14", NAVY, 2.4))
    out.append(line("M139 24l-6 14 M139 24l6 14 M171 24l-6 14 M171 24l6 14", NAVY, 1))
    out.append(shape("M132 38h14q-7 9 -14 0z M164 38h14q-7 9 -14 0z", AMBER) + circle(155, 20, 3, RED))
    # A gavel.
    out.append('<g transform="rotate(-32 20 40)">' + rect(8, 31, 22, 10, "#8F4A30", 'rx="2"') +
               rect(17, 41, 4, 17, "#8F4A30") + "</g>")
    return "".join(out)


def gaza():
    out = [rect(0, -8, 191, 70, "#8D9DB0")]
    for x, y, r in ((52, 6, 11), (66, 2, 13), (82, 7, 10), (118, 3, 12), (132, 8, 9)):
        out.append(circle(x, y, r, "#5C6B7E"))
    for x in range(6, 190, 13):
        out.append(line(f"M{x} {18 + x % 17}l-4 9", "#E6EEF5", 1.4))
    for x, w, tone in ((12, 48, CREAM), (70, 56, SAND), (136, 44, CREAM)):
        out.append(shape(f"M{x} 52L{x + w / 2} 24L{x + w} 52Z", tone))
        out.append(shape(f"M{x + w / 2 - 7} 52L{x + w / 2} 33L{x + w / 2 + 7} 52Z", NAVY))
        out.append(line(f"M{x + w / 2} 24L{x - 4} 52 M{x + w / 2} 24L{x + w + 4} 52", "#44505F", 0.9))
    out.append(shape("M0 49q12 -5 24 0t24 0t24 0t24 0t24 0t24 0t24 0t23 0V62H0Z", "#7C6A52"))
    out.append(line("M10 57h24 M64 55h30 M128 58h34", SAND, 1.4))
    return "".join(out)


def nepal():
    out = [rect(0, -8, 191, 70, SKY)]
    out.append(shape("M0 46L38 10L66 40L100 4L142 44L166 22L191 44V62H0Z", "#7C8DA3"))
    out.append(shape("M29 19L38 10L48 21L41 19L36 23Z M89 16L100 4L113 17L104 14L99 19L95 14Z M158 29L166 22L175 31L167 28Z", WHITE))
    out.append(shape("M0 46q40 -10 96 -2t95 -4V62H0Z", GREEN))
    # The flood: a brown torrent pouring down the valley.
    out.append(shape("M92 34q10 6 0 10q-22 8 -34 18H148q-14 -14 -42 -19q-6 -4 -9 -9z", "#9A6B43"))
    out.append(line("M84 55q10 -4 20 0t20 0 M90 47q7 -3 14 0", "#D9B58C", 1.4))
    for x, y in ((22, 44), (146, 45), (112, 52)):
        out.append(rect(x, y, 17, 10, CREAM) + shape(f"M{x - 2} {y}l10.5 -8l10.5 8z", RED) + rect(x + 6, y + 4, 4, 6, NAVY))
    return "".join(out)


def ecowas():
    out = [rect(0, -8, 191, 70, "#DDEBD9"), rect(0, 55, 191, 7, "#8FA77F")]
    # Assembly building.
    out.append(shape("M14 28q32 -28 64 0z", GREEN) + rect(10, 28, 72, 5, NAVY) + rect(14, 33, 64, 22, CREAM))
    for x in range(19, 76, 11):
        out.append(rect(x, 33, 4, 22, SLATE))
    out.append(line("M46 14V3", NAVY, 1.4) + shape("M46 3h12v7H46z", AMBER))
    # Coin stacks that fall short of the line they should reach.
    for index, count in enumerate((6, 4, 2)):
        x = 106 + index * 28
        for coin in range(count):
            out.append(rect(x, 50 - coin * 6, 21, 5, AMBER, 'rx="2.5" stroke="#9C6A12" stroke-width="0.8"'))
    out.append(line("M100 16H186", RED, 1.8, 'stroke-dasharray="5 3"'))
    out.append(line("M172 21v17", RED, 2.4) + shape("M166 36h12l-6 8z", RED))
    return "".join(out)


def brazil():
    out = [rect(0, -8, 191, 70, "#BEE0E8"), rect(0, 48, 191, 14, GREEN), rect(0, 54, 191, 8, SEA)]
    # Brasilia's National Congress: platform, Senate dome, Chamber bowl and twin towers.
    out.append(rect(18, 42, 150, 7, CREAM, f'stroke="{NAVY}" stroke-width="1"'))
    out.append(shape("M30 42q22 -26 44 0z", CREAM, f'stroke="{NAVY}" stroke-width="1.2"'))
    out.append(shape("M112 30h50q-6 13 -25 13t-25 -13z", CREAM, f'stroke="{NAVY}" stroke-width="1.2"'))
    for x in (82, 95):
        out.append(rect(x, 6, 10, 36, CREAM, f'stroke="{NAVY}" stroke-width="1.2"'))
        for y in range(11, 40, 5):
            out.append(line(f"M{x + 2} {y}h6", SEA, 1.6))
    out.append(line("M92 24h3", NAVY, 3))
    out.append(circle(172, 38, 9, "#FFD54A") + line("M10 48V26", NAVY, 1.4) + shape("M10 26h17v11H10z", "#1E8F4E") +
               shape("M18.5 27.5l7 4l-7 4l-7 -4z", "#FFD54A"))
    return "".join(out)


def sydney():
    out = [rect(0, -8, 191, 70, "#F6B04E"), circle(70, 28, 23, "#E4572E", 'opacity="0.35"'), circle(70, 28, 16, "#D83A25")]
    # Harbour Bridge arch on the horizon, western suburbs roofs in front.
    out.append(line("M96 46q34 -44 70 0 M92 40h80", NAVY, 2.2))
    for x in range(104, 162, 9):
        top = 46 - 44 * 2 * ((x - 96) / 70) * (1 - (x - 96) / 70)
        out.append(line(f"M{x} {top:.1f}V40", NAVY, 1))
    out.append(rect(0, 50, 191, 12, "#8F4A30"))
    for x in (6, 34, 62, 122, 150):
        out.append(rect(x, 47, 22, 11, CREAM) + shape(f"M{x - 3} 47l14 -9l14 9z", NAVY))
    # Thermometer.
    out.append(rect(176, 24, 8, 26, WHITE, 'rx="4"') + circle(180, 52, 7, WHITE) + circle(180, 52, 5, RED) +
               rect(178, 29, 4, 22, RED))
    return "".join(out)


def clipper():
    out = [rect(0, -8, 191, 70, "#0B1526")]
    for x, y in ((26, 14), (48, 40), (66, 8), (118, 12), (178, 38), (162, 56), (132, 50), (96, 56)):
        out.append(circle(x, y, 1.1, CREAM))
    out.append(circle(2, 72, 38, SEA) + shape("M0 38q12 2 16 12q8 4 9 12H0z", GREEN))
    out.append(line("M24 46Q70 18 92 28 M128 30Q152 28 165 20", AMBER, 1.6, 'stroke-dasharray="4 3"'))
    # The spacecraft: long solar wings, body and dish.
    for x in (68, 118):
        out.append(rect(x, 27, 34, 13, "#3B5BA5", f'stroke="{CREAM}" stroke-width="0.8"'))
        for step in range(1, 4):
            out.append(line(f"M{x + step * 8.5} 27v13", CREAM, 0.6))
    out.append(rect(102, 22, 16, 24, AMBER) + shape("M99 22q11 -17 22 0z", CREAM) + line("M110 14v-7 M110 46v9", CREAM, 1.2))
    # Jupiter ahead.
    out.append(circle(176, 23, 10, "#D9A66B") + line("M167 19h18 M166 25h20", "#9B6A45", 2.2) + circle(180, 27, 2, RED))
    return "".join(out)


# Story number -> (scene, canvas width, canvas height)
SCENES = {
    1: (kyiv, 324, 108), 2: (india, 324, 108), 3: (climate, 324, 108),
    4: (hormuz, 191, 62), 5: (jobless, 191, 62), 6: (visas, 191, 62), 7: (court, 191, 62),
    8: (gaza, 191, 62), 9: (nepal, 191, 62), 10: (ecowas, 191, 62), 11: (brazil, 191, 62),
    12: (sydney, 191, 62), 13: (clipper, 191, 62),
}


def scene(number):
    draw, width, height = SCENES[number]
    top = 0 if width == 324 else -8
    return (f'<svg viewBox="0 {top} {width} {height - top}" preserveAspectRatio="xMidYMid slice" '
            f'aria-hidden="true">{draw()}</svg>')
