"""Exercise the offline gallery with Playwright and a local Chrome installation."""

import pathlib
import unittest

from playwright.sync_api import sync_playwright

_PAGE = pathlib.Path(__file__).resolve().with_name("index.html").as_uri()
_SIZES = ((1550, 1010), (390, 844))


class ViewerTests(unittest.TestCase):
    """Exercise the controls the reader sees without executing any displayed Python."""

    @classmethod
    def setUpClass(cls) -> None:
        engine = cls.enterClassContext(sync_playwright())
        cls.browser = engine.chromium.launch(channel="chrome", headless=True)
        cls.addClassCleanup(cls.browser.close)

    def open_case(self, name: str, size: tuple[int, int]):
        """Load the real file in a fresh browser context, including its deep link."""
        page = self.browser.new_page(viewport={"width": size[0], "height": size[1]})
        self.addCleanup(page.close)
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        self.addCleanup(self.assertEqual, errors, [])
        page.set_default_timeout(5000)
        page.goto(f"{_PAGE}#{name}")
        page.wait_for_selector("main h2")
        return page

    def test_filters_follow_current_plans_and_stay_hidden_during_blind_review(
        self,
    ) -> None:
        for size in _SIZES:
            with self.subTest(size=size):
                page = self.open_case("110771", size)
                page.select_option("#subset", "all")
                counts = tuple(
                    page.inner_text("#n" + k) for k in ("Both", "Has", "None")
                )
                self.assertEqual(int(counts[0]), int(counts[1]) + int(counts[2]))
                for name, count in zip(("both", "has", "none"), counts, strict=True):
                    page.check(f'[name="recommendations"][value="{name}"]')
                    self.assertEqual(page.locator("#menu .item").count(), int(count))
                    page.click("#next")
                    self.assertTrue(page.inner_text("#count").endswith(count))
                page.fill("#query", "_numbers")
                self.assertEqual(page.inner_text("main h2"), "_numbers")
                page.check('[name="recommendations"][value="has"]')
                self.assertIn("No functions", page.inner_text("main"))
                page.fill("#query", "_canonicalize")
                self.assertEqual(page.inner_text("main h2"), "_canonicalize")
                page.click("#blind")
                self.assertFalse(page.is_visible("#recFilter"))
                self.assertFalse(page.is_visible("#preview"))
                self.assertFalse(page.is_visible("#layer"))
                self.assertEqual(page.locator("#menu .item").count(), int(counts[0]))

    def test_each_color_has_one_caller_step_and_the_study_keeps_its_original_plan(
        self,
    ) -> None:
        for size in _SIZES:
            with self.subTest(size=size):
                page = self.open_case("a81240", size)
                self.assertEqual(page.locator(".op").count(), 5)
                self.assertEqual(page.locator(".hi4").count(), 20)
                self.assertEqual(page.locator(".hi5").count(), 17)
                page.click(".op.n4 button")
                page.click("#preview")
                self.assertEqual(page.locator(".ln.preview").count(), 5)
                self.assertIn(
                    "tab_refs = self._append_tab_order", page.inner_text(".code")
                )
                self.assertIn("if truncated:", page.inner_text(".code"))
                self.assertNotIn("tab_label", page.inner_text(".code"))
                page.reload()
                page.wait_for_selector(".ln.preview")
                page.select_option("#layer", "study")
                self.assertEqual(page.locator(".op").count(), 0)
                self.assertFalse(page.is_visible("#preview"))
                page.select_option("#layer", "rtb")
                self.assertEqual(page.locator(".op").count(), 5)
                self.assertIn("tab_label", page.inner_text(".code"))

    def test_original_vote_does_not_follow_a_removed_recommendation(self) -> None:
        page = self.open_case("110771", _SIZES[0])
        self.assertEqual(page.locator(".op").count(), 0)
        self.assertNotIn("sonnet on this study plan", page.inner_text(".stack").lower())
        page.select_option("#layer", "study")
        self.assertEqual(page.locator(".op").count(), 1)
        self.assertIn("sonnet on this study plan", page.inner_text(".stack").lower())

    def test_rewrite_trials_hide_the_winner_and_disclose_behavior_changes(self) -> None:
        for size in _SIZES:
            with self.subTest(size=size):
                page = self.open_case("8728ed/rewrites", size)
                self.assertEqual(page.locator("#round option").count(), 3)
                for index in range(3):
                    page.select_option("#round", str(index))
                    self.assertIn("Candidate A", page.inner_text(".pair"))
                    self.assertNotIn("RTB-guided", page.inner_text(".pair"))
                    self.assertIn("changed call behavior", page.inner_text("main"))
                    page.click("#answer")
                    self.assertIn("Behavior differs", page.inner_text("main"))
                    self.assertIn("RTB-guided", page.inner_text(".pair"))
                    self.assertIn("Pass 2", page.inner_text("main"))


if __name__ == "__main__":
    unittest.main()
