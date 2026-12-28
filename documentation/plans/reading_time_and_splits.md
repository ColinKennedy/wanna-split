# Retire the reading-time estimator

Remove the separate [reading-time calculation](../designs/reading_time.md)
in a follow-up release. The CLI and evaluation runner use the split planner
directly. Only Rust tests in this repository call `score_source`. Keep
every existing split decision, output field and suppression rule stable.

## Evidence so far

Eight readable functions from `rez_developer_packages` had their helpers inlined
by hand. The originals take 8 to 33 seconds and the inlined versions take 32 to
116. The original helper boundaries are known, so they also test the splits: 19
of 21 are found with at least half overlap and 13 are nearly exact.

The split rules were adjusted while looking at these same eight functions. Treat
those results as a best case until they are repeated on other code.

## Known gaps

- `_bump` in `rez_batch_plugins` is hard to read because it mixes levels of
  detail, but it is only 22 seconds long. No length limit catches it without also
  catching good functions.
- A long, flat list of calls such as an `argparse` setup has few clean
  boundaries. The splits found there are poor.
- An AI can lower a score with badly named helpers.

## Removal sequence

1. Capture the CLI's text and JSON reports for the reviewed gallery,
   the inlining cases and the readable controls at plan limits 1 and 3.
   Record the version and fixture revision so the comparison is repeatable.
2. Audit downstream use of the public Rust modules. Announce the API
   removal and reserve WS101 and WS102. Keep all WS2xx codes stable.
3. Move assertions about control flow, scope, mutation and shared names
   from `tests/splitting.rs`, `effects.rs` and `branch_bodies.rs` onto
   the planner or its candidate tests. Keep the negative cases. Remove
   only assertions specific to seconds, spoken words and legacy reports.
4. Remove the score-only recommendation path in `splits.rs`. Drop spoken
   word counts, word savings, share thresholds and the old ranking pass.
   Collapse the planning flag to the planner's behavior. Retain unbound
   read checks, variable crossings, confidence and return handling.
5. Remove the unused exports and modules for scoring, speech, timing
   weights and reporting. Keep `words::split_identifier` for data flow and
   the independent evidence weights in `splits/planner/evidence`.
6. Update package descriptions, contributor guidance, designs and links.
   Preserve original experimental results and their provenance.

## Acceptance

Compare full plans including order, children, effects, hidden names and
codes. Require identical reports with and without ignores. Run formatting,
Clippy, workspace and Python tests, then check the gallery with
`python experiments/results/colin-kennedy/refresh.py --check` against a
fresh release build. Investigate any difference before removing coverage
or updating fixtures. The evaluation runner must still use the same
planner as the CLI.
