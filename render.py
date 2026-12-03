"""Build the front page from sources.csv, check the layout and render the PNGs.

Every printed story comes from sources.csv, so the page and the source list cannot drift apart.

Setup: npm install --ignore-scripts --no-package-lock
       pip install playwright pillow && playwright install chromium
"""

import csv
import html
import json
import math
from datetime import date
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from art import scene

ROOT = Path(__file__).resolve().parent
SIZE = 1024
SCALE = 2
EDITION_DAY = date(2026, 12, 3)
CUTOFF = "16:35"
MAP_WIDTH, MAP_HEIGHT = 392, 206
NORTH, SOUTH = 80.0, -57.0
# The map may be widened this much beyond true Natural Earth proportions to fill its panel.
MAX_STRETCH = 1.2
STATUSES = {"CONFIRMED", "OFFICIAL", "REPORTED"}

# Countries tinted because a numbered story happens in them.
FOCUS = {"Ukraine", "India", "Iran", "United States of America", "Belgium", "South Korea", "Nepal",
         "Nigeria", "Brazil", "Australia"}

# Pin offsets in map pixels, to pull apart places that sit close together.
OFFSETS = {1: (9, -17), 2: (-5, 22), 4: (-3, 19), 6: (-14, -15), 7: (13, -14), 8: (-14, 15), 9: (15, -15)}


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


def draw_map(stories):
    parts = [f'<svg viewBox="0 0 {MAP_WIDTH} {MAP_HEIGHT}">']
    parts.append(f'<path d="{path([(lon, 0) for lon in range(-180, 181, 5)])}" fill="none" stroke="#B9CCD8" '
                 'stroke-width="0.8" stroke-dasharray="3 3"/>')
    found = set()
    for name, outline in country_paths():
        found.add(name)
        fill = "#E8A59B" if name in FOCUS else "#BDB6A3"
        parts.append(f'<path d="{outline}" fill="{fill}" stroke="#F7F4EC" stroke-width="0.4"/>')
    if FOCUS - found:
        raise ValueError(f"Countries missing from the atlas: {FOCUS - found}")
    for row in stories:
        number = int(row["Number"])
        if row["Slot"] == "list":
            continue
        x, y = project(float(row["Lon"]), float(row["Lat"]))
        dx, dy = OFFSETS.get(number, (0, 0))
        px, py = x + dx, y + dy
        if dx or dy:
            parts.append(f'<path d="M{x:.1f} {y:.1f} L{px:.1f} {py:.1f}" stroke="#13233A" stroke-width="1"/>'
                         f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.8" fill="#13233A"/>')
        parts.append(f'<circle class="marker" cx="{px:.1f}" cy="{py:.1f}" r="8" fill="#C8322B" '
                     'stroke="#FFFFFF" stroke-width="1.4"/>'
                     f'<text x="{px:.1f}" y="{py + 3.3:.1f}" text-anchor="middle" fill="#fff" '
                     f'font-family="Franklin" font-weight="800" font-size="9.5">{number}</text>')
    parts.append("</svg>")
    return "".join(parts)


def card(row):
    number = int(row["Number"])
    text = {key: html.escape(value) for key, value in row.items()}
    status = text["Status"].lower()
    return (f'<article class="card {"hero" if row["Slot"] == "hero" else "medium"}" data-number="{number}">'
            f'<div class="art">{scene(number)}<span class="num">{number}</span>'
            f'<span class="metric">{text["Metric"]}</span></div>'
            f'<div class="body"><div class="tag">{text["Tag"]}</div>'
            f'<h2>{text["Printed claim"]}</h2><p>{text["Deck"]}</p>'
            f'<div class="foot"><span class="source">{text["Source"]}</span>'
            f'<span class="status {status}">{text["Status"]}</span></div></div></article>')


def list_item(row):
    text = {key: html.escape(value) for key, value in row.items()}
    return (f'<div class="item" data-number="{text["Number"]}"><span class="n">{text["Number"]}</span>'
            f'<p><span class="head">{text["Printed claim"]}</span> '
            f'<small class="{text["Status"].lower()}">{text["Source"]}</small></p></div>')


def excluded_strip(rows):
    days = {}
    for row in rows:
        days.setdefault(date.fromisoformat(row["Date"]), []).append(html.escape(row["Printed claim"]))
    return "".join(f'<span><b>{day.day} {day:%b}</b> {"; ".join(claims)}</span>' for day, claims in sorted(days.items()))


def read_csv(name):
    with open(ROOT / name, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def check_sources(stories, excluded):
    """Thirty-one stories, numbered in order, each with a source, a status and a link."""
    problems = []
    if [row["Number"] for row in stories] != [str(number) for number in range(1, 32)]:
        problems.append("sources.csv must hold stories 1 to 31 in order")
    slots = [row["Slot"] for row in stories]
    if slots != ["hero"] * 3 + ["card"] * 10 + ["list"] * 18:
        problems.append("Slots must be 3 heroes, 10 cards, 18 list items")
    for row in stories:
        needed = ["Tag", "Printed claim", "Source", "Date basis", "How checked", "URL"]
        needed += [] if row["Slot"] == "list" else ["Deck", "Metric", "Lon", "Lat"]
        problems += [f'Story {row["Number"]} lacks {field}' for field in needed if not row[field]]
        if row["Status"] not in STATUSES:
            problems.append(f'Story {row["Number"]} has status {row["Status"]!r}')
        if not row["URL"].startswith("https://"):
            problems.append(f'Story {row["Number"]} has no https link')
    if len({row["Printed claim"] for row in stories}) != len(stories):
        problems.append("Two stories share a headline")
    problems += [f'Excluded event is not before the edition day: {row["Printed claim"]}'
                 for row in excluded if date.fromisoformat(row["Date"]) >= EDITION_DAY]
    return problems


LAYOUT_CHECK = """
() => {
    const problems = [];
    const all = selector => [...document.querySelectorAll(selector)];
    const box = element => element.getBoundingClientRect();
    const overlaps = (a, b, slack) => a.left < b.right - slack && a.right > b.left + slack &&
        a.top < b.bottom - slack && a.bottom > b.top + slack;
    if ([...document.fonts].some(face => face.status !== 'loaded')) problems.push('A font face failed to load');
    const counts = {'.kpi': 6, '.card.hero': 3, '.card.medium': 10, '.item': 18, '.marker': 13, '.card svg': 13};
    for (const [selector, expected] of Object.entries(counts))
        if (all(selector).length !== expected) problems.push(selector + ': ' + all(selector).length);
    const numbers = all('[data-number]').map(e => Number(e.dataset.number));
    if (numbers.some((value, index) => value !== index + 1)) problems.push('Story numbers out of order: ' + numbers);

    const lines = element => {
        const range = new Range();
        range.selectNodeContents(element);
        return new Set([...range.getClientRects()].map(r => Math.round(r.top))).size;
    };
    const limit = (selector, most) => {
        for (const element of all(selector))
            if (lines(element) > most) problems.push(selector + ' over ' + most + ' lines: ' + element.textContent);
    };
    limit('h1', 1); limit('.deck', 1); limit('.hero h2', 2); limit('.hero p', 2);
    limit('.card.medium h2', 3); limit('.card.medium p', 3); limit('.tag', 1); limit('.source', 1);
    for (const item of all('.item p'))
        if (box(item).height > 24) problems.push('List item over two lines: ' + item.textContent);

    // Nothing is clipped: no box holds more than it can show.
    for (const element of all('header, .numbers, .kpi, .card, .body, .panel, .list, .item, .datecheck, .legend, .caption'))
        if (element.scrollHeight > element.clientHeight + 1 || element.scrollWidth > element.clientWidth + 1)
            problems.push('Overflow in ' + element.className + ': ' + element.textContent.trim().slice(0, 60));

    const walker = document.createTreeWalker(document.querySelector('main'), NodeFilter.SHOW_TEXT);
    const runs = [];
    const holders = 'header, .kpi, .numbers, .metric, .num, .body, .item, .caption, .panel, .datecheck, .legend';
    while (walker.nextNode()) {
        const node = walker.currentNode, parent = node.parentElement;
        if (!node.textContent.trim() || parent.closest('svg')) continue;
        const range = new Range();
        range.selectNodeContents(node);
        const holder = box(parent.closest(holders));
        for (const r of range.getClientRects()) {
            if (r.left < 0 || r.right > 1024 || r.top < 0 || r.bottom > 1024.5)
                problems.push('Off the page: ' + node.textContent);
            if (r.left < holder.left - 1 || r.right > holder.right + 1 || r.bottom > holder.bottom + 1.5)
                problems.push('Outside its box: ' + node.textContent);
            runs.push({r, parent, text: node.textContent});
        }
    }
    for (let i = 0; i < runs.length; ++i)
        for (let j = i + 1; j < runs.length; ++j) {
            const a = runs[i], b = runs[j];
            // Line boxes of one paragraph or headline are taller than their leading.
            const block = e => e.closest('h1, h2, p, .kpi span, .kpi strong');
            if (a.parent === b.parent || (block(a.parent) && block(a.parent) === block(b.parent))) continue;
            if (overlaps(a.r, b.r, 2)) problems.push('Text collision: ' + a.text + ' / ' + b.text);
        }

    for (const art of all('.art'))
        if (overlaps(box(art.querySelector('.num')), box(art.querySelector('.metric')), 0))
            problems.push('Number meets metric pill: ' + art.textContent);
    const markers = all('.marker').map(box), atlas = box(document.querySelector('.atlas'));
    markers.forEach((m, i) => {
        if (m.left < atlas.left || m.right > atlas.right || m.top < atlas.top || m.bottom > atlas.bottom)
            problems.push('Pin outside map: ' + (i + 1));
        markers.slice(i + 1).forEach((other, j) => {
            if (overlaps(m, other, 0.5)) problems.push('Pins collide: ' + (i + 1) + '/' + (i + j + 2));
        });
    });
    const stack = all('header, .numbers, .heroes, .first, .second, .mappanel, .datecheck, .legend').map(box);
    for (let i = 1; i < stack.length; ++i)
        if (stack[i].top < stack[i - 1].bottom - 0.5) problems.push('Section ' + i + ' overlaps the one above');
    return problems;
}
"""


def build_page(stories, excluded):
    cards = [card(row) for row in stories if row["Slot"] != "list"]
    slots = {
        "HEROES": "".join(cards[:3]),
        "FIRST": "".join(cards[3:8]),
        "SECOND": "".join(cards[8:]),
        "MAP": draw_map(stories),
        "LIST": "".join(list_item(row) for row in stories if row["Slot"] == "list"),
        "EXCLUDED": excluded_strip(excluded),
        "CUTOFF": CUTOFF,
    }
    page = (ROOT / "broadsheet.html").read_text(encoding="utf-8").replace("<head>", '<head>\n<base href="../">')
    for name, value in slots.items():
        page = page.replace("{{" + name + "}}", value)
    return page


def render():
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    stories, excluded = read_csv("sources.csv"), read_csv("excluded.csv")
    problems = check_sources(stories, excluded)
    page_file = build / "page.html"
    page_file.write_text(build_page(stories, excluded), encoding="utf-8")
    large = ROOT / "broadsheet-2048.png"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": SIZE, "height": SIZE}, device_scale_factor=SCALE)
        page.goto(page_file.as_uri())
        page.evaluate("document.fonts.ready")
        problems += page.evaluate(LAYOUT_CHECK)
        page.screenshot(path=str(large))
        browser.close()

    # The contest caps entries at 1024 pixels, so supersample down from the 2x render.
    entry = ROOT / "entry.png"
    with Image.open(large) as image:
        small = image.convert("RGB").resize((SIZE, SIZE), Image.Resampling.LANCZOS)
        small.save(entry, optimize=True)
        small.resize((300, 300), Image.Resampling.LANCZOS).save(build / "thumb-300.png")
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
