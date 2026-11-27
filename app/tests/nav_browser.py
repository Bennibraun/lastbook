"""Browser checks that a page the person has left lets go of the browser and stops acting.

A browser opens at most six connections to one server. A page that is gone but still holds them makes the next page wait,
with nothing on screen to say why. Run: python3 -B app/tests/nav_browser.py (see ux_harness.py).
"""
import time

import ux_harness
from playwright.sync_api import expect

GUIDES = 'What do you need?'


class LeftPages(ux_harness.LibraryTest):

    def test_leaving_the_map_cancels_its_requests(self):
        page = self.open('#/guides')
        self.delay(page, '**/api/map/**', 4)
        self.addCleanup(page.unroute_all, behavior='ignoreErrors')
        pending = set()
        page.on('request', lambda r: '/api/map/' in r.url and pending.add(r))
        page.on('requestfinished', lambda r: pending.discard(r))
        page.on('requestfailed', lambda r: pending.discard(r))
        page.click('.side [data-nav=map]')
        expect(page.locator('main h1')).to_have_text('Map & nearby help')
        page.wait_for_timeout(500)
        self.assertTrue(pending, 'the map asked for nothing')
        page.click('.side [data-nav=guides]')
        expect(page.locator('main h1')).to_have_text(GUIDES)
        end = time.monotonic() + 1
        while pending and time.monotonic() < end:
            page.wait_for_timeout(50)
        self.assertEqual(sorted(r.url for r in pending), [], 'map requests still open after leaving the map')


if __name__ == '__main__':
    ux_harness.main()
