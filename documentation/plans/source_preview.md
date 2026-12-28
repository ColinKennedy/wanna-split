# Show each split beside its source

A reviewer should be able to judge an entire proposed helper without
opening the file. Put the location and recommendation on the left and
the original Python on the right. Spend the extra vertical space on the
code the reader needs to evaluate.

## Proposed command

`wanna-split --show-source --style caller alerts.py queue.py`

Propose a separate text flag so any existing style can show source.
These two example diagnostics use inclusive, one-based line numbers.

```text
alerts.py:22: WS201 Lines 22-32: (events) -> lines          seen = set()
                                                            lines = []

                                                            for event in events:
                                                                key = event["id"]
                                                                # Keep the first occurrence.
                                                                if key in seen:
                                                                    continue
                                                                seen.add(key)
                                                                title = event["title"].strip()
                                                                lines.append(f"{key}: {title}")

queue.py:101: WS208 Lines 101-104: call for side effects    limit = config["limit"]
                                                            for start in range(0, len(lines), limit):
                                                                chunk = lines[start : start + limit]
                                                                send(endpoint, "\n".join(chunk))
```

## Editor navigation

Start each diagnostic with `path:start: WSxxx Lines start-end: message`.
Only the first line number belongs in the location field. In the first
example, Vim should jump to line 22 of `alerts.py`. The quickfix message
keeps `WS201 Lines 22-32` so the reader can see the whole boundary.

For [Vim's quickfix list](https://vimhelp.org/quickfix.txt.html), the
tested format is `%-G %.%#,%f:%l: %m,%-G%.%#`. It skips indented source
rows before trying to parse a location, even if a comment contains
`other.py:7: text`. It skips headings and blank lines too. Editors that
expect a column number by default need this two-field location format.

## Combining flags

Use the same selected findings as the regular report. Turn on the preview
at rendering time, after the planner has finished.

| Option | Expected result with `--show-source` |
| --- | --- |
| `--maximum-plans 3` | Up to three alternative plans **per function**. Group by file, function and plan. A plan with three helpers uses one slot and shows three ranges. |
| `--style ranges` | Pair each concise range message with its source. |
| `--style caller` | Keep the inputs, outputs and hidden locals with their own preview. |
| `--style deep` | Show outer operations first. Give each nested suggestion its own location and source under a heading that identifies the parent. |
| `--style review`, `--style outline` | Keep each style's guidance once. Show the top-level ranges beside the code. |
| Selectors, per-file ignores and inline ignores | Preview only surviving recommendations. Honor `--no-inline-ignores`. Never print a suppressed child as a separate suggestion. |
| Files, folders, globs, project settings, `--config`, `--isolated` | Use normal discovery, ordering, deduplication and settings precedence. |
| `--rules`, `--show-files`, `--help`, `--version` | Keep their normal output. Do not analyze or show Python. |
| `--json`, `--output-format json` | Preserve machine-readable output. Reject an explicit source preview with a clear instruction to select text. Include configured JSON in the check. |

For example, if only two plans survive for `send_alerts`, label the groups
`send_alerts · Plan 1 of 2` and `send_alerts · Plan 2 of 2`. Keep each
alternative self-contained even when they share a range. Restart numbering
for the next function. Do not print a heading for an empty plan.

## Rendering

- Render the selected plan after applying configuration and source ignores.
  Use the same source text that was parsed. Do not open the file again.
- Put the first line of Python beside the message. Pad every continuation
  to the same column. Leave the left side empty until the next recommendation.
  Keep a blank line between suggestions, including across files.
- Include every line of the proposed range, even for a 50-line block.
  Keep comments, internal blank lines, spelling and relative indentation.
  Remove only common leading indentation for display. A comment above the
  range stays outside the preview unless the planner includes it.
- Align by terminal display width. A long path should affect only its
  own preview. If the message and code cannot fit side by side, print
  the full header above the indented source. Never truncate the path,
  insert artificial line breaks into Python or replace lines with ellipses.
  Redirected output should be deterministic and free of terminal escapes.
- Keep one plan by default. Repeat source for nested helpers only in deep
  mode. Never combine alternatives in the same group.
- Source previews can include private comments and literals. Keep them
  opt-in, especially for CI logs.

## Acceptance checks

1. Compare complete output for two files, including a long path that forces
   the stacked layout, a 20-line loop with a comment and blank lines, a one-line
   range and a file without a final newline.
2. Check the displayed rows against the selected source slice for CRLF,
   tabs, wide characters, multiline strings and a Windows drive letter.
   Escape terminal control characters without changing the chosen range.
3. Compare the visible ranges with the ordinary JSON report for limits 1
   and 3, including overlapping alternatives, nested helpers, repeated
   sites and a rule suppressed in only one file. Test each row of the
   flag table. Empty findings should add no header or source. Running
   the command must leave the input unchanged.
4. Feed the sample to Vim and Neovim. Check there are exactly two valid
   entries, that they open at lines 22 and 101 and that both messages
   retain their rule and full range. Include a Windows path with spaces.
5. Compare the preview with the current caller report on a small review
   set. Measure whether readers can correctly identify which lines move
   and which decisions stay in the caller, and record the extra output size.
