"""Regenerate the editorial artwork and check its layout using Playwright."""

import os
import sys
from pathlib import Path

# Use the unpacked runtime in /tmp when it exists (this workspace has no system
# Chromium). Without it, a normal `playwright install` setup is used.
for variable, location in [
    ("PLAYWRIGHT_BROWSERS_PATH", "/tmp/dec3browser"),
    ("LD_LIBRARY_PATH", "/tmp/dec3-runtime/usr/lib/x86_64-linux-gnu"),
]:
    if Path(location).is_dir():
        os.environ.setdefault(variable, location)
if Path("/tmp/dec3py").is_dir():
    sys.path.append("/tmp/dec3py")

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
SIZE = 1024

LAYOUT_CHECK = """
() => {
    const problems = [];
    const nodes = selector => [...document.querySelectorAll(selector)];
    const bounds = element => element.getBoundingClientRect();
    const counts = {article:15, '.plate':15, '.atlas text':15, '.brief':33, '.kpis div':6};
    for (const [selector, expected] of Object.entries(counts)) {
        if (nodes(selector).length !== expected) problems.push(selector + ' count');
    }
    const sheet = bounds(document.querySelector('main'));
    if (sheet.width !== 1024 || sheet.height !== 1024) problems.push('Page exceeds 1024 × 1024: ' + sheet.height);
    // Check actual ink layout boxes for text against their enclosing printed panels.
    const walker = document.createTreeWalker(document.querySelector('main'), NodeFilter.SHOW_TEXT);
    while (walker.nextNode()) {
        const node = walker.currentNode;
        if (!node.textContent.trim() || node.parentElement.closest('svg')) continue;
        const panel = node.parentElement.closest('article,.brief,.atlas,.kpis>div,.audit>div,header,footer,main');
        const outer = bounds(panel);
        const range = new Range();
        range.selectNodeContents(node);
        for (const r of range.getClientRects()) {
            if (r.left < outer.left - 1 || r.top < outer.top - 2 ||
                r.right > outer.right + 1 || r.bottom > outer.bottom + 2)
                problems.push('Text outside panel: ' + node.textContent);
        }
    }
    const intersects = (a,b) => a.left < b.right-.4 && a.right > b.left+.4 &&
                                 a.top < b.bottom-.4 && a.bottom > b.top+.4;
    for (const selector of ['article','.brief','.kpis>div','.key>span','.audit>div','.atlas g circle']) {
        const items = nodes(selector).map(bounds);
        for (let i=0; i<items.length; ++i)
            for (let j=i+1; j<items.length; ++j)
                if (intersects(items[i],items[j])) problems.push(selector + ' collision: ' + (i+1) + '/' + (j+1));
    }
    for (const article of nodes('article')) {
        if (intersects(bounds(article.querySelector('svg')), bounds(article.querySelector('.story'))))
            problems.push('Art overlaps copy');
        if (intersects(bounds(article.querySelector('.story')), bounds(article.querySelector('.meta'))))
            problems.push('Copy overlaps metadata');
        const summary = article.querySelector('.story p');
        if (summary.offsetHeight > 2.2 * parseFloat(getComputedStyle(summary).lineHeight))
            problems.push('Summary exceeds two lines: ' + summary.textContent);
    }
    if (nodes('img, svg image, canvas').length) problems.push('Unexpected raster element');
    return problems;
}
"""


def render() -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for scale, filename in [(1, "entry.png"), (3, "broadsheet-3072.png")]:
            page = browser.new_page(
                viewport={"width": SIZE, "height": SIZE}, device_scale_factor=scale
            )
            page.goto((ROOT / "broadsheet.html").as_uri())
            page.evaluate("document.fonts.ready")
            problems = page.evaluate(LAYOUT_CHECK)
            if problems:
                raise ValueError("\n".join(problems))
            output = ROOT / filename
            page.screenshot(path=str(output))
            if scale == 1 and output.stat().st_size > 1024**2:
                raise ValueError("Contest PNG exceeds 1 MiB")
            print(f"{filename}: {SIZE * scale} × {SIZE * scale}, {output.stat().st_size:,} bytes")
            page.close()
        browser.close()


if __name__ == "__main__":
    render()
