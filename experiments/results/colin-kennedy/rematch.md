# Can wanna-split find the inlined helpers?

[Start with the 11 misses](index.html?set=rematch) ·
[All 19 inlined callers](index.html?set=rematch&review=inlined) ·
[Original callers](index.html?set=rematch&review=reference) ·
[Overlaps without an exact match](index.html?set=rematch&review=overlap)

wanna-split now finds a place to split in every inlined function. Finding the
**same** boundaries is harder. For example, in
[the build and test workflow](index.html?set=rematch#bumpresults),
two recommendations also appear in the original caller. Only the read,
edit and write at 49–54 fall inside an inlined helper. The code that
replaces the package stays in the caller.

| First plan | Inlined callers flagged | Callers with an exact match | Matching ranges | Original callers flagged |
| --- | ---: | ---: | ---: | ---: |
| First run, `693ca0f` | 8/19 | 3/19 | 5/53 | 5/19 |
| Planner at `3d257cd` | 19/19 | 13/19 | 17/53 | 8/19 |
| Planner at `d23b8d2` | 19/19 | 15/19 | 22/53 | 6/19 |

**Results & method** in the viewer computes the current row from the
embedded plans. The counts above refer to the named builds. Select
**Inlined helpers** to see the original regions, **Current wanna-split** to see
the proposed helpers, or **See original caller** to compare the function
before inlining. Only wanna-split's plans have call previews. The viewer supplies
illustrative names.

## What the comparison measures

These are the 19 pairs from the local wemake rematch, including both
holdouts. Each pair includes a complete saved Python module for each
version. wanna-split parses each module. Only findings on the selected caller
count. A recommendation inside a sibling function or an optional nested
step earns no credit for the caller.

The 53 regions are hand-mapped from the two versions and named after the
original functions. They were mapped during development. A match requires
identical start and end lines in a top-level operation of the first plan.
One matching range is enough for the caller column. The range column counts
each matching region separately. Neither measure judges the interface or
the quality of a rewrite.

Some of the flattened modules changed the expression or control flow
around the call. For instance, the second [import update](index.html?set=rematch#moveimports/targets)
includes a subsequent version bump inside the guard. The [temporary
argument override](index.html?set=rematch#testenv/targets) encloses the
command it protects. Moving only the setup could restore arguments too
early. These markers describe where the code came from. They do not prove
a particular extraction preserves behavior.

## Cases worth inspecting

- [Documentation links](index.html?set=rematch#docs) and
  [symlinks](index.html?set=rematch#symlinks) recover both regions.
- [Version editing](index.html?set=rematch#bumpversion) keeps the
  replacement call and its conditional edits together. The return value
  can share state with the input.
- [The duplicate warning](index.html?set=rematch#duplicates) hides
  `beginning` in a separate summary calculation on lines 18–22. This
  overlaps the longer diagnostic helper. The code constructor on 29
  remains between the row and text lookups. If the constructor raises,
  the text lookup must never run.
- [Namespace setup](index.html?set=rematch#shared) includes the checks,
  marker-file writes and selected path on lines 30–46. The complete
  copy operation still stays inline.
- [Dependency levels](index.html?set=rematch#levels) finds the context
  lookup but combines attribute selection and tree traversal.
- [Plugin registration](index.html?set=rematch#plugins) groups the two
  interface tests. Both scans still have to run to completion in order.
- [The report](index.html?set=rematch#report) recovers all four display
  sections. wanna-split recognizes only the first part of data gathering.
- [Expanding requirements](index.html?set=rematch#moverequirements)
  shares a helper between two loops. The caller creates each accumulator
  before reading the source attribute. Both suggestions begin one line
  inside the annotated region and therefore count as overlaps.
- [The original install command](index.html?set=rematch#pipinstall-original)
  already expands the destination, checks the directory and optionally
  creates it. Outlining that work may be useful, but it earns no credit
  for recovering an inlined function.

The four functions with overlap alone are
[the build workflow](index.html?set=rematch#bumpresults),
[import changes](index.html?set=rematch#moveimports),
[installation](index.html?set=rematch#pipinstall) and
[plugin registration](index.html?set=rematch#plugins).
The original callers newly flagged since the first run are the build
workflow and installation. The version check in the original bump
function now stays inline.

These examples guided the changes. The [independent sample](detection.md)
measures how often wanna-split flags unrelated functions that readers would split
or leave alone. The rematch counts here cover detection only.

## Reproduce

From the repository root, use Python 3.12 or newer. The gallery stores
the modules, hashes, mapped regions and frozen plans, so the original
experiment directories are optional. The checks never import the snippets.

```powershell
cargo build --release --locked -p wanna-split
python -B experiments/results/colin-kennedy/refresh.py --check
python -B -m unittest experiments.test_gallery_refresh
```

Omit `--check` to update the live CLI results. The tests compare all
three alternatives when available and pin the first ranges separately
from the manual annotations.
