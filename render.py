"""Check the HTML edition and regenerate both PNGs with offline Chromium."""

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
SIZE = 1024

LAYOUT_CHECK = """
() => {
    const problems = [];
    const sheet = document.querySelector('main');
    const cards = [...sheet.querySelectorAll('article')];
    const bounds = element => element.getBoundingClientRect();
    const within = (inner, outer) =>
        inner.left >= outer.left - 1 && inner.right <= outer.right + 1 &&
        inner.top >= outer.top - 1 && inner.bottom <= outer.bottom + 1;
    const intersects = (a, b) =>
        a.left < b.right - 1 && b.left < a.right - 1 &&
        a.top < b.bottom - 1 && b.top < a.bottom - 1;

    if (cards.length !== 8 || sheet.querySelectorAll('.hero').length !== 1)
        problems.push('Expected one hero and seven supporting cards');
    if (sheet.querySelector('img, svg image, canvas'))
        problems.push('Unexpected raster artwork');
    if (/29 NOV|30 NOV|01 DEC|02 DEC|Excluded pre-Dec/i.test(sheet.innerText))
        problems.push('Excluded-events copy found');

    const panels = [sheet.querySelector('header'), ...cards, sheet.querySelector('footer')];
    const desktop = innerWidth === 1024;
    if (desktop && (bounds(sheet).width !== 1024 || bounds(sheet).height !== 1024))
        problems.push('Expected a 1024 × 1024 sheet');
    if (document.documentElement.scrollWidth > innerWidth)
        problems.push('Horizontal page overflow');

    for (const [index, panel] of panels.entries()) {
        const outer = bounds(panel);
        if (!within(outer, bounds(sheet))) problems.push('Panel outside sheet: ' + panel.id);
        if (panels.slice(index + 1).some(other => intersects(outer, bounds(other))))
            problems.push('Overlapping panel: ' + panel.id);

        const art = panel.querySelectorAll('svg');
        if (panel.tagName === 'ARTICLE' && art.length !== 1)
            problems.push('Expected one illustration in ' + panel.id);
        const walker = document.createTreeWalker(panel, NodeFilter.SHOW_TEXT);
        while (walker.nextNode()) {
            const node = walker.currentNode;
            if (!node.textContent.trim() || node.parentElement.closest('svg')) continue;
            const range = new Range();
            range.selectNodeContents(node);
            for (const box of range.getClientRects()) {
                if (!within(box, outer)) problems.push('Clipped text: ' + node.textContent);
                if ([...art].some(svg => intersects(box, bounds(svg))))
                    problems.push('Illustration overlaps text: ' + node.textContent);
            }
        }
    }

    if (desktop && cards.length === 8) {
        const rows = [cards.slice(0, 2), cards.slice(2, 5), cards.slice(5)];
        for (const row of rows) {
            if (!row.every((card, index) =>
                bounds(card).top === bounds(row[0]).top &&
                (index === 0 || bounds(card).left > bounds(row[index - 1]).left)))
                problems.push('Unexpected story arrangement');
        }
        if (bounds(cards[0]).width <= 2 * bounds(cards[1]).width)
            problems.push('Hero must span two columns and their gutter');
    }
    return problems;
}
"""


def checked_page(browser, width: int, scale: int = 1):
    page = browser.new_page(
        viewport={"width": width, "height": SIZE},
        device_scale_factor=scale,
        offline=True,
    )
    page.goto((ROOT / "broadsheet.html").as_uri())
    page.evaluate("document.fonts.ready")
    problems = page.evaluate(LAYOUT_CHECK)
    if problems:
        raise ValueError(f"Viewport {width}px\n" + "\n".join(problems))
    return page


def render() -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        checked_page(browser, 390).close()

        for scale, filename in ((1, "entry.png"), (3, "broadsheet-3072.png")):
            page = checked_page(browser, SIZE, scale)
            png = page.screenshot(animations="disabled")
            if scale == 1 and len(png) >= 1024**2:
                raise ValueError("Contest PNG must be under 1 MiB")
            (ROOT / filename).write_bytes(png)
            print(f"{filename}: {SIZE * scale} × {SIZE * scale}, {len(png):,} bytes")
            page.close()


if __name__ == "__main__":
    render()
