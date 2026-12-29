"""Exercise the offline gallery with Playwright and a local Chrome installation."""

import pathlib
import unittest
from typing import ClassVar

from playwright.sync_api import Browser, Page, sync_playwright

_PAGE = pathlib.Path(__file__).resolve().with_name("index.html").as_uri()
_SIZES = ((1550, 1010), (390, 844))
_LEAVE_ALONE = frozenset(
    (
        "66a76d",
        "496f1f",
        "c28f0d",
        "e3e62e",
        "c36b99",
        "46df06",
        "d72dbf",
        "28bb85",
        "ae46e1",
        "028444",
        "1d78fb",
        "0119d6",
        "2c3703",
        "915d42",
        "40cf39",
        "2b95cc",
        "a48786",
        "cad394",
        "138b70",
        "28c548",
        "55e96c",
        "54c74f",
        "110771",
        "682550",
        "8c5ffe",
        "342e30",
        "1853fc",
        "a96ff5",
        "89e7fb",
        "da9d49",
    )
)


class ViewerTests(unittest.TestCase):
    """Exercise the controls the reader sees without executing any displayed Python."""

    browser: ClassVar[Browser]

    @classmethod
    def setUpClass(cls) -> None:
        """Start one browser for every test."""
        engine = cls.enterClassContext(sync_playwright())
        cls.browser = engine.chromium.launch(channel="chrome", headless=True)
        cls.addClassCleanup(cls.browser.close)

    def open_case(self, name: str, size: tuple[int, int], *, query: str = "") -> Page:
        """Load the real file in a fresh browser context, including its deep link."""
        context = self.browser.new_context(
            viewport={"width": size[0], "height": size[1]}
        )
        self.addCleanup(context.close)
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        self.addCleanup(self.assertEqual, errors, [])
        page.set_default_timeout(5000)
        page.goto(f"{_PAGE}{query}#{name}")
        page.wait_for_selector("main h2")

        return page

    def test_summary_preview_preserves_both_lookups_and_the_call_between(self) -> None:
        """The preview keeps both lookups and the call between them."""
        page = self.open_case("duplicates/caller", _SIZES[0], query="?set=rematch")
        self.assertEqual(
            _preview_calls(page),
            (
                "result = _find_duplicate_requirements(package)",
                "summary = _make_summary(result)",
            ),
        )
        calls = (
            "get_definition_row(",
            "base_checker.Code(",
            "get_line_at_row(",
            "Location(",
        )

        for number, expected in enumerate(calls, start=28):
            self.assertIn(expected, page.inner_text(f'.ln[data-row="{number}"] .txt'))

        page.click("#preview")
        self.assertIn("beginning", page.inner_text('.ln[data-row="22"] .txt'))

    def test_rematch_distinguishes_the_cli_from_inlined_ranges(self) -> None:
        """The page tells the CLI plan apart from inlined ranges."""
        for size in _SIZES:
            page = self.open_case("levels", size, query="?set=rematch")
            self.assertEqual(page.input_value("#subset"), "tour")
            self.assertEqual(len(_menu_ids(page)), 11)
            self.assertIn("12–16", page.inner_text(".lead"))
            page.click('.lead [data-layer="study"]')
            self.assertIn("No helper recommended", page.inner_text(".stack"))
            self.assertEqual(page.locator(".ln.hi1").count(), 0)
            page.click('.lead [data-layer="targets"]')
            self.assertTrue(page.url.endswith("#levels/targets"))
            page.reload()
            self.assertEqual(page.input_value("#layer"), "targets")
            self.assertEqual(page.locator(".ln.hi4").count(), 3)
            self.assertEqual(page.locator("#preview").count(), 0)
            page.click('.lead [data-layer="wanna-split"]')
            self.assertEqual(page.locator(".ln.hi4").count(), 0)
            page.click('.pairTargets [data-jump="47"]')
            self.assertEqual(page.input_value("#layer"), "targets")
            page.click('.lead [href="#levels-original"]')
            page.wait_for_selector('.lead [href="#levels"]')
            self.assertEqual(page.locator(".hd h3").inner_text(), "Original caller")
            self.assertEqual(page.locator('[data-layer="targets"]').count(), 0)
            page.select_option("#subset", "reference")
            self.assertEqual(len(_menu_ids(page)), 19)
            page.select_option("#subset", "inlined")
            self.assertEqual(page.inner_text("#nHas"), "19")
            page.click('#menu [data-id="bumpresults"]')
            self.assertIn("49–54", page.inner_text(".stack"))
            self.assertIn("Overlaps", page.inner_text(".pairTargets"))
            page.click("#study")
            self.assertIn("Ranges matched / 53", page.inner_text("#dialogBody"))
            page.click("#close")
            page.click("#blind")
            self.assertEqual(page.locator(".pairTargets,.reviewJump").count(), 0)
            self.assertFalse(page.is_visible("#study"))

    def test_third_batch_lists_misses_and_false_alarms_in_the_sample(self) -> None:
        """The third batch lists misses and false alarms."""
        for size in _SIZES:
            page = self.open_case("004bde", size, query="?set=third&review=missed")
            self.assertEqual(page.input_value("#subset"), "missed")
            self.assertEqual(page.inner_text("#nHas"), "0")
            self.assertNotIn("0c616c", _menu_ids(page))
            page.click('.lead [data-layer="reader0"]')
            self.assertEqual(page.input_value("#layer"), "reader0")
            self.assertIn("361–373", page.inner_text(".legend"))
            page.reload()
            self.assertEqual(page.input_value("#subset"), "missed")
            self.assertEqual(page.input_value("#layer"), "reader0")
            page.select_option("#subset", "hits")
            self.assertIn("0c616c", _menu_ids(page))
            page.select_option("#subset", "excess")
            self.assertIn("00b863", _menu_ids(page))
            self.assertEqual(page.inner_text("#nNone"), "0")
            page.select_option("#subset", "primary")
            self.assertEqual(len(_menu_ids(page)), 96)
            page.click("#study")
            method = page.locator("#dialogBody")
            self.assertIn("Before feedback", method.inner_text())
            self.assertIn("Current wanna-split", method.inner_text())
            self.assertIn("96 functions", method.inner_text())
            page.click("#close")
            page.select_option("#subset", "history")
            page.click('#menu [data-id="01b1f1"]')
            page.click('.lead [data-layer="previous"]')
            self.assertTrue(page.url.endswith("review=history#01b1f1/previous"))
            page.reload()
            self.assertEqual(page.input_value("#layer"), "previous")
            self.assertTrue(page.is_visible(".ln.hi1"))
            page.click('.lead [data-layer="wanna-split"]')
            self.assertFalse(page.is_visible(".ln.hi1"))

    def test_collection_tabs_and_blind_reviews(self) -> None:
        """Each collection has its own tab and blind review."""
        collections = (
            ("fresh", "Fresh", 48, "113a2f"),
            ("changes", "New splits", 10, "c4dffc"),
            ("second", "Batch 2", 66, "509382"),
            ("third", "Batch 3", 234, "058b6b"),
        )

        for size in _SIZES:
            page = self.open_case("8df51c", size)

            for collection, label, count, example in collections:
                with self.subTest(size=size, collection=collection):
                    page.click(f"#{collection}Tab")
                    self.assertIn(
                        label, page.inner_text('.panels [aria-current="page"]')
                    )
                    page.select_option("#reviewStatus", "all")
                    page.select_option("#subset", "all")
                    everyone = _menu_ids(page)
                    self.assertEqual(len(frozenset(everyone)), count)
                    self.assertEqual(len(everyone), count)
                    self.assertIn(example, everyone)

                    page.check('[name="recommendations"][value="has"]')
                    page.click("#blind")
                    self.assertEqual(_menu_ids(page), everyone)
                    self.assertTrue(page.is_disabled("#subset"))
                    self.assertEqual(
                        frozenset(
                            page.locator(
                                "#menu .item small:last-child"
                            ).all_inner_texts()
                        ),
                        {"Original"},
                    )
                    page.click(f'#menu [data-id="{example}"]')
                    self.assertTrue(page.url.endswith("#blind"))
                    self.assertEqual(page.inner_text(".top .pill"), "Blind review")

                    for selector in (
                        "#study",
                        "#reviewUpdates",
                        "#reviewStatus",
                        "#recFilter",
                        "#leaveAlone",
                        "#layer",
                        "#preview",
                        ".lead",
                        ".leaveMark",
                        ".op",
                        ".ln.hi1",
                    ):
                        self.assertFalse(page.is_visible(selector), selector)

                    page.click("#reveal")
                    self.assertIn("Codex A", page.inner_text(".stack"))
                    self.assertIn("Codex B", page.inner_text(".stack"))
                    self.assertTrue(page.is_visible(".ln.hi1"))
                    page.click("#hide")
                    self.assertFalse(page.is_visible(".ln.hi1"))
                    self.assertNotIn("Codex", page.inner_text(".stack"))

            page.click("#originalsTab")
            self.assertEqual(
                page.inner_text('.panels [aria-current="page"]'), "Originals"
            )

    def test_batch_two_cohorts_and_first_run_recommendations(self) -> None:
        """Batch two shows its cohorts and first-run recommendations."""
        page = self.open_case("509382", _SIZES[0], query="?set=second")
        page.select_option("#reviewStatus", "all")
        page.select_option("#subset", "all")
        everyone = _menu_ids(page)
        # Filters follow current plans. Recheck the first run only where it differs.
        page.select_option("#subset", "updated")
        changed = frozenset(_menu_ids(page))
        originally_flagged: frozenset[str] = frozenset()

        for uid in changed:
            page.click(f'#menu [data-id="{uid}"]')
            page.select_option("#layer", "study")

            if page.locator(".op").count():
                originally_flagged |= {uid}

        combined: tuple[str, ...] = ()

        for subset, total, first_count in (
            ("primary", 48, 4),
            ("extra", 16, 16),
            ("difference", 2, 1),
        ):
            with self.subTest(subset=subset):
                page.select_option("#subset", subset)
                group = _menu_ids(page)
                combined += group
                self.assertEqual(len(group), total)
                self.assertEqual(page.inner_text("#nBoth"), str(total))
                page.check('[name="recommendations"][value="has"]')
                flagged = frozenset(_menu_ids(page))
                self.assertEqual(page.inner_text("#nHas"), str(len(flagged)))
                first = (flagged - changed) | originally_flagged.intersection(group)
                self.assertEqual(len(first), first_count)
                page.check('[name="recommendations"][value="none"]')
                self.assertEqual(page.inner_text("#nNone"), str(total - len(flagged)))
                self.assertCountEqual(_menu_ids(page), frozenset(group) - flagged)
                page.check('[name="recommendations"][value="both"]')

        self.assertCountEqual(combined, everyone)

    def test_batch_two_review_links_partition_the_first_run(self) -> None:
        """The two review links divide the first run between them."""
        page = self.open_case("509382", _SIZES[0], query="?set=second")
        page.click("#reviewQuiet")
        self.assertEqual(page.input_value("#subset"), "quiet")
        self.assertEqual(page.input_value("#reviewStatus"), "all")
        quiet = _menu_ids(page)
        self.assertEqual(len(quiet), 45)
        self.assertIn("3a9e53", quiet)

        def group(review: str, uid: str, label: str) -> tuple[str, ...]:
            """Read the linked group even when the selected case has a local mark."""
            page.goto(f"{_PAGE}?set=second&review={review}#{uid}")
            self.assertEqual(page.input_value("#subset"), review)
            page.select_option("#reviewStatus", "all")
            self.assertEqual(
                page.get_attribute('#menu [aria-current="true"]', "data-id"), uid
            )

            if page.get_attribute("#leaveAlone", "aria-pressed") == "true":
                self.assertIn("Marked leave alone", page.inner_text(".lead"))
                page.click("#leaveAlone")

            self.assertIn(label, page.inner_text(".lead strong"))

            return _menu_ids(page)

        missed = group("missed", "0039fc", "You agreed with the proposed split")
        close = group("close", "001c7d", "You agreed with the proposed split")
        leave = group("leave", "3a9e53", "You marked this leave alone")
        self.assertCountEqual(missed + close + leave, quiet)
        keep = group("keep", "509382", "You agreed with the first plan")
        change = group("change", "18ac49", "Your feedback on the first plan")
        self.assertEqual(len(keep + change), 21)
        page.select_option("#subset", "all")
        self.assertCountEqual(quiet + keep + change, _menu_ids(page))

    def test_original_quiet_filter_is_independent_of_marks_and_current_plans(
        self,
    ) -> None:
        """The quiet filter ignores marks and current plans."""
        page = self.open_case("3a9e53", _SIZES[0], query="?set=second&review=quiet")
        self.assertEqual(page.input_value("#subset"), "quiet")
        page.select_option("#reviewStatus", "all")

        if page.get_attribute("#leaveAlone", "aria-pressed") != "true":
            page.click("#leaveAlone")

        self.assertIn("Marked leave alone", page.inner_text(".lead"))
        quiet = _menu_ids(page)
        page.check('[name="recommendations"][value="has"]')
        now_flagged = _menu_ids(page)
        self.assertEqual(len(now_flagged), 23)
        self.assertIn("2744b0", now_flagged)
        page.check('[name="recommendations"][value="none"]')
        self.assertEqual(len(_menu_ids(page)), 22)
        self.assertCountEqual(now_flagged + _menu_ids(page), quiet)
        page.fill("#query", "VECTOR.__init__")
        self.assertEqual(_menu_ids(page), ("3a9e53",))
        page.select_option("#reviewStatus", "hide")
        self.assertEqual(_menu_ids(page), ())
        page.select_option("#reviewStatus", "only")
        self.assertEqual(_menu_ids(page), ("3a9e53",))
        page.check('[name="recommendations"][value="has"]')
        self.assertEqual(_menu_ids(page), ())
        page.check('[name="recommendations"][value="both"]')
        self.assertEqual(_menu_ids(page), ("3a9e53",))
        self.assertEqual(page.input_value("#subset"), "quiet")

    def test_batch_two_updates_show_current_calls_and_the_withdrawn_split(self) -> None:
        """A direct link opens the current plan even when a review idea exists."""
        query = "?set=second&review=updates"

        for size in _SIZES:
            with self.subTest(size=size):
                page = self.open_case("0074cd/caller", size, query=query)
                self.assertEqual(page.input_value("#subset"), "updated")
                self.assertEqual(len(_menu_ids(page)), 29)
                self.assertEqual(page.input_value("#layer"), "wanna-split")
                self.assertEqual(
                    _preview_calls(page),
                    (
                        "_initialize_pairs(merger, glyphs, pvrs)",
                        "_fill_padded_pairs(merger, self, glyphs, padded)",
                    ),
                )
                page.goto(f"{_PAGE}{query}#0beea9/caller")
                self.assertEqual(_preview_calls(page), ("self._bump_version(version)",))
                page.click(".substep summary")
                self.assertIn(
                    "self._save_version(version)", page.inner_text(".substep")
                )
                page.goto(f"{_PAGE}{query}#05aa54/caller")
                (call,) = _preview_calls(page)
                self.assertEqual(
                    tuple(s.strip() for s in call.splitlines()),
                    (
                        "ok, base_info = _resolve_model_base(ctx)",
                        "if not ok:",
                        "return",
                    ),
                )
                page.goto(f"{_PAGE}{query}#11f63b")
                self.assertEqual(page.input_value("#layer"), "wanna-split")
                self.assertFalse(page.is_visible("#preview"))
                self.assertIn("Current wanna-split · no split", page.inner_text(".stack"))
                page.check('[name="recommendations"][value="none"]')
                self.assertEqual(_menu_ids(page), ("11f63b",))
                page.check('[name="recommendations"][value="has"]')
                self.assertEqual(len(_menu_ids(page)), 28)

    def test_batch_two_manual_caller_and_blind_review_hide_each_others_labels(
        self,
    ) -> None:
        """Caller review and blind review hide each other's labels."""
        for size in _SIZES:
            with self.subTest(size=size):
                page = self.open_case(
                    "0039fc/idea-caller", size, query="?set=second&review=missed"
                )
                page.select_option("#reviewStatus", "all")
                self.assertEqual(page.input_value("#layer"), "idea")
                self.assertEqual(
                    _preview_calls(page), ("self.area = self._contour_area(nodes, n)",)
                )
                self.assertNotIn("self._contourStarts", page.inner_text(".code"))
                self.assertIn("sumNodes = sum(nodes)", page.inner_text(".code"))
                self.assertIn("Current wanna-split", page.inner_text(".stack"))
                page.click("#preview")
                self.assertIn("self._contourStarts", page.inner_text(".code"))
                self.assertTrue(page.url.endswith("&review=missed#0039fc/idea"))
                page.click("#blind")
                self.assertEqual(page.url, f"{_PAGE}?set=second#blind")
                page.reload()
                page.click('#menu [data-id="0039fc"]')
                self.assertEqual(len(_menu_ids(page)), 66)
                self.assertFalse(page.is_visible("#reviewQuiet"))
                self.assertFalse(page.is_visible(".lead"))
                self.assertFalse(page.is_visible("#preview"))
                self.assertFalse(page.is_visible(".ln.hi1"))
                self.assertIn("self._contourStarts", page.inner_text(".code"))

    def test_batch_two_added_and_removed_plans_keep_their_own_votes(self) -> None:
        """Added and removed plans keep separate votes."""
        for size in _SIZES:
            with self.subTest(size=size):
                page = self.open_case("509382/caller", size, query="?set=second")
                self.assertEqual(page.inner_text("main h2"), "_hierarchical_codelength")
                self.assertEqual(
                    _preview_calls(page),
                    (
                        "enter_flow, exit_flow = _module_boundary_flows(links, path)",
                        "codelength = _root_codebook_length(prefixes, enter_flow)",
                    ),
                )
                self.assertIn("for module in prefixes:", page.inner_text(".code"))
                self.assertEqual(page.locator(".stack .pill").first.inner_text(), "Use")
                page.select_option("#layer", "previous")
                self.assertIn("Earlier wanna-split build", page.inner_text(".stack"))
                self.assertFalse(page.is_visible("#preview"))
                self.assertFalse(page.is_visible(".op"))
                self.assertNotIn("Codex on", page.inner_text(".stack"))
                page.select_option("#layer", "wanna-split")
                self.assertEqual(page.locator(".op").count(), 2)

                page.goto(f"{_PAGE}?set=second#3a9e53")
                self.assertEqual(page.inner_text("main h2"), "VECTOR.__init__")
                self.assertIn("Current wanna-split · no split", page.inner_text(".stack"))
                self.assertNotIn("Codex on", page.inner_text(".stack"))
                page.select_option("#layer", "previous")
                self.assertEqual(
                    page.locator(".stack .pill").first.inner_text(), "Skip"
                )
                self.assertEqual(page.locator(".ln.hi1").count(), 14)
                page.click("#preview")
                self.assertEqual(
                    _preview_calls(page),
                    ("_validate_vector_options(dim, storage_format, storage_type)",),
                )
                self.assertIn("self.dim = dim", page.inner_text(".code"))
                page.click('[data-layer="wanna-split"]')
                self.assertFalse(page.is_visible(".ln.hi1"))
                self.assertNotIn("Codex on", page.inner_text(".stack"))

    def test_collection_marks_survive_navigation_and_independent_blind_votes(
        self,
    ) -> None:
        """Marks and blind votes survive navigation."""
        page = self.open_case("113a2f", _SIZES[0], query="?set=fresh")
        marks: tuple[tuple[str, str, bool], ...] = ()

        for collection, uid in (
            ("fresh", "113a2f"),
            ("changes", "c4dffc"),
            ("second", "509382"),
        ):
            address = f"{_PAGE}?set={collection}#{uid}"
            page.goto(address)
            mark = page.locator("#leaveAlone")
            marked = mark.get_attribute("aria-pressed") == "false"
            mark.click()
            page.select_option("#reviewStatus", "only")
            self.assertEqual(uid in _menu_ids(page), marked)
            marks += ((collection, uid, marked),)

            page.click("#blind")
            page.click(f'#menu [data-id="{uid}"]')
            choice = "split" if marked else "clear"
            page.click(f'[data-choice="{choice}"]')
            page.click("#blind")
            self.assertEqual(mark.get_attribute("aria-pressed"), str(marked).lower())

        for collection, uid, marked in marks:
            with self.subTest(collection=collection):
                page.goto(f"{_PAGE}?set={collection}#{uid}")
                page.reload()
                expected = str(marked).lower()
                self.assertEqual(
                    page.get_attribute("#leaveAlone", "aria-pressed"), expected
                )
                # Preserve each collection's on-disk key even if two IDs coincide.
                key = f"wanna-split-{collection}-leave-alone-1.{uid}"
                self.assertEqual(
                    page.evaluate("key => localStorage.getItem(key)", key), expected
                )
                self.assertIn("Your review", page.inner_text(".stack"))

    def test_review_updates_includes_marked_cases_and_restores_deep_links(self) -> None:
        """The updates view includes marked cases and restores links."""
        for size in _SIZES:
            with self.subTest(size=size):
                page = self.open_case("002d1f", size, query="?set=fresh")
                page.click("#reviewUpdates")
                self.assertEqual(page.input_value("#subset"), "updated")
                self.assertEqual(page.input_value("#reviewStatus"), "all")
                updates = _menu_ids(page)
                self.assertTrue({"113a2f", "002d1f", "056702"}.issubset(updates))
                self.assertNotIn("5cee8d", updates)
                page.click('#menu [data-id="113a2f"]')
                self.assertEqual(
                    page.get_attribute("#leaveAlone", "aria-pressed"), "true"
                )
                page.click("#preview")
                self.assertTrue(
                    page.url.endswith("?set=fresh&review=updates#113a2f/caller")
                )
                page.reload()
                self.assertEqual(page.input_value("#subset"), "updated")
                self.assertEqual(_menu_ids(page), updates)
                self.assertEqual(
                    _preview_calls(page),
                    (
                        "_check_atomic_mode(mode)",
                        "fd, tmp_filename = _open_atomic_temp_file(filename, binary)",
                    ),
                )
                self.assertIn("f = _wrap_io_open(fd, mode", page.inner_text(".code"))
                page.select_option("#layer", "study")
                self.assertIn("First run · no split", page.inner_text(".stack"))
                self.assertFalse(page.is_visible("#preview"))
                page.click('#menu [data-id="002d1f"]')
                page.click("#preview")
                self.assertEqual(
                    _preview_calls(page),
                    ("self._update_task_timing(task, update_completed)",),
                )
                self.assertIn("self.refresh()", page.inner_text(".code"))
                page.select_option("#layer", "reader0")
                page.reload()
                self.assertEqual(page.input_value("#layer"), "reader0")
                self.assertEqual(
                    page.locator(".ln.hi1").last.get_attribute("data-row"), "1460"
                )
                self.assertEqual(_menu_ids(page), updates)

    def test_fresh_callers_keep_assignment_targets_and_generator_branches(self) -> None:
        """Fresh callers keep assignment targets and generator branches."""
        page = self.open_case(
            "056702/caller", _SIZES[0], query="?set=fresh&review=updates"
        )
        self.assertEqual(page.inner_text("main h2"), "Lines.justify")
        self.assertEqual(
            _preview_calls(page),
            ("self[line_index] = _justify_line(line, width, console, Text)",),
        )
        self.assertIn(
            "if line_index == len(self._lines) - 1:", page.inner_text(".code")
        )
        self.assertNotIn('Text("").join(tokens)', page.inner_text(".code"))
        page.select_option("#layer", "study")
        self.assertIn(
            'self[line_index] = Text("").join(tokens)', page.inner_text(".code")
        )
        self.assertFalse(page.is_visible(".op"))

        page.click('#menu [data-id="091177"]')
        page.click("#preview")
        self.assertEqual(
            _preview_calls(page),
            (
                "version, arch = _fill_mac_defaults(version, arch)",
                "yield from _mac_10_tags(version, arch)",
                "yield from _mac_11_and_later_tags(version, arch)",
            ),
        )
        caller = page.inner_text(".code")
        self.assertIn("if version is None or arch is None:", caller)
        self.assertIn("if (10, 0) <= version < (11, 0):", caller)
        self.assertIn("if version >= (11, 0):", caller)

    def test_filters_follow_current_plans_and_stay_hidden_during_blind_review(
        self,
    ) -> None:
        """Filters follow current plans and hide during blind review."""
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
                self.assertFalse(page.is_visible("#reviewStatus"))
                self.assertFalse(page.is_visible("#leaveAlone"))
                self.assertEqual(len(_menu_ids(page)), 68)
                self.assertTrue(_LEAVE_ALONE.issubset(_menu_ids(page)))

    def test_leave_alone_starts_with_exactly_the_requested_examples(self) -> None:
        """Leave-alone starts with exactly the requested examples."""
        page = self.open_case("8df51c", _SIZES[0])
        page.select_option("#subset", "full")
        self.assertEqual(page.input_value("#reviewStatus"), "hide")
        remaining = _menu_ids(page)
        page.select_option("#reviewStatus", "all")
        everyone = _menu_ids(page)
        page.select_option("#reviewStatus", "only")
        self.assertCountEqual(_menu_ids(page), _LEAVE_ALONE)
        self.assertEqual(remaining, tuple(k for k in everyone if k not in _LEAVE_ALONE))

    def test_deep_link_and_persistent_overrides_for_seeded_and_new_marks(self) -> None:
        """Deep links and overrides persist for old and new marks."""
        for size in _SIZES:
            with self.subTest(size=size):
                page = self.open_case("028444/study", size)
                self.assertEqual(page.inner_text("main h2"), "_build_palette")
                self.assertEqual(page.input_value("#layer"), "study")
                self.assertEqual(page.input_value("#reviewStatus"), "all")
                mark = page.locator("#leaveAlone")
                self.assertEqual(mark.get_attribute("aria-pressed"), "true")
                mark.click()
                self.assertEqual(mark.get_attribute("aria-pressed"), "false")

                page.select_option("#subset", "all")
                page.click('#menu [data-id="8df51c"]')
                mark.click()
                page.reload()
                self.assertEqual(page.inner_text("main h2"), "_canonicalize")
                self.assertEqual(mark.get_attribute("aria-pressed"), "true")
                page.select_option("#subset", "all")
                page.select_option("#reviewStatus", "only")
                expected = (_LEAVE_ALONE - {"028444"}) | {"8df51c"}
                self.assertCountEqual(_menu_ids(page), expected)

                page.check('[name="recommendations"][value="has"]')
                self.assertIn("8df51c", _menu_ids(page))
                page.fill("#query", "_canonicalize")
                self.assertEqual(_menu_ids(page), ("8df51c",))
                self.assertEqual(page.inner_text("#nBoth"), "1")
                self.assertEqual(page.inner_text("#nHas"), "1")
                self.assertEqual(page.inner_text("#nNone"), "0")
                # The last match must stay open so the reader can undo the change.
                mark.click()
                self.assertEqual(_menu_ids(page), ())
                self.assertEqual(page.inner_text("#nBoth"), "0")
                mark.click()
                self.assertEqual(_menu_ids(page), ("8df51c",))
                page.check('[name="recommendations"][value="none"]')
                self.assertIn("No functions", page.inner_text("main"))
                page.fill("#query", "_build_palette")
                self.assertEqual(_menu_ids(page), ())
                page.select_option("#reviewStatus", "hide")
                self.assertEqual(_menu_ids(page), ("028444",))
                self.assertEqual(mark.get_attribute("aria-pressed"), "false")

    def test_marked_case_can_be_immediately_restored_or_skipped(self) -> None:
        """A marked case can be restored or skipped at once."""
        page = self.open_case("8df51c", _SIZES[1])
        before = _menu_ids(page)
        position = before.index("8df51c")
        mark = page.locator("#leaveAlone")
        mark.click()
        self.assertNotIn("8df51c", _menu_ids(page))
        self.assertEqual(page.inner_text("main h2"), "_canonicalize")
        self.assertEqual(mark.get_attribute("aria-pressed"), "true")
        mark.click()
        self.assertEqual(_menu_ids(page), before)
        mark.click()
        page.click("#next")
        self.assertTrue(page.url.endswith("#" + before[position + 1]))

    def test_open_tabs_keep_each_others_marks(self) -> None:
        """Two open tabs keep each other's marks."""
        first = self.open_case("8df51c", _SIZES[0])
        second = first.context.new_page()
        second.goto(f"{_PAGE}#ce577d")
        first.click("#leaveAlone")
        second.click("#leaveAlone")

        for tab in (first, second):
            tab.reload()
            self.assertEqual(tab.get_attribute("#leaveAlone", "aria-pressed"), "true")
            tab.select_option("#subset", "full")
            tab.select_option("#reviewStatus", "only")
            self.assertCountEqual(_menu_ids(tab), _LEAVE_ALONE | {"8df51c", "ce577d"})

        first.click('#menu [data-id="8df51c"]')
        first.click("#leaveAlone")
        second.wait_for_selector(
            '#menu [data-id="8df51c"]', state="detached", timeout=3000
        )
        self.assertCountEqual(_menu_ids(second), _LEAVE_ALONE | {"ce577d"})

    def test_each_color_has_one_caller_step_and_the_study_keeps_its_original_plan(
        self,
    ) -> None:
        """Each color has one caller step and the study plan stays."""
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
                page.select_option("#layer", "wanna-split")
                self.assertEqual(page.locator(".op").count(), 5)
                self.assertIn("tab_label", page.inner_text(".code"))

    def test_original_vote_does_not_follow_a_removed_recommendation(self) -> None:
        """A removed recommendation takes no original vote with it."""
        page = self.open_case("110771", _SIZES[0])
        self.assertEqual(page.locator(".op").count(), 0)
        self.assertNotIn("sonnet on this study plan", page.inner_text(".stack").lower())
        page.select_option("#layer", "study")
        self.assertEqual(page.locator(".op").count(), 1)
        self.assertIn("sonnet on this study plan", page.inner_text(".stack").lower())

    def test_rendering_is_one_direct_return_after_the_last_failure_check(self) -> None:
        """Rendering is one direct return after the last check."""
        page = self.open_case("fe2413", _SIZES[0])
        highlighted = page.locator(".ln.hi1")
        self.assertEqual(highlighted.count(), 30)
        self.assertEqual(highlighted.first.get_attribute("data-row"), "303")
        self.assertEqual(highlighted.last.get_attribute("data-row"), "332")
        self.assertNotIn("Runs for its side effects", page.inner_text(".stack"))
        page.click("#preview")
        self.assertEqual(
            page.inner_text(".preview .txt").strip(),
            "return self._build_code_nodes(result, include_documentation=is_link_requested, "
            "include_source=is_source_requested)",
        )
        caller = page.inner_text(".code")
        self.assertIn("if not result:", caller)
        self.assertNotIn("return results", caller)
        page.select_option("#layer", "study")
        self.assertEqual(highlighted.count(), 0)
        self.assertIn("return results", page.inner_text(".code"))

    def test_hierarchy_resolution_keeps_name_and_cache_in_the_caller(self) -> None:
        """Name and cache resolution stay in the caller."""
        page = self.open_case("692aea/caller", _SIZES[0])
        self.assertEqual(
            page.inner_text(".preview .txt").strip(),
            "hierarchy = _resolve_hierarchy(action, context)",
        )
        caller = page.inner_text(".code")
        self.assertIn("name = action.name", caller)
        self.assertIn("ways.ACTION_CACHE[hierarchy][assignment][name] = action", caller)
        self.assertNotIn("get_hierarchy()", caller)
        self.assertIn("context.get_hierarchy()", page.inner_text(".lead"))

    def test_strategy_selection_stays_visible_with_all_three_direct_returns(
        self,
    ) -> None:
        """Strategy selection stays visible with its direct returns."""
        for size in _SIZES:
            with self.subTest(size=size):
                page = self.open_case("d56976/caller", size)
                self.assertEqual(
                    page.locator(".preview .txt").all_text_contents(),
                    [
                        "        return _object_name_candidate(widget, base)",
                        "        return _accessible_candidate(widget, base)",
                        "    return _text_candidate(widget, base)",
                    ],
                )
                caller = page.inner_text(".code")
                self.assertIn('if strategy == "object_name":', caller)
                self.assertIn('if strategy == "accessible":', caller)
                self.assertNotIn("return base", caller)
                self.assertNotIn("Runs for its side effects", page.inner_text(".stack"))
                page.select_option("#layer", "study")
                self.assertIn("Study · no split", page.inner_text(".stack"))
                self.assertEqual(page.locator(".op").count(), 0)

    def _preview_menu_walk(self) -> Page:
        """Preview the replacement and check the caller it shows."""
        page = self.open_case("ce577d", _SIZES[0])
        highlighted = page.locator(".ln.hi1")
        self.assertEqual(highlighted.count(), 28)
        self.assertEqual(highlighted.first.get_attribute("data-row"), "1643")
        self.assertEqual(highlighted.last.get_attribute("data-row"), "1670")
        page.click("#preview")
        caller = page.inner_text(".code")
        self.assertIn(
            "current, found, walked = _walk_menu_path(menus, ref, registry, segments)",
            caller,
        )
        self.assertIn("if found is None:", caller)
        self.assertIn("_trigger_item(quick_input, found)", caller)
        self.assertNotIn("candidates", caller)
        page.select_option("#layer", "study")
        self.assertEqual(highlighted.count(), 0)

        return page

    def test_menu_walk_replaces_only_the_lookup_in_the_current_caller(self) -> None:
        """Only the menu lookup is replaced in the caller."""
        page = self._preview_menu_walk()
        self.assertIn("Study · no split", page.inner_text(".stack"))
        page.click("#compare")
        page.click("#caller")
        self.assertIn("Candidate A", page.inner_text(".pair"))
        self.assertNotIn("def _walk_menu_path", page.inner_text(".pair"))
        page.click("#answer")
        self.assertIn("wanna-split-guided", page.inner_text(".pair"))
        self.assertIn("misleading docstring", page.inner_text(".lead"))

    def test_locator_comparison_keeps_the_disagreement_with_reviewers(self) -> None:
        """The locator comparison shows where reviewers disagreed."""
        page = self.open_case("d56976/rewrites", _SIZES[0])
        self.assertIn("23 checks each", page.inner_text(".panel"))
        self.assertNotIn("wanna-split-guided", page.inner_text(".pair"))
        page.click("#caller")
        pair = page.inner_text(".pair")
        self.assertIn("return _text_candidate(base, widget)", pair)
        self.assertIn("text = _static_text(widget)", pair)
        self.assertNotIn("def _text_candidate", pair)
        page.click("#answer")
        self.assertIn("Unaided", page.locator(".panel .pill").first.inner_text())
        self.assertIn("rejection rules", page.inner_text(".lead"))

    def test_alias_trials_keep_the_winner_and_actual_guidance_together(self) -> None:
        """Alias trials keep the winner next to its guidance."""
        for size in _SIZES:
            with self.subTest(size=size):
                page = self.open_case("8df51c/rewrites", size)
                self.assertIn("79 checks each", page.inner_text(".panel"))
                self.assertNotIn("wanna-split-guided", page.inner_text(".pair"))
                page.click("#answer")
                self.assertIn("type annotations", page.inner_text(".lead"))
                self.assertIn("Lines 605-625", page.text_content(".under") or "")
                self.assertEqual(
                    page.locator(".panel .pill").first.inner_text(), "wanna-split-guided"
                )
                page.select_option("#round", "1")
                self.assertTrue(page.url.endswith("#8df51c/rewrites/2"))
                page.reload()
                self.assertEqual(page.input_value("#round"), "1")
                self.assertIn("12 checks each", page.inner_text(".panel"))
                self.assertNotIn("wanna-split-guided", page.inner_text("#menu"))
                page.click("#answer")
                self.assertNotIn("Lines 605-625", page.text_content(".under") or "")
                self.assertEqual(
                    page.locator(".panel .pill").first.inner_text(), "Unaided"
                )

    def test_batch_two_rewrites_are_anonymous_until_each_reveal(self) -> None:
        """Batch two rewrites stay anonymous until revealed."""
        cases = (
            ("0074cd/rewrites", 95, "wanna-split-guided", "Lines 381-390"),
            ("049a09/rewrites", 382, "Unaided", "Lines 687-689"),
            ("0beea9/rewrites", 596, "Tie", "Lines 69-77"),
            ("0beea9/rewrites/2", 596, "Unaided", "Lines 56-77"),
        )

        for size in _SIZES:
            page = self.open_case("", size, query="?set=second&review=rewrites")
            self.assertEqual(page.input_value("#subset"), "trials")
            self.assertCountEqual(_menu_ids(page), ("0074cd", "049a09", "0beea9"))

            for fragment, checks, verdict, guidance in cases:
                with self.subTest(size=size, fragment=fragment):
                    page.goto(f"{_PAGE}?set=second#{fragment}")
                    page.wait_for_selector("#answer")
                    self.assertEqual(page.input_value("#subset"), "trials")
                    self.assertIn(f"{checks} checks each", page.inner_text(".panel"))
                    self.assertIn("Candidate A", page.inner_text(".pair"))
                    self.assertNotIn("wanna-split-guided", page.inner_text("main"))
                    self.assertNotIn("Unaided", page.inner_text("#menu"))
                    page.click("#answer")
                    self.assertEqual(
                        page.locator(".panel .pill").first.inner_text(), verdict
                    )
                    self.assertIn(guidance, page.text_content(".under") or "")
                    self.assertIn(
                        "Behavior checks and limits", page.inner_text(".under")
                    )
                    hidden = page.locator('#menu [aria-current="false"]')

                    for row in hidden.all_inner_texts():
                        self.assertIn("Compare rewrites", row)

                    if fragment.endswith("/2"):
                        self.assertNotIn("Lines 69-77", page.text_content(".under") or "")
                        self.assertIn("response-format", page.text_content(".under") or "")
                        page.select_option("#round", "0")
                        self.assertNotIn("Unaided", page.inner_text("#menu"))
                        self.assertIn("Candidate A", page.inner_text(".pair"))

                    page.click("#source")
                    self.assertIn("Current wanna-split", page.inner_text("main"))

    def test_closure_and_captured_alias_move_after_the_validation_loop(
        self,
    ) -> None:
        """The closure and its alias move after the validation loop."""
        for size in _SIZES:
            with self.subTest(size=size):
                page = self.open_case("8df51c", size)
                highlighted = page.locator(".ln.hi2")
                self.assertEqual(highlighted.count(), 21)
                self.assertEqual(highlighted.first.get_attribute("data-row"), "605")
                self.assertEqual(highlighted.last.get_attribute("data-row"), "625")
                self.assertIn(
                    "resolve nested with captures aliases, layout",
                    page.inner_text(".op.n2"),
                )
                self.assertIn(
                    "The viewer supplies example names", page.inner_text(".stack")
                )
                page.click("#preview")
                self.assertEqual(
                    page.locator(".preview .txt").all_text_contents(),
                    [
                        "        problem = _widget_alias_problem(alias, written)",
                        "    _resolve_widget_references(layout)",
                    ],
                )
                caller = page.inner_text(".code")
                self.assertIn("out.error(path, line, problem)", caller)
                self.assertLess(
                    caller.index("del layout.widgets[alias]"),
                    caller.index("_resolve_widget_references"),
                )
                self.assertNotIn("aliases =", caller)
                self.assertNotIn("def resolve(", caller)
                page.select_option("#layer", "study")
                self.assertEqual(page.locator(".op").count(), 0)
                self.assertIn("def resolve(", page.inner_text(".code"))

    def test_the_two_parser_sites_use_one_helper_and_preserve_the_study(self) -> None:
        """Both parser sites share one helper and keep the study."""
        page = self.open_case("9f5a91", _SIZES[0])
        self.assertEqual(page.locator(".op").count(), 2)
        self.assertIn("one shared helper", page.inner_text(".legend"))
        page.click("#preview")
        self.assertEqual(
            page.locator(".preview .txt").all_text_contents(),
            [
                "        return _parse_block_order(order_info)",
                "        return _parse_block_order(blocks)",
            ],
        )
        self.assertIn("return get_default_style_blocks(name)", page.inner_text(".code"))
        page.select_option("#layer", "study")
        self.assertEqual(page.locator(".op").count(), 0)
        self.assertIn("nested definition disables planning", page.inner_text(".lead"))

    def test_caller_previews_preserve_the_surrounding_work(self) -> None:
        """Caller previews preserve the surrounding work."""
        cases = (
            (
                "382772",
                "middle = _load_and_format_plugin_tables(plugins, root, sort=sort)",
                "header = _get_reader_header(plugins)",
                "table_data.is_empty()",
            ),
            (
                "ea742b",
                "environment = _resolve_environment(vim_force_python_version)",
                "CURRENT_ENVIRONMENT = (vim_force_python_version, environment)",
                "echo_highlight(",
            ),
            (
                "a0b392",
                "cls._write_settings(from_object, settings)",
                "settings[direction] = get_uuid(to_object)",
                "setLocked(",
            ),
            (
                "d23de9",
                "return _collect_test_identifiers(node)",
                "return _get_node_text(names)",
                "node_.value",
            ),
            (
                "0a2b0a",
                "repositories = _download_plugins(plugins, root, unknown_rows=unknown)",
                "github = _get_github_table_rows(repositories)",
                "github_headers",
            ),
            (
                "0acac3",
                "_configure_dynamic_modules()",
                "return jedi.Script(",
                "buflisted",
            ),
            (
                "bbdfa5",
                "self._set_version_environment()",
                "self.env.HIS",
                "major, minor, patch",
            ),
            (
                "3e3af2",
                "return _to_vim_positions(boundary)",
                "boundary = party.get_boundary(",
                "boundary_was_not_found",
            ),
            (
                "156886",
                "payload = _build_dashboard_payload(rows, plan)",
                "output.write_text(",
                "ordered_tags(",
            ),
        )

        for uid, invocation, visible, hidden in cases:
            with self.subTest(uid=uid):
                page = self.open_case(f"{uid}/caller", _SIZES[0])
                self.assertEqual(page.inner_text(".preview .txt").strip(), invocation)
                caller = page.inner_text(".code")
                self.assertIn(visible, caller)
                self.assertNotIn(hidden, caller)

    def test_selection_and_population_are_two_steps_of_one_plan(self) -> None:
        """Selection and population are two steps of one plan."""
        page = self.open_case("349b1f/caller", _SIZES[0])
        self.assertEqual(
            page.locator(".preview .txt").all_text_contents(),
            [
                "        reference_object = self._get_reference_object()",
                "        self._populate_assignment_widgets(reference_object)",
            ],
        )
        self.assertIn("get_object_name(reference_object)", page.inner_text(".code"))

    def test_rewrite_trials_hide_the_winner_and_disclose_behavior_changes(self) -> None:
        """Rewrite trials hide the winner and disclose changes."""
        for size in _SIZES:
            with self.subTest(size=size):
                page = self.open_case("8728ed/rewrites", size)
                self.assertEqual(page.locator("#round option").count(), 3)

                for index in range(3):
                    page.select_option("#round", str(index))
                    self.assertIn("Candidate A", page.inner_text(".pair"))
                    self.assertNotIn("wanna-split-guided", page.inner_text(".pair"))
                    self.assertIn("changed call behavior", page.inner_text("main"))
                    page.click("#answer")
                    self.assertIn("Behavior differs", page.inner_text("main"))
                    self.assertIn("wanna-split-guided", page.inner_text(".pair"))
                    self.assertIn("Pass 2", page.inner_text("main"))


def _menu_ids(page: Page) -> tuple[str, ...]:
    """Read the actual menu in navigation order, including duplicate entries."""
    return tuple(
        page.locator("#menu .item").evaluate_all("rows => rows.map(r => r.dataset.id)")
    )


def _preview_calls(page: Page) -> tuple[str, ...]:
    """Read the proposed replacements in caller order, ignoring indentation."""
    return tuple(
        line.strip() for line in page.locator(".preview .txt").all_text_contents()
    )


if __name__ == "__main__":
    unittest.main()
