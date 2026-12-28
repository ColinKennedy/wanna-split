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

Run `wanna-split --style caller experiments/cases/alerts/source.py` on the
[original function](experiments/cases/alerts/source.py). It finds three
groups of lines that can hide 12 local names from the caller.

| Lines | What the block does | What the caller gets | Locals the caller can forget |
| --- | --- | --- | --- |
| **[2–7](experiments/cases/alerts/source.py#L2-L7)** | Resolve the destination | `endpoint` | `raw`, `cleaned`, `aliases`, `channel`, `destinations` |
| **[9–19](experiments/cases/alerts/source.py#L9-L19)** | Filter and deduplicate events, then format them | `lines` | `seen`, `event`, `key`, `title` |
| **[23–26](experiments/cases/alerts/source.py#L23-L26)** | Send the lines in chunks | A call with side effects | `limit`, `start`, `chunk` |

In the [refactored version](documentation/examples/alerts.py), you can see
when delivery is skipped and what count is returned without reading the
deduplication loop. An empty batch still works without a configured `limit`.

## Install and run

After the first [release](https://github.com/ColinKennedy/wanna-split/releases), install with `python -m pip install wanna-split`. With Rust installed, you can build directly from a checkout today with `cargo install --locked --path wanna-split`.

```sh
wanna-split alerts.py
wanna-split --style caller alerts.py
wanna-split --maximum-plans 3 --json alerts.py
```

One plan can contain several helpers. `--maximum-plans 3` asks for up to three alternative plans. Text output stays silent when there is no suggestion. The linter never edits your files.

## How it fits with other tools

These are results for the **before** example with the listed checks and their default limits.

| Tool | What it tells you about `send_alerts` |
| --- | --- |
| [Ruff](https://docs.astral.sh/ruff/rules/complex-structure/) | Passes McCabe complexity (`C901`), [branch count](https://docs.astral.sh/ruff/rules/too-many-branches/) (`PLR0912`) and [statement count](https://docs.astral.sh/ruff/rules/too-many-statements/) (`PLR0915`). |
| [wemake-python-styleguide](https://wemake-python-styleguide.readthedocs.io/en/latest/pages/usage/violations/complexity.html) | Reports 14 local variables against a limit of 5 (`WPS210`). |
| [Pylint](https://pylint.readthedocs.io/en/latest/user_guide/messages/refactor/too-many-locals.html) | Reports 17 locals including the three parameters, against a limit of 15 (`R0914`). |
| [Radon](https://radon.readthedocs.io/en/latest/commandline.html) | Rates the function B with a cyclomatic complexity of 6 (`radon cc -s`). |
| **wanna-split** | Shows three candidate ranges, what crosses each boundary and the 12 names those helpers can hide. |

Run Ruff for routine checks. Use wemake or Pylint to enforce your team's limits, or Radon to prioritize complex functions. Run `wanna-split` on the files you're reviewing, even when they pass those limits. Keep a split if the caller reads more clearly, then rerun your linters and tests.
