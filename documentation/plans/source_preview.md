# Show each split beside its source

A reviewer should be able to judge an entire proposed helper without
opening the file. Put the location and recommendation on the left and
the original Python on the right. Spend the extra vertical space on the
code the reader needs to evaluate.

## Proposed command

`wanna-split --style source alerts.py queue.py`

This is a proposed opt-in text style. The paths and ranges below illustrate
the layout. Each range uses inclusive, one-based line numbers.

```text
alerts.py:22-32: WS201 Helper returns lines   seen = set()
                                              lines = []

                                              for event in events:
                                                  key = event["id"]
                                                  # Keep the first occurrence.
                                                  if key in seen:
                                                      continue
                                                  seen.add(key)
                                                  title = event["title"].strip()
                                                  lines.append(f"{key}: {title}")

queue.py:101-104: WS208 Extract this loop     limit = config["limit"]
                                              for start in range(0, len(lines), limit):
                                                  chunk = lines[start : start + limit]
                                                  send(endpoint, "\n".join(chunk))
```

Each recommendation starts with `path:start-end: code message`. That keeps
the location easy to scan and search. Describe a result when the planner
knows it, for example `Extract a helper returning lines`. Otherwise describe
the operation. Leave naming the helper to the editor.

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
- Keep one plan by default. Separate alternatives with numbered headings
  when the user asks for more. Start with outer helpers so the same code
  does not appear repeatedly for nested suggestions. Keep JSON unchanged.
- Source previews can include private comments and literals. Keep them
  opt-in, especially for CI logs.

## Acceptance checks

1. Compare complete output for two files, including a multi-line message
   fallback, a 20-line loop with a comment and blank lines, a one-line
   range and a file without a final newline.
2. Check the displayed rows against the selected source slice for CRLF,
   tabs, wide characters, multiline strings and a Windows drive letter.
   Escape terminal control characters without changing the chosen range.
3. Compare the visible ranges with JSON for the same arguments. Suppressed
   blocks and empty findings should add no header or source. Running the
   command must leave the input unchanged.
4. Compare the preview with the current caller report on a small review
   set. Measure whether readers can correctly identify which lines move
   and which decisions stay in the caller, and record the extra output size.
