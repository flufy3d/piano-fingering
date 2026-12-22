"""Test a built player in real Chrome, and render the PDF for comparison with the photos."""
import pymupdf
from playwright.sync_api import sync_playwright
from build import check_hands
from notation import load


def check(name):
    T = load(name)
    check_hands(T)
    page_file, errors = T.out / f"{name}-player.html", []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", args=["--autoplay-policy=no-user-gesture-required"])
        pg = b.new_page(viewport={"width": 1280, "height": 800})
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(page_file.as_uri())
        pg.wait_for_function("window.player")
        now, bar_s = lambda: pg.evaluate("player.now()"), T.bar * 30 / T.TEMPO
        pg.click("#play")
        pg.wait_for_function("player.now() > .2", timeout=15000)
        t = now()
        pg.wait_for_timeout(1500)
        rate = (now() - t) / 1.5
        pg.click("#play")
        assert .45 < rate < .75, f"playback runs at {rate:.2f} instead of 0.60"
        pg.evaluate("player.renderAt(0)")
        pg.click("#next")
        assert abs(now() - (bar_s if len(T.RH) > 1 else 0)) < .01, "next-bar button"
        pg.click("#met"), pg.click('#hands [data-h="1"]'), pg.click('#hands [data-h="0"]')
        for w, h, tag in ((1280, 800, "wide"), (390, 700, "phone"), (360, 560, "small-phone"), (844, 390, "sideways")):
            pg.set_viewport_size({"width": w, "height": h})
            pg.wait_for_timeout(150)
            cut = pg.evaluate("[...document.querySelectorAll('header, #sheet, #stage, footer, footer button, footer input')].filter(e => { const r = e.getBoundingClientRect(); return r.width && (r.right > innerWidth + 1 || r.left < -1 || r.bottom > innerHeight + 1) || r.height < 0 }).map(e => e.id || e.tagName)")
            assert not cut, f"{tag}: outside the screen: {cut}"
            assert pg.evaluate("document.querySelector('#sheet').clientHeight") > 80, f"{tag}: no room for the sheet"
            for h in ("1", "2", "0"):
                pg.click(f'#hands [data-h="{h}"]')
                assert not (n := pg.evaluate("player.hidden()")), f"{tag}: {n} strokes happen outside the picture (hands {h})"
            pg.screenshot(path=T.work / f"check-{tag}.png")
        b.close()
    assert not errors, errors
    pdf = pymupdf.open(T.out / f"{name}.pdf")
    for i, page in enumerate(pdf, 1):
        page.get_pixmap(dpi=130).save(T.work / f"page-{i}.png")
    print(f"player ok (rate {rate:.2f}, no page errors) | screenshots check-*.png and {len(pdf)} proof pages page-N.png in {T.work}")
