"""Reading a document (#/read/<id>) in a real browser, over the small library in ux_harness.

    python3 -B app/tests/reader_browser.py [--chromium /path/to/chromium]
"""
import ux_harness
from playwright.sync_api import expect

NEXT = '.rbar a.nav:not(.plain)'


class Pager(ux_harness.LibraryTest):
    def test_next_keeps_the_way_back(self):
        page = self.open('#/read/manual?p=3&from=%23%2Ft%2Fwater', width=390, height=844)
        back = page.locator('main a[data-back]')
        for n in (4, 5, 6):
            page.locator(NEXT).click()
            expect(page.locator('#pg')).to_have_value(str(n))
        expect(back).to_have_attribute('href', '#/t/water')
        expect(back).to_have_text('Drinking water')
        self.assertLess(len(page.evaluate('location.hash')), 60)
        back.click()
        page.wait_for_function('location.hash === "#/t/water"')

    def test_pages_still_turn_when_storage_is_full(self):
        page = self.open('#/read/manual?p=3', width=390, height=844)
        page.evaluate("""() => { const set = Storage.prototype.setItem;
            Storage.prototype.setItem = function (k, v) { if (k === 'sg.scroll') throw new DOMException('full', 'QuotaExceededError'); return set.call(this, k, v) } }""")
        page.locator(NEXT).click()
        expect(page.locator('#pg')).to_have_value('4')
        expect(page.locator('img.pageimg')).to_have_attribute('alt', 'Page 4 of Field first aid manual')


class Touch(ux_harness.LibraryTest):
    def touch(self, page, *steps):
        """Each step is ('touchStart'|'touchMove'|'touchEnd', [(x, y), ...]): the fingers down after it."""
        cdp = page.context.new_cdp_session(page)
        for kind, points in steps:
            cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [{'x': x, 'y': y, 'id': i} for i, (x, y) in enumerate(points)]})

    def pinch(self, page, step=10):
        """Two fingers land and spread 12 steps each, then lift one at a time."""
        x, y = 195, 400
        steps = [('touchStart', [(x - 10, y)]), ('touchStart', [(x - 10, y), (x + 10, y)])]
        steps += [('touchMove', [(x - 10 - step * s, y), (x + 10 + step * s, y)]) for s in range(1, 13)]
        self.touch(page, *steps, ('touchMove', [(x - 10 - step * 12, y)]), ('touchEnd', []))

    def swipe(self, page):
        """One finger, 200 pixels from right to left."""
        x, y = 300, 400
        self.touch(page, ('touchStart', [(x, y)]), *[('touchMove', [(x - 20 * s, y)]) for s in range(1, 11)], ('touchEnd', []))

    def reading(self):
        page = self.open('#/read/manual?p=3', width=390, height=844, phone=True)
        page.wait_for_function('document.querySelector("img.pageimg").complete')
        return page

    def test_a_pinch_does_not_turn_the_page(self):
        page = self.reading()
        self.pinch(page)
        page.wait_for_timeout(300)   # a page turn would have happened by now
        self.assertIn('p=3', page.evaluate('location.hash'))

    def test_moving_around_a_zoomed_page_does_not_turn_it(self):
        page = self.reading()
        self.pinch(page, step=6)   # a little: zoomed in far, a 200-pixel swipe is too short to turn a page anyway
        page.wait_for_function('visualViewport.scale > 1.01')
        self.swipe(page)
        page.wait_for_timeout(300)
        self.assertIn('p=3', page.evaluate('location.hash'))

    def test_a_swipe_turns_the_page(self):
        page = self.reading()
        self.swipe(page)
        expect(page.locator('#pg')).to_have_value('4')
        self.assertEqual(page.evaluate('scrollX'), 0)


if __name__ == '__main__':
    ux_harness.main()
