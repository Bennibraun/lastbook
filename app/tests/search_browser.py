"""Browser checks of the search page and the toolbar's search box. Run: python3 -B app/tests/search_browser.py"""
import re

import ux_harness
from playwright.sync_api import expect


class Typing(ux_harness.LibraryTest):
    def test_a_pause_after_a_space_keeps_the_space(self):
        page = self.open('#/search')
        box = page.locator('#searchQ')
        box.click()
        page.keyboard.type('boil ', delay=30)
        page.wait_for_timeout(600)   # longer than the pause before results update
        page.keyboard.type('water', delay=30)
        expect(page).to_have_url(re.compile(r'#/search\?q=boil%20water$'))
        expect(box).to_have_value('boil water')
        expect(page.locator('#sres .results')).to_be_visible()


class Results(ux_harness.LibraryTest):
    def test_manual_results_do_not_wait_for_videos(self):
        page = self.open('#/search')
        self.delay(page, '**/api/find?*', 5, when=lambda url: 'kind=video' in url)
        self.addCleanup(page.unroute_all, behavior='ignoreErrors')   # a request still held when the test ends
        page.fill('#searchQ', 'boil water')
        page.press('#searchQ', 'Enter')
        expect(page.locator('#sres .results')).to_be_visible(timeout=1500)
        expect(page.locator('#svid .vcard').first).to_be_visible(timeout=8000)

    def test_nothing_found_says_so_once_everything_has_answered(self):
        page = self.open('#/search')
        self.delay(page, '**/api/find?*', 1.5, when=lambda url: 'kind=video' in url)
        self.addCleanup(page.unroute_all, behavior='ignoreErrors')   # a request still held when the test ends
        page.fill('#searchQ', 'zzqxv')
        page.press('#searchQ', 'Enter')
        with page.expect_response(lambda r: 'kind=video' in r.url):
            expect(page.locator('#sres')).to_have_text('Searching…')
        expect(page.locator('#sres .empty')).to_contain_text('No results for “zzqxv”')


if __name__ == '__main__':
    ux_harness.main()
