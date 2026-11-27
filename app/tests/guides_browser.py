"""Guides: coming back puts you where you were.

    python3 -B app/tests/guides_browser.py [--chromium /path/to/chromium]
"""
import ux_harness
from playwright.sync_api import expect

PHONE, WIDE = dict(width=390, height=844, phone=True), dict(width=1280, height=800)
# resolves once the window has not scrolled for half a second: restoreScroll and a late jump have both had their turn
SETTLED = """() => new Promise(done => { let y = scrollY, t = performance.now();
  const f = () => { if (scrollY !== y) { y = scrollY; t = performance.now() } if (performance.now() - t > 500) done(scrollY); else requestAnimationFrame(f) };
  requestAnimationFrame(f) })"""


def go(page, h):
    page.evaluate('h => location.hash = h', h)


def tap(page, el):
    """Click where `el` is on screen, as a person does (Playwright's own click first scrolls a sticky element to where it would be)."""
    x, y = el.evaluate('e => { const r = e.getClientRects()[0]; return [r.x + r.width / 2, r.y + r.height / 2] }')   # a link may wrap
    page.mouse.click(x, y)


class ComingBack(ux_harness.LibraryTest):
    def guide_with_bleeding_open(self, size):
        page = self.open('#/videos', **size)
        go(page, '#/t/hurt')
        page.click('[data-choice="bleeding"]')
        expect(page).to_have_url(self.origin + '/#/t/hurt/bleeding')
        expect(page.locator('#c-bleeding.open')).to_be_visible()
        page.evaluate(SETTLED)
        return page

    def scroll_to_a_warning(self, page):
        """Scroll far down, to a warning's source, and return where the window is."""
        links = page.locator('.limits .lim-src a')
        links.first.evaluate('a => a.scrollIntoView({ block: "center" })')
        if page.viewport_size['width'] >= 1050:   # the warnings stay beside the guide (sticky): go to its end
            page.evaluate('scrollTo(0, document.scrollingElement.scrollHeight)')
        y0 = page.evaluate(SETTLED)
        on_screen = links.evaluate_all('as => as.findIndex(a => { const r = a.getClientRects()[0]; return r.top > 80 && r.bottom < innerHeight })')
        self.assertGreaterEqual(on_screen, 0)
        link = links.nth(on_screen)
        self.assertGreater(y0 - page.evaluate('scrollY + document.getElementById("c-bleeding").getBoundingClientRect().top'), 500)
        return link, y0

    def assert_back_at(self, page, y0, choice='bleeding'):
        expect(page.locator(f'#c-{choice}.open')).to_be_visible()
        self.assertLessEqual(abs(page.evaluate(SETTLED) - y0), 2)

    def test_back_into_a_guide_returns_to_the_place_not_the_open_situation(self):
        for size in (PHONE, WIDE):
            with self.subTest(width=size['width']):
                page = self.guide_with_bleeding_open(size)
                link, y0 = self.scroll_to_a_warning(page)
                tap(page, link)
                page.wait_for_selector('main .rtitle')
                page.go_back()
                expect(page).to_have_url(self.origin + '/#/t/hurt/bleeding')
                self.assert_back_at(page, y0)

    def test_reload_of_a_guide_returns_to_the_place_not_the_open_situation(self):
        for size in (PHONE, WIDE):
            with self.subTest(width=size['width']):
                page = self.guide_with_bleeding_open(size)
                _, y0 = self.scroll_to_a_warning(page)
                page.reload()
                page.wait_for_selector('main h1')
                self.assert_back_at(page, y0)

    def test_a_link_to_a_situation_still_opens_at_it(self):
        for size in (PHONE, WIDE):
            with self.subTest(width=size['width']):
                page = self.open('#/t/hurt/bleeding', **size)
                expect(page.locator('#c-bleeding.open')).to_be_visible()
                page.evaluate(SETTLED)
                self.assertGreater(page.evaluate('scrollY'), 200)
                self.assertLess(abs(page.evaluate('document.getElementById("c-bleeding").getBoundingClientRect().top')), 120)

    def test_back_and_reload_keep_shown_warnings_open(self):
        for size in (PHONE, WIDE):
            with self.subTest(width=size['width']):
                page = self.open('#/videos', **size)
                go(page, '#/t/hurt')
                page.click('.limits summary:has-text("Show all")')
                more = page.locator('.limits details')
                expect(more).to_have_attribute('open', '')
                link = more.locator('.lim-src a').last
                link.evaluate('a => a.scrollIntoView({ block: "center" })')
                y0 = page.evaluate(SETTLED)
                tap(page, link)
                page.wait_for_selector('main .rtitle')
                page.go_back()
                page.wait_for_selector('.limits details')
                expect(more).to_have_attribute('open', '')
                self.assertLessEqual(abs(page.evaluate(SETTLED) - y0), 2)
                page.reload()
                page.wait_for_selector('.limits details')
                expect(more).to_have_attribute('open', '')
                self.assertLessEqual(abs(page.evaluate(SETTLED) - y0), 2)


if __name__ == '__main__':
    ux_harness.main()
