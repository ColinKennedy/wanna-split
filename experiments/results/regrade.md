# Regrading the same 16 rewrite pairs

Both the [original rubric](../judge.md) and the [revised rubric](../judge-v2.md) use `claude-sonnet-5-6` to compare the same `claude-haiku-5-5` rewrites. Only the rubric changes for a given pair and presentation order. Each pair has two votes per rubric, one in each order.

The revised rubric prioritizes a clearly better caller. When the callers are equally clear, ease of changing a rule decides the winner. A tie requires two tie votes. Disagreement includes split preferences and any preference paired with a tie.

## Results by task

| Task | Guided | Unaided | Tie | Disagreement |
| --- | ---: | ---: | ---: | ---: |
| Original overall | 4 | 10 | 0 | 2 |
| Revised overall | 10 | 3 | 1 | 2 |
| Following the caller | 10 | 2 | 1 | 3 |
| Changing a rule | 1 | 3 | 8 | 4 |

Changes in the overall result include 2 from disagreement to guided, 2 from unaided to disagreement, 4 from unaided to guided, 1 from unaided to tie.

Several pairs share the same source or baseline. These are repeated measurements on seven functions. A change in verdict can also reflect variability in the judge.

The first revised response for [archive2](archive2.md) omitted the required overall winner. The comparison excludes that incomplete response and uses both orders from a retry with unchanged settings.

## Results by pair

Guided means the editor received wanna-split output. Two labels in a cell show the vote with the guided rewrite first, then the vote with it second.

### Synthetic functions

| Rewrites and input | wanna-split style | Original | Revised | Caller | Implementation |
| --- | --- | --- | --- | --- | --- |
| [ship1](ship1.md) · [source](../cases/shipping/source.py) | Ranges | unaided | guided | guided | tie |
| [ship1](ship1.md) · [source](../cases/shipping/source.py) | Deep | unaided | guided | guided | unaided |
| [ship1](ship1.md) · [source](../cases/shipping/source.py) | Caller | unaided · guided | guided | guided | tie |
| [alerts1](alerts1.md) · [source](../cases/alerts/source.py) | Deep | unaided | unaided | tie · unaided | unaided |
| [alerts1](alerts1.md) · [source](../cases/alerts/source.py) | Caller | unaided | guided · unaided | guided · unaided | tie |
| [alerts1](alerts1.md) · [source](../cases/alerts/source.py) | Ranges | unaided | unaided | unaided | tie |
| [booking1](booking1.md) · [source](../cases/booking/source.py) | Caller | unaided | unaided | unaided | tie |
| [booking1](booking1.md) · [source](../cases/booking/source.py) | Ranges | guided | guided | guided | guided |

### Inlined Rez functions

| Rewrites and input | wanna-split style | Original | Revised | Caller | Implementation |
| --- | --- | --- | --- | --- | --- |
| [levels2](levels2.md) · [source](../cases/levels/source.py) | Review | unaided · guided | guided | guided | tie · guided |
| [archive2](archive2.md) · [source](../cases/archive/source.py) | Review | guided | guided | guided | guided · tie |
| [links2](links2.md) · [source](../cases/links/source.py) | Review | unaided | tie | tie | tie |
| [symlinks2](symlinks2.md) · [source](../cases/symlinks/source.py) | Review | guided | guided | guided | tie |
| [levels3](levels3.md) · [source](../cases/levels/source.py) | Outline | guided | guided | guided | tie · guided |
| [archive3](archive3.md) · [source](../cases/archive/source.py) | Outline | unaided | guided | guided | tie · guided |
| [links3](links3.md) · [source](../cases/links/source.py) | Outline | unaided | guided · unaided | guided · tie | unaided |
| [symlinks3](symlinks3.md) · [source](../cases/symlinks/source.py) | Outline | unaided | guided | guided | tie |

## The documentation link lookup

The [original votes](links3.md) both preferred the unaided version, which separates dependency resolution from documentation lookup. The revised judge weighs the cost of passing `dependencies` through the caller against the effort of finding the lookup rule. Its explanations follow in each presentation order.

### A guided, B unaided

**Caller · guided**  
A's entry point reads as validate, collect dependency documentation links, then merge them over the existing links. B also makes the caller handle `package.requires or []` and pass a `dependencies` set that only feeds the next lookup, though it does show resolution and documentation search as distinct stages.

**Implementation · unaided**  
To try API documentation before package documentation, you reorder `finders` in B's `_find_documentation_links`, which deals only with lookup. In A the same edit is in `_collect_dependency_documentation_links`, where you also read past requirement resolution and warning handling.

**Overall · guided**  
A gives the clearer caller by keeping dependency resolution and link lookup behind one well-named operation, which takes priority here. B's more focused place for changing lookup rules is a modest benefit, since A's combined helper is still short and linear.

### A unaided, B guided

**Caller · tie**  
A shows resolving Rez dependencies and then finding their links, while B folds both into one clearly named `_collect_dependency_documentation_links(package)` call; both then visibly merge the results over the existing links. B spares the reader the `dependencies` handoff and the `or []` detail, but A's extra step also shows that requirements are first resolved to Rez packages, so neither has a meaningful advantage.

**Implementation · unaided**  
To try API documentation before package documentation, you edit the `finders` list in A's `_find_documentation_links`, which deals only with link lookup, or in the second half of B's `_collect_dependency_documentation_links`, after the unrelated requirement resolution and warning logic. Both edits are local, but A's boundary leaves less to read and has plain inputs and outputs.

**Overall · unaided**  
The two entry points are about equally clear, so ease of changing a rule decides it. A's separation of dependency resolution from documentation lookup gives a modest advantage, at the cost of one more handoff in the caller.

The [nested lookup experiment](nested-links.md) keeps the intermediate set in the private helper and tests whether the editor follows that layout. Its votes are separate from these 16 pairs.

Regenerate with `python -B experiments/results/regrade.py` from the workspace root. The exporter verifies the saved prompts, rubrics, model IDs and votes in the local run directories without calling a model.
