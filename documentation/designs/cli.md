# wanna-split

wanna-split finds groups of Python statements you can move into private
helpers so the caller reads as a sequence of steps. It reads source files
without importing or editing them.

```sh
python -m pip install wanna-split
wanna-split example.py
wanna-split src tests
wanna-split "src/*.py" "tests/**/*.py"
wanna-split --show-files
```

With no paths, wanna-split scans the current directory. Quote globs so the
CLI expands them. `*` stays within one directory and `**` spans zero or more
directories. Overlapping paths are checked once. Use `--show-files` to
preview the file list without running the analysis.

The CLI analyzes independent files on up to eight workers. It uses the
current thread for one file. Findings and errors follow discovery order,
including across projects with different settings. See the
[runtime comparison](../../experiments/results/cli_performance.md) for the
workload and measurements.

## Read a plan

The default report shows one plan per function with a recommendation.
One plan can suggest several helpers. Check the original line ranges,
inputs and outputs, and preserve the order of calls and side effects.
Use `--maximum-plans 3` to compare alternatives. Choose at most one plan
per function.

```sh
wanna-split --style caller --maximum-plans 3 example.py
wanna-split --json src
```

`--style` accepts `review` (default), `ranges`, `caller`, `deep` and `outline`.
Use `caller` to see which names disappear and `deep` to see optional splits
inside a proposed helper.

The advice on how to use the findings is printed once per run, before the
first finding that it applies to. An agent pays for every line that it reads,
and the advice was most of the text in runs with findings in many files.

Text output stays silent when there are no findings. `--json` is shorthand
for `--output-format json`. It prints an array with one object per checked
file, including entries such as `{"file":"example.py","findings":[]}`.
If projects use different formats, choose `--output-format text` or
`--output-format json` for the run.

## Allow one line to move

By default, every suggestion keeps all lines in order. Sometimes a single line
sits in the middle of a block and belongs to the caller. With
`--allow-reordering`, wanna-split also suggests such a block and says where
the line has to go first.

```text
WS201 Lines 3-14 except 5: (host, settings) -> connection
  First move line 5 above line 3. Proven safe: it only stores `host` in `original_host`, and nothing it passes changes those.
```

Each of these suggestions has one of two labels.

- **Proven safe** means that the move changes nothing that the function does.
- **Needs review** comes with a reason, such as ``calling `find_name(host)` can
  have effects or fail``. Check that the line may run earlier or later than it
  does now.

Move the line, then extract the rest of the range. A suggestion like this only
appears if it leaves fewer local names in the caller than the plan without the
flag. Everything else stays the same. In JSON, such an operation has a
`reorder` object:

```json
{
  "start": 5,
  "end": 5,
  "to": "before",
  "passes": {"start": 3, "end": 4},
  "safety": "proven safe",
  "reason": "it only stores `host` in `original_host`, and nothing it passes changes those"
}
```

`start` and `end` are the line that moves. `to` is the edge of the block that it
moves to, and `passes` has the lines that it trades places with. The range and
the code of the operation describe the block, and `start` to `end` includes
the line that leaves it. See [the rules for a move](splits.md#moving-one-line-first).

These are findings too, so the flag can turn exit code `0` into `1`.

## Exit codes

Run `wanna-split .` directly in CI. The status applies to the whole run,
including JSON and source previews.

| Code | Meaning |
| --- | --- |
| `0` | No findings after filters and ignores, or a successful informational command such as `--show-files`. |
| `1` | At least one recommendation. The report is complete and available on stdout. |
| `2` | The command could not finish. Check stderr for argument, configuration, file or Python errors. Discard any partial text output. |

When collecting JSON from a subprocess, read stdout for both `0` and `1`.
Even a clean JSON report contains output. A later error takes precedence
over earlier findings.

## Preview the source

Add `--show-source` to any text style to see the full block for each
recommendation. For example, run `wanna-split --show-source --style caller
source.py` from [the alerts folder](../../experiments/cases/alerts/).
The first helper takes two inputs, returns one value and hides five names.

```text
source.py:2: WS201 Lines 2-7: (batch, config) -> endpoint    raw = batch["target"]
                                                             cleaned = raw.strip().lower()
                                                             aliases = config["aliases"]
                                                             channel = aliases.get(cleaned, cleaned)
                                                             destinations = config["destinations"]
                                                             endpoint = destinations[channel]
  Keep internal: aliases, channel, cleaned, destinations, raw
```

The location uses the first line. The message includes both endpoints,
counting from 1. Inside [Vim or Neovim](https://vimhelp.org/quickfix.txt.html),
use this quickfix format to skip headings and indented source, including
comments that look like diagnostics.

```vim
let &grepformat = '%-G %.%#,%f:%l: %m,%-G%.%#'
let &grepprg = 'wanna-split --show-source --style caller'
:grep %
:copen
```

Each function starts at plan 1. With `--maximum-plans 3`, a shared range can
appear in more than one alternative. `--style deep` groups optional inner
splits under their enclosing helper. Rule filters and ignores apply before
rendering. Suppressing a nested split removes its recommendation, while
the outer preview still includes those lines of Python.

The preview preserves comments, blank lines and relative indentation.
It expands tabs at eight-column stops and escapes control characters.
If the longest line and the message won't fit side by side, the complete
block appears below the message. Files and pipes use a fixed width of 120
columns. Long lines stay intact.

Use this flag only where it is safe to print literals and comments.
It is available only on the command line. If a project selects JSON, add
`--output-format text`. Omit `--show-source` for machine-readable reports.
The [four-case review](../../experiments/results/source_preview.md) compares
the extra information with the increase in output size.

## Configure a project

For each file, wanna-split uses the nearest ancestor `pyproject.toml`
containing `[tool.wanna-split]`. Use `--config PATH` to apply one configuration
to every input or `--isolated` to skip project settings.

```toml
[tool.wanna-split]
maximum-plans = 2
style = "caller"
output-format = "text"
extend-include = ["scripts/*.wsgi"]
extend-exclude = ["generated", "src/vendor"]
respect-gitignore = true
force-exclude = false
allow-reordering = false

[tool.wanna-split.lint]
select = ["ALL"]
ignore = ["WS203"]

[tool.wanna-split.lint.per-file-ignores]
"tests/**/*.py" = ["WS208", "WS209"]
```

To inherit settings, add `extend = "../pyproject.toml"` under
`[tool.wanna-split]`. Each pattern stays relative to the file that defines
it. Command-line patterns use the working directory. A name like
`generated` matches at any depth. Excluding a directory skips its descendants.

Child settings override inherited values, then command-line options take
precedence. `include`, `exclude`, `select` and `ignore` replace the corresponding
base lists. Their `extend-*` counterparts add entries across all levels.
For example, `--extend-exclude "archive"` keeps existing exclusions.

`allow-reordering = true` has the same effect as [the flag](#allow-one-line-to-move).
`--isolated` skips it with the other settings.

### Choose files

Directory and glob searches include `*.py`, `*.pyi` and `*.pyw` by default.
They skip common cache, virtual environment and build directories.
Use `exclude = []` to clear the default exclusions. Repeat `--include`,
`--exclude`, `--extend-include` or `--extend-exclude` for multiple patterns.
Searches respect `.gitignore` by default. Use `--no-respect-gitignore`
(`--no-gitignore`) to disable that filter.

An explicitly named file bypasses include patterns, exclusions and
`.gitignore`, so you can check a script with no extension. `--force-exclude`
or `force-exclude = true` applies the configured exclusions to explicit files
too. It leaves the other two filters off for these files.

### Choose rules

```sh
wanna-split --rules
wanna-split --select WS201,WS208 src
wanna-split --extend-ignore WS203,WS213 tests
```

All rules are enabled by default. `--select`, `--ignore`, `--extend-select`
and `--extend-ignore` accept comma-separated codes, prefixes such as `WS20`,
or `ALL`. The most specific match wins. An ignore wins a tie. For example,
`--select WS201 --ignore WS20` still selects `WS201`. All matching
`per-file-ignores` entries apply even to explicitly selected rules.

### Keep a function or block together

```python
def send_alerts(batch, send):  # wanna-split: ignore[WS201, WS204]
    # wanna-split: ignore[WS208]
    for alert in batch:
        send(alert)
```

The comment on `def` suppresses the listed rules throughout that function.
Nested functions have their own scope. A comment on a statement or directly
above it at the same indentation suppresses matching suggestions that overlap
that statement. On a block header, the scope includes its body and stops
before sibling branches such as `else`.

Use `# wanna-split: ignore` to suppress every rule in that scope.
Run with `--no-inline-ignores` to see what the comments hide.
