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


if __name__ == '__main__':
    ux_harness.main()
