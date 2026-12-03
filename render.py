"""Draw the world map into broadsheet.html, check the layout and render the PNGs.

Setup: npm install --ignore-scripts --no-package-lock
       pip install playwright pillow && playwright install chromium
"""

import csv
import json
import math
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
SIZE = 1024
SCALE = 2
MAP_WIDTH, MAP_HEIGHT = 928, 262
NORTH, SOUTH = 74.0, -56.5
# The map may be widened this much beyond true Natural Earth proportions to fill its band.
MAX_STRETCH = 1.25

# Countries named by a pin are tinted.
FOCUS = {"Ukraine", "United States of America", "Australia", "Saudi Arabia",
         "South Korea", "China", "Nigeria", "India", "Brazil", "South Africa", "Spain"}

# number: (longitude, latitude, pin offset in map pixels from that point)
PINS = {
    1: (30.5, 50.4, 14, -12),    # Kyiv
    2: (-98.0, 39.0, 0, 0),      # United States
    3: (150.9, -33.8, 24, 0),    # western Sydney
    4: (46.7, 24.7, 10, 24),     # Riyadh
    5: (127.0, 37.5, 34, 4),     # Seoul
    6: (117.2, 39.1, -8, -30),   # Tianjin
    7: (7.5, 9.1, -14, 18),      # Abuja, ECOWAS seat
    8: (0.0, 0.0, 0, 0),         # placed on the flyby arc below
    9: (77.2, 28.6, 0, 6),       # New Delhi
    10: (-47.9, -15.8, 0, 0),    # Brasilia
    11: (28.2, -25.7, 0, 0),     # Pretoria
    12: (-3.7, 40.4, -20, -8),   # Madrid
}


def natural_earth(lon, lat):
    """Natural Earth projection, in radians on the unit sphere."""
    lam, phi = math.radians(lon), math.radians(lat)
    p2 = phi * phi
    p4 = p2 * p2
    x = lam * (0.8707 - 0.131979 * p2 + p4 * (-0.013791 + p4 * (0.003971 * p2 - 0.001529 * p4)))
    y = phi * (1.007226 + p2 * (0.015085 + p4 * (-0.044475 + 0.028874 * p2 - 0.005916 * p4)))
    return x, y


def project(lon, lat):
    """Longitude and latitude to map pixels."""
    top = natural_earth(0, NORTH)[1]
    bottom = natural_earth(0, SOUTH)[1]
    scale = MAP_HEIGHT / (top - bottom)
    stretch = min(MAX_STRETCH, MAP_WIDTH / (2 * natural_earth(180, 0)[0] * scale))
    x, y = natural_earth(lon, lat)
    return MAP_WIDTH / 2 + x * scale * stretch, (top - y) * scale


def path(points, close=False):
    pairs = " L".join("{:.1f} {:.1f}".format(*project(*point)) for point in points)
    return "M" + pairs + ("Z" if close else "")


def country_paths():
    """Decode the TopoJSON countries into (name, SVG path) pairs."""
    topology = json.loads((ROOT / "node_modules/world-atlas/countries-110m.json").read_text())
    (sx, sy), (tx, ty) = topology["transform"]["scale"], topology["transform"]["translate"]
    arcs = []
    for arc in topology["arcs"]:
        x = y = 0
        points = []
        for dx, dy in arc:
            x, y = x + dx, y + dy
            points.append((x * sx + tx, y * sy + ty))
        arcs.append(points)

    def ring(indexes):
        points = []
        for index in indexes:
            part = arcs[index] if index >= 0 else arcs[~index][::-1]
            points.extend(part[1:] if points else part)
        # Unwrap rings that cross the antimeridian so they do not streak across the map.
        longitudes = [lon for lon, _ in points]
        if max(longitudes) - min(longitudes) > 180:
            east = sum(lon > 0 for lon in longitudes) > len(longitudes) / 2
            points = [(180.0 if east and lon < 0 else -180.0 if not east and lon > 0 else lon, lat)
                      for lon, lat in points]
        return points

    for geometry in topology["objects"]["countries"]["geometries"]:
        name = geometry["properties"]["name"]
        if name == "Antarctica":
            continue
        polygons = geometry["arcs"] if geometry["type"] == "MultiPolygon" else [geometry["arcs"]]
        yield name, "".join(path(ring(indexes), close=True) for polygon in polygons for indexes in polygon)


def draw_map():
    parts = [f'<svg viewBox="0 0 {MAP_WIDTH} {MAP_HEIGHT}">']
    # Latitude and longitude rules.
    for lat in (-40, -20, 0, 20, 40, 60):
        width = 1.4 if lat == 0 else 0.8
        parts.append(f'<path d="{path([(lon, lat) for lon in range(-180, 181, 5)])}" '
                     f'stroke="#D5CFC0" stroke-width="{width}"/>')
    for lon in range(-150, 151, 30):
        parts.append(f'<path d="{path([(lon, lat) for lat in range(int(SOUTH), int(NORTH) + 1, 4)])}" '
                     'stroke="#DFD9CB" stroke-width="0.8"/>')
    found = set()
    for name, outline in country_paths():
        fill = "#E49A8F" if name in FOCUS else "#C9C2B0"
        found.add(name)
        parts.append(f'<path d="{outline}" fill="{fill}" stroke="#F6F3EA" stroke-width="0.7"/>')
    if FOCUS - found:
        raise ValueError(f"Countries missing from the atlas: {FOCUS - found}")

    # Europa Clipper's swing past Earth, drawn schematically over the empty eastern Pacific.
    start, bend, end = project(-150, -38), project(-112, -24), project(-142, 8)
    parts.append('<path d="M{:.1f} {:.1f} Q{:.1f} {:.1f} {:.1f} {:.1f}" stroke="#C83228" '
                 'stroke-width="2.6" stroke-dasharray="2 7"/>'.format(*start, *bend, *end))
    x, y = end
    parts.append(f'<path d="M{x + 1:.1f} {y + 13:.1f} L{x:.1f} {y:.1f} L{x + 13:.1f} {y + 3:.1f}" '
                 'stroke="#C83228" stroke-width="2.6"/>')

    # Pin 8 sits on the trajectory itself.
    mid = [0.25 * a + 0.5 * b + 0.25 * c for a, b, c in zip(start, bend, end)]
    for number, (lon, lat, dx, dy) in PINS.items():
        x, y = tuple(mid) if number == 8 else project(lon, lat)
        px, py = x + dx, y + dy
        if dx or dy:
            parts.append(f'<path d="M{x:.1f} {y:.1f} L{px:.1f} {py:.1f}" stroke="#16181B" stroke-width="1.8"/>'
                         f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="#16181B"/>')
        parts.append(f'<circle class="marker" cx="{px:.1f}" cy="{py:.1f}" r="15" fill="#C83228" '
                     'stroke="#F6F3EA" stroke-width="2.5"/>'
                     f'<text x="{px:.1f}" y="{py + 6.8:.1f}" text-anchor="middle" fill="#fff" '
                     f'font-family="Franklin" font-weight="800" font-size="19">{number}</text>')
    parts.append("</svg>")
    return "".join(parts)


LAYOUT_CHECK = """
() => {
    const problems = [];
    const all = selector => [...document.querySelectorAll(selector)];
    const box = element => element.getBoundingClientRect();
    const overlaps = (a, b, slack = 0.5) => a.left < b.right - slack && a.right > b.left + slack &&
        a.top < b.bottom - slack && a.bottom > b.top + slack;
    for (const font of ['700 20px Newsreader', '500 20px Franklin', '800 20px Franklin'])
        if (!document.fonts.check(font)) problems.push('Font not loaded: ' + font);
    if ([...document.fonts].some(face => face.status !== 'loaded')) problems.push('A font face failed to load');

    const headline = document.querySelector('h1');
    const words = headline.textContent.trim().split(/\\s+/).length;
    if (words > 9) problems.push('Headline has ' + words + ' words');
    if (headline.scrollWidth > headline.clientWidth || box(headline).height > 50) problems.push('Headline exceeds one line');
    const deck = document.querySelector('.deck');
    if (deck.scrollWidth > deck.clientWidth || box(deck).height > 24) problems.push('Deck exceeds one line');
    if (all('.kpi').length !== 3 || all('.item').length !== 30) problems.push('Card count');
    for (const item of all('.item'))
        if (box(item.querySelector('p')).height > 35) problems.push('Wire item over two lines: ' + item.textContent);
    if (all('.marker').length !== 12) problems.push('Pin count');

    // Every run of text stays inside the 48px margin and inside its own panel, on the intended lines.
    const walker = document.createTreeWalker(document.querySelector('main'), NodeFilter.SHOW_TEXT);
    const runs = [];
    while (walker.nextNode()) {
        const node = walker.currentNode, parent = node.parentElement;
        if (!node.textContent.trim() || parent.closest('svg')) continue;
        const range = new Range();
        range.selectNodeContents(node);
        const rects = [...range.getClientRects()];
        const panel = box(parent.closest('.kpi, .item, .masthead, .wirehead, footer, main'));
        for (const r of rects) {
            if (r.left < 47 || r.right > 977 || r.top < 40 || r.bottom > 977)
                problems.push('Outside the margin: ' + node.textContent);
            if (r.left < panel.left - 1 || r.right > panel.right + 1 || r.bottom > panel.bottom + 1)
                problems.push('Outside its panel: ' + node.textContent);
        }
        if (parent.closest('.kpi, .masthead, .wirehead, footer, b, i') && rects.length > 1)
            problems.push('Unplanned wrap: ' + node.textContent);
        runs.push(...rects.map(r => ({r, text: node.textContent, parent})));
    }
    for (let i = 0; i < runs.length; ++i)
        for (let j = i + 1; j < runs.length; ++j)
            // Serif line boxes are taller than their leading, so lines of one block may touch.
            if (runs[i].parent !== runs[j].parent && !(runs[i].parent.closest('.item') &&
                    runs[i].parent.closest('.item') === runs[j].parent.closest('.item')) && overlaps(runs[i].r, runs[j].r, 2))
                problems.push('Text collision: ' + runs[i].text + ' / ' + runs[j].text);

    for (const figure of all('.figure'))
        if (box(figure.querySelector('.number')).right + 8 > box(figure.querySelector('svg')).left)
            problems.push('Number crowds its icon: ' + figure.textContent.trim());
    const markers = all('.marker').map(box), atlas = box(document.querySelector('.atlas'));
    for (let i = 0; i < markers.length; ++i) {
        const m = markers[i];
        if (m.left < atlas.left || m.right > atlas.right || m.top < atlas.top || m.bottom > atlas.bottom)
            problems.push('Pin outside map: ' + (i + 1));
        for (let j = i + 1; j < markers.length; ++j)
            if (overlaps(m, markers[j])) problems.push('Pins collide: ' + (i + 1) + '/' + (j + 1));
    }
    const blocks = all('.masthead, h1, .deck, .kpis, .atlas, .wire, footer').map(box);
    for (let i = 1; i < blocks.length; ++i)
        if (blocks[i].top < blocks[i - 1].bottom - 0.5) problems.push('Section ' + i + ' overlaps the one above');
    if (blocks.at(-1).bottom > 976.5) problems.push('Page overflows: ' + blocks.at(-1).bottom);
    return problems;
}
"""


def check_sources(headlines):
    """Every wire headline has its own row in sources.csv, and the three cards have theirs."""
    with open(ROOT / "sources.csv", newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    claims = [row["Printed claim"] for row in rows if row["Section"] == "Wire"]
    problems = [f"No source row for: {text}" for text in headlines if text not in claims]
    problems += [f"Source row not printed: {text}" for text in claims if text not in headlines]
    if len(rows) - len(claims) != 3:
        problems.append("sources.csv needs three card rows")
    return problems


def render():
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    template = (ROOT / "broadsheet.html").read_text(encoding="utf-8")
    page_file = build / "page.html"
    page_file.write_text(template.replace("<head>", '<head>\n<base href="../">').replace("{{MAP}}", draw_map()),
                         encoding="utf-8")
    large = ROOT / "broadsheet-2048.png"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": SIZE, "height": SIZE}, device_scale_factor=SCALE)
        page.goto(page_file.as_uri())
        page.evaluate("document.fonts.ready")
        problems = page.evaluate(LAYOUT_CHECK)
        problems += check_sources(page.eval_on_selector_all(".item .head", "nodes => nodes.map(n => n.textContent)"))
        page.screenshot(path=str(large))
        browser.close()

    # The contest caps entries at 1024 pixels, so supersample down from the 2x render.
    entry = ROOT / "entry.png"
    with Image.open(large) as image:
        image.convert("RGB").resize((SIZE, SIZE), Image.Resampling.LANCZOS).save(entry, optimize=True)
    if entry.stat().st_size > 1024**2:
        problems.append("entry.png exceeds 1 MiB")
    for output in (large, entry):
        with Image.open(output) as image:
            print(f"{output.name}: {image.width} x {image.height}, {output.stat().st_size:,} bytes")
    if problems:
        raise SystemExit("Layout problems:\n" + "\n".join(problems))
    print("Layout checks passed")


if __name__ == "__main__":
    render()
