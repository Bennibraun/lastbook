"""Browser checks of the Videos pages (#/videos) and the watch page (#/watch/<id>) over the small real library.

Run with the optional Playwright development tool and a Chrome or Chromium:
    python3 -B app/tests/videos_browser.py [--chromium /path/to/chromium]
"""
import ux_harness
from playwright.sync_api import expect

STOPPED = lambda t, **more: {'t': t, 'd': 150, 'title': 'Test video', 'at': 1, **more}


class Videos(ux_harness.LibraryTest):
    def watching(self, vid='video-1', storage=None, **kw):
        page = self.open('#/watch/' + vid, storage=storage, wait='h1.vtitle', **kw)
        page.wait_for_selector('#cues .cue')
        page.evaluate('() => { document.querySelector("#vid").muted = true }')
        return page

    def test_play_on_the_player_resumes_where_the_person_stopped(self):
        page = self.watching(storage={'sg.vprog': {'video-1': STOPPED(81)}})
        expect(page.locator('#resume')).to_be_visible()
        page.click('#vid')   # the player's own control: a click on the picture plays it
        page.wait_for_function('() => !document.querySelector("#vid").paused')
        page.wait_for_function('() => document.querySelector("#vid").currentTime > 80', timeout=3000)
        expect(page.locator('#resume')).to_have_count(0)
        page.evaluate('() => document.querySelector("#vid").pause()')
        self.assertGreater(page.evaluate('() => JSON.parse(localStorage.getItem("sg.vprog"))["video-1"].t'), 80)
        # "Start over" still starts at the beginning
        page = self.watching(storage={'sg.vprog': {'video-1': STOPPED(81)}})
        page.click('#resNo')
        page.wait_for_function('() => !document.querySelector("#vid").paused && document.querySelector("#vid").currentTime > 0.5')
        self.assertLess(page.evaluate('() => document.querySelector("#vid").currentTime'), 10)

    def test_a_continue_watching_card_opens_with_its_resume_offer(self):
        stopped = {'video-2': STOPPED(12), 'video-3': STOPPED(133), 'video-4': STOPPED(81)}
        page = self.open('#/videos', storage={'sg.vprog': stopped})
        page.wait_for_selector('#vrows .rail')
        cards = set(page.eval_on_selector_all('#vrows .vcard', 'cs => cs.filter(c => /^Resume at/.test(c.querySelector(".vm").textContent))'
                                                              '.map(c => decodeURIComponent(c.getAttribute("href").split("?")[0].slice(8)))'))
        offers = set()
        for vid in stopped:
            if self.watching(vid, storage={'sg.vprog': stopped}).locator('#resume').count():
                offers.add(vid)
        self.assertIn('video-4', offers)
        self.assertEqual(cards, offers)


if __name__ == '__main__':
    ux_harness.main()
