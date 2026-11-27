"""The offline map in a real browser.

The test library has no map data; where a map response matters it is stubbed with page.route.
    python3 -B app/tests/map_browser.py [--chromium /path/to/chromium]
"""
import ux_harness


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


if __name__ == '__main__':
    ux_harness.main()
