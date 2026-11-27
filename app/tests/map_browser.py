"""The offline map in a real browser.

The test library has no map data; where a map response matters it is stubbed with page.route.
    python3 -B app/tests/map_browser.py [--chromium /path/to/chromium]
"""
import re
from urllib.parse import parse_qs

import ux_harness
from playwright.sync_api import expect


def view(page):
    """The map's place from the address bar, once it has written one."""
    page.wait_for_function("/[?&]z=/.test(location.hash)")
    q = parse_qs(page.evaluate('location.hash').split('?', 1)[1])
    return float(q['lat'][0]), float(q['lon'][0]), float(q['z'][0])


class Map(ux_harness.LibraryTest):
    def test_phone_tab_bar_does_not_cover_the_map(self):
        for w, h in ((360, 740), (390, 844)):
            page = self.open('#/map', width=w, height=h, phone=True, wait='#mapwrap')
            gap = page.evaluate("document.querySelector('.tabbar').getBoundingClientRect().top - document.getElementById('mapwrap').getBoundingClientRect().bottom")
            self.assertGreaterEqual(gap, 0, f'{w}x{h}: the tab bar covers the bottom {-gap:.0f} px of the map')
        for w in (800, 1280):   # no tab bar there: no room kept for it
            page = self.open('#/map', width=w, height=850, wait='#mapwrap')
            bottom = page.evaluate("document.getElementById('mapwrap').getBoundingClientRect().bottom")
            self.assertGreater(bottom, 850 - 70, f'{w} wide: the map ends {850 - bottom:.0f} px above the window bottom')

    def test_map_opens_where_you_left_it(self):
        page = self.open('#/map', wait='#mapwrap')
        self.assertLess(view(page)[2], 6, 'a new profile opens the whole map')
        page = self.open('#/map?lat=39.74&lon=-104.99&z=13', wait='#mapwrap')
        page.wait_for_function("location.hash.includes('lon=-104.99000')")
        page.click('.side a[data-nav=videos]')
        page.wait_for_selector('#mapwrap', state='detached')
        page.click('.side a[data-nav=map]')
        page.wait_for_selector('#mapwrap')
        lat, lon, z = view(page)
        self.assertEqual(z, 13)
        self.assertAlmostEqual(lat, 39.74, delta=0.01)
        self.assertAlmostEqual(lon, -104.99, delta=0.01)


    def test_map_link_on_the_map_then_escape_closes_only_layers(self):
        page = self.open('#/map', wait='#mapwrap')
        view(page)
        page.evaluate("document.getElementById('mapwrap').dataset.old = '1'")
        page.click('.side a[data-nav=map]')
        page.wait_for_selector('#mapwrap:not([data-old])')
        view(page)
        page.evaluate("document.getElementById('mapwrap').classList.add('max')")   # full screen where the browser has no Fullscreen API
        page.click('#layers-btn')
        expect(page.locator('#layers')).to_be_visible()
        page.keyboard.press('Escape')
        expect(page.locator('#layers')).to_be_hidden()
        expect(page.locator('#mapwrap')).to_have_class(re.compile(r'\bmax\b'))


if __name__ == '__main__':
    ux_harness.main()
