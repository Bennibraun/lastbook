"""Keyboard use, focus and contrast across the web app, in a real browser over the small library of ux_harness.

    python3 -B app/tests/keyboard_browser.py [--chromium /path/to/chromium]
"""
import ux_harness
from playwright.sync_api import expect

FOCUSED = "(e => e.tagName + (e.id ? '#' + e.id : ''))(document.activeElement)"
# a new page is built: the marker focus starts from carries its name
SETTLED = "document.getElementById('pageTop').textContent === document.querySelector('main h1').textContent.trim()"


def luminance(rgb):
    c = [v / 255 for v in rgb]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


# The colour of an element's text and of what is drawn behind it, as the browser draws them: each colour (whatever its
# notation, color-mix included) is read back from a canvas, and part-transparent ones are laid over what is below.
DRAWN = '''el => {
  const g = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  const rgba = c => { g.clearRect(0, 0, 1, 1); g.fillStyle = c; g.fillRect(0, 0, 1, 1); const d = g.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255] };
  const over = (top, under) => top.slice(0, 3).map((v, i) => v * top[3] + under[i] * (1 - top[3]));
  const layers = [];
  for (let e = el; e; e = e.parentElement) { const b = rgba(getComputedStyle(e).backgroundColor); if (b[3]) layers.push(b); if (b[3] === 1) break }
  let bg = [255, 255, 255];
  for (const b of layers.reverse()) bg = over(b, bg);
  return [over(rgba(getComputedStyle(el).color), bg), bg];
}'''


class Keyboard(ux_harness.LibraryTest):
    def tab_to(self, page, selector, most=30):
        for _ in range(most):
            page.keyboard.press('Tab')
            if page.evaluate(f'document.activeElement.matches({selector!r})'):
                return
        self.fail(f'Tab never reached {selector}')

    def test_sidebar_rows_reached_with_the_arrow_keys_show_a_focus_ring(self):
        page = self.open('#/videos', height=900)
        # the page's name marker takes focus for screen readers, and is not a control: it stays without a ring
        expect(page.locator('#pageTop')).to_be_focused()
        self.assertEqual(page.evaluate("getComputedStyle(document.activeElement).outlineStyle"), 'none')
        self.tab_to(page, '.side a.row-s[aria-current]')
        page.keyboard.press('ArrowDown')
        self.assertEqual(page.evaluate("document.activeElement.getAttribute('href')"), '#/map')
        self.assertEqual(page.evaluate("document.activeElement.tabIndex"), -1)
        self.assertNotEqual(page.evaluate("getComputedStyle(document.activeElement).outlineStyle"), 'none')

    def page_name(self, page):
        """What a screen reader hears when focus lands on the page-name marker, and the page's own title."""
        return page.evaluate("[document.getElementById('pageTop').textContent, document.querySelector('main h1').textContent.trim()]")

    def test_back_names_the_page_it_returns_to_and_keeps_its_place(self):
        page = self.open('#/guides', height=900)
        page.wait_for_function(SETTLED)
        page.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")   # after its move to the top
        page.evaluate("scrollTo(0, 300)")
        page.wait_for_function("scrollY === 300")
        page.evaluate("document.querySelector('main a[href^=\"#/t/hurt\"]').focus({ preventScroll: true })")
        y = page.evaluate("scrollY")
        page.keyboard.press('Enter')
        expect(page.locator('main h1')).to_have_text('Someone is hurt or sick')
        page.go_back()
        expect(page.locator('#tbFwd')).to_be_enabled()   # the page is built
        page.wait_for_function(f"scrollY === {y}")
        top, h1 = self.page_name(page)
        self.assertEqual(top, h1)
        expect(page.locator('#pageTop')).to_be_focused()

    def test_toolbar_back_keeps_focus_until_the_first_page(self):
        page = self.open('#/guides', height=900)
        page.focus('main a[href^="#/t/hurt"]')
        page.keyboard.press('Enter')
        expect(page.locator('main h1')).to_have_text('Someone is hurt or sick')
        page.evaluate("location.hash = '#/videos'")
        page.wait_for_function("location.hash === '#/videos' && " + SETTLED)
        page.focus('#tbBack')
        page.keyboard.press('Enter')   # Back stays where it is, so it can be pressed again
        expect(page.locator('#tbFwd')).to_be_enabled()
        expect(page.locator('main h1')).to_have_text('Someone is hurt or sick')
        self.assertEqual(page.evaluate(FOCUSED), 'BUTTON#tbBack')
        page.keyboard.press('Enter')   # the first page: Back can go no further
        expect(page.locator('#tbBack')).to_be_disabled()
        self.assertEqual(page.evaluate(FOCUSED), 'P#pageTop')
        top, h1 = self.page_name(page)
        self.assertEqual(top, h1)


if __name__ == '__main__':
    ux_harness.main()
