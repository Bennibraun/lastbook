"""Keyboard use, focus and contrast across the web app, in a real browser over the small library of ux_harness.

    python3 -B app/tests/keyboard_browser.py [--chromium /path/to/chromium]
"""
import ux_harness
from playwright.sync_api import expect

FOCUSED = "(e => e.tagName + (e.id ? '#' + e.id : ''))(document.activeElement)"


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


if __name__ == '__main__':
    ux_harness.main()
