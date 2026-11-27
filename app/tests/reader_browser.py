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


if __name__ == '__main__':
    ux_harness.main()
