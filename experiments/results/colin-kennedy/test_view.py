"""Exercise the offline gallery with Playwright and a local Chrome installation."""

import pathlib
import unittest

from playwright.sync_api import Page, sync_playwright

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


def _menu_ids(page: Page) -> tuple[str, ...]:
    """Read the actual menu in navigation order, including duplicate entries."""
    return tuple(
        page.locator("#menu .item").evaluate_all("rows => rows.map(r => r.dataset.id)")
    )


class ViewerTests(unittest.TestCase):
    """Exercise the controls the reader sees without executing any displayed Python."""

    @classmethod
    def setUpClass(cls) -> None:
        engine = cls.enterClassContext(sync_playwright())
        cls.browser = engine.chromium.launch(channel="chrome", headless=True)
        cls.addClassCleanup(cls.browser.close)

    def open_case(self, name: str, size: tuple[int, int]):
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
                self.assertFalse(page.is_visible("#reviewStatus"))
                self.assertFalse(page.is_visible("#leaveAlone"))
                self.assertEqual(len(_menu_ids(page)), 68)
                self.assertTrue(_LEAVE_ALONE.issubset(_menu_ids(page)))

    def test_leave_alone_starts_with_exactly_the_requested_examples(self) -> None:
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

    def test_rendering_is_one_direct_return_after_the_last_failure_check(self) -> None:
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

    def test_menu_walk_replaces_only_the_lookup_in_the_current_caller(self) -> None:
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
        self.assertIn("Study · no split", page.inner_text(".stack"))
        page.click("#compare")
        page.click("#caller")
        self.assertIn("Candidate A", page.inner_text(".pair"))
        self.assertNotIn("def _walk_menu_path", page.inner_text(".pair"))
        page.click("#answer")
        self.assertIn("RTB-guided", page.inner_text(".pair"))
        self.assertIn("misleading docstring", page.inner_text(".lead"))

    def test_locator_comparison_keeps_the_disagreement_with_reviewers(self) -> None:
        page = self.open_case("d56976/rewrites", _SIZES[0])
        self.assertIn("23 checks each", page.inner_text(".panel"))
        self.assertNotIn("RTB-guided", page.inner_text(".pair"))
        page.click("#caller")
        pair = page.inner_text(".pair")
        self.assertIn("return _text_candidate(base, widget)", pair)
        self.assertIn("text = _static_text(widget)", pair)
        self.assertNotIn("def _text_candidate", pair)
        page.click("#answer")
        self.assertIn("Unaided", page.locator(".panel .pill").first.inner_text())
        self.assertIn("rejection rules", page.inner_text(".lead"))

    def test_closure_and_captured_alias_move_after_the_validation_loop(
        self,
    ) -> None:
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
