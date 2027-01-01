# wanna-split

A Python linter that shows which lines could become private helpers and which names would disappear from the caller.

```python
# Before                                            # After
def send_alerts(batch, config, send):               def send_alerts(batch, config, send):
    raw = batch["target"]                               endpoint = _resolve_endpoint(batch, config)
    cleaned = raw.strip().lower()                       lines = _collect_alert_lines(batch, config)
    aliases = config["aliases"]                         if not lines:
    channel = aliases.get(cleaned, cleaned)                 return 0
    destinations = config["destinations"]               _send_in_chunks(endpoint, lines, config, send)
    endpoint = destinations[channel]                    return len(lines)

    seen = set()
    lines = []                                      def _resolve_endpoint(batch, config):
    for event in batch["events"]:                       target = batch["target"].strip().lower()
        if event["level"] < config["threshold"]:        channel = config["aliases"].get(target, target)
            continue                                    return config["destinations"][channel]
        key = event["id"]
        if key in seen:
            continue                                def _collect_alert_lines(batch, config):
        seen.add(key)                                   seen = set()
        title = event["title"].strip()                  lines = []
        lines.append(f"{key}: {title}")                 for event in batch["events"]:
                                                            if event["level"] < config["threshold"]:
    if not lines:                                               continue
        return 0                                            key = event["id"]
    limit = config["limit"]                                 if key in seen:
    for start in range(0, len(lines), limit):                   continue
        chunk = lines[start : start + limit]                seen.add(key)
        send(endpoint, "\n".join(chunk))                    title = event["title"].strip()
    return len(lines)                                       lines.append(f"{key}: {title}")
                                                        return lines


                                                    def _send_in_chunks(endpoint, lines, config, send):
                                                        limit = config["limit"]
                                                        for start in range(0, len(lines), limit):
                                                            chunk = lines[start : start + limit]
                                                            send(endpoint, "\n".join(chunk))
```

| [Before](https://github.com/ColinKennedy/wanna-split/blob/master/experiments/cases/alerts/source.py) | What the block does | [After](https://github.com/ColinKennedy/wanna-split/blob/master/documentation/examples/alerts.py) | Locals the caller can forget |
| --- | --- | --- | --- |
| **[2–7](https://github.com/ColinKennedy/wanna-split/blob/master/experiments/cases/alerts/source.py#L2-L7)** | Resolve the destination | `endpoint` | `raw`, `cleaned`, `aliases`, `channel`, `destinations` |
| **[9–19](https://github.com/ColinKennedy/wanna-split/blob/master/experiments/cases/alerts/source.py#L9-L19)** | Filter and deduplicate events, then format them | `lines` | `seen`, `event`, `key`, `title` |
| **[23–26](https://github.com/ColinKennedy/wanna-split/blob/master/experiments/cases/alerts/source.py#L23-L26)** | Send the lines in chunks | A call with side effects | `limit`, `start`, `chunk` |

## Install and run

Install from [PyPI](https://pypi.org/project/wanna-split/) with `python -m pip install wanna-split`
or build from a checkout with `cargo install --locked --path wanna-split`.

```sh
wanna-split --show-source --style caller experiments/cases/alerts/source.py
wanna-split --style caller src/
wanna-split --maximum-plans 3 --json "src/**/*.py"
wanna-split --rules
```

One plan can contain several helpers. `--maximum-plans 3` asks for up to three alternatives per function.
[`--show-source`](https://github.com/ColinKennedy/wanna-split/blob/master/documentation/designs/cli.md#preview-the-source) includes the full proposed blocks, including comments and literals. The linter never edits your files.
`--allow-reordering` also suggests blocks that can move once [one line leaves them](https://github.com/ColinKennedy/wanna-split/blob/master/documentation/designs/cli.md#allow-one-line-to-move).

In CI, run `wanna-split .` directly. It exits **0** for a clean run, **1**
for suggestions and **2** for errors.

## Configuration

Set project defaults in `pyproject.toml`. A single `*` stays in one folder.
`**` includes subfolders.

```toml
[tool.wanna-split]
include = ["src/**/*.py", "tests/*.py"]
extend-exclude = ["generated"]

[tool.wanna-split.lint]
ignore = ["WS213"]  # Helpers returning multiple values
```

Put `# wanna-split: ignore[WS201, WS208]` on a `def` line to silence
those rules for the function. Put it directly above a block to silence
just that block. See the [CLI guide](https://github.com/ColinKennedy/wanna-split/blob/master/documentation/designs/cli.md) for
per-file ignores, rule selection and overrides.

## Existing tools

Other tools can flag a function for review. wanna-split complements them by
suggesting specific blocks, their inputs and outputs, and the names a caller
could forget:

- [Pylint `R0914`](https://pylint.readthedocs.io/en/latest/user_guide/messages/refactor/too-many-locals.html) flags too many local variables. It reports 17 in `send_alerts` against a limit of 15; inlining two names clears the warning but leaves the delivery steps mixed with their details. wanna-split points to blocks that can become helpers.
- [Ruff `PLR0914`](https://docs.astral.sh/ruff/rules/too-many-locals/) also flags too many locals and recommends smaller functions. wanna-split proposes where to make those functions and what they need to receive and return.
- [wemake-python-styleguide `WPS210`](https://wemake-python-styleguide.readthedocs.io/en/latest/pages/usage/violations/complexity.html#wemake_python_styleguide.violations.complexity.TooManyLocalsViolation) flags too many local names. wanna-split shows which names each proposed extraction could hide from the caller.
- [Ruff `C901`](https://docs.astral.sh/ruff/rules/complex-structure/) measures decision paths. wanna-split identifies candidate blocks to extract, including useful groups of straight-line statements that a complexity score may not distinguish.
- [Radon `cc -s`](https://radon.readthedocs.io/en/latest/commandline.html#the-cc-command) scores functions by cyclomatic complexity. wanna-split gives you concrete ranges to review when deciding how to break a function into steps.

For example, `wanna-split --style caller` identifies lines 2–7 of `send_alerts`:
they take `batch` and `config`, return `endpoint` and hide five names. Keep
the suggestions that clarify the caller, then rerun your linters and tests.
