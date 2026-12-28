# Historical reading-time experiments

These measurements used the [retired estimator](https://github.com/ColinKennedy/wanna-split/blob/99f763835f43a1bbdb0e42fb6badb8c17c24cb35/documentation/designs/reading_time.md).
It counted weighted spoken words at 200 words per minute. The numbers
are estimates. The experiments did not time people reading Python.

## Hand-inlined functions

The [original notes](https://github.com/ColinKennedy/wanna-split/blob/99f763835f43a1bbdb0e42fb6badb8c17c24cb35/documentation/plans/reading_time_and_splits.md)
describe eight readable functions from `rez_developer_packages`. The
originals scored 8–33 seconds. Inlining their helpers by hand raised the
estimates to 32–116 seconds. The analyzer recovered 19 of 21 boundaries
with at least half overlap, 13 nearly exactly. The same functions informed
the split rules, so these figures describe a tuning set.

The old 30-second threshold skipped `_bump` in `rez_batch_plugins` at
22 seconds despite its mixture of workflow and implementation details.
A 52-second argument parser showed the opposite problem. Splitting a
scannable list of declarations lowered the estimate and made an option
harder to find. Helper names could also reduce the estimate without
explaining the work.

## Shipping pilot

The [shipping case](../cases/shipping/source.py) scored 78 words, or
23.4 seconds. The historical default skipped it. A separate build with
the soft limit lowered to one second suggested lines 2–9 and 11–21.
The second range included the minimum charge. The hand-written
[first-level](../cases/shipping/first.txt) and [nested](../cases/shipping/deep.txt)
prompts ended the weight calculation at line 18 so the caller still
applied the minimum. The [pilot notes](https://github.com/ColinKennedy/wanna-split/blob/99f763835f43a1bbdb0e42fb6badb8c17c24cb35/documentation/plans/choosing_splits.md#shipping-pilot)
record one trial without a blind preference vote.

## Checking the replacement

The CLI and evaluation runner both use the [split planner](../../documentation/designs/splits.md).
The comparison across 0.1.2 and 0.1.3 used inputs from
[99f7638](https://github.com/ColinKennedy/wanna-split/tree/99f763835f43a1bbdb0e42fb6badb8c17c24cb35/experiments).

- Reconstruct each of the 556 gallery entries with `_module` from the
  [refresh script](colin-kennedy/refresh.py), including the rematch modules.
- Add all 77 `source.py` and `reference.py` files under [cases](../cases)
  and all 40 sources from the [holdout](../holdout).
- Add two copies of [alerts](../cases/alerts/source.py). Suppress `WS201`
  on `seen = set()` in one and `WS201, WS208` on the function in the other.
- Use identical file names in both runs. For each plan limit of 1 and 3,
  run `--isolated --no-gitignore` with either `--no-inline-ignores` or
  `--ignore WS203,WS209,WS213`. Capture default text, `--json` and
  `--show-source` for each combination, with stdout redirected to a file.

All 12 reports matched byte for byte across the 675 inputs. This checks
plan order, nesting, interfaces, rule IDs, suppression and display. It
does not test whether a particular recommendation helps a reader.
