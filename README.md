# wanna-split

A Python linter that finds lines you can move into a private helper and shows which variables disappear from the caller.

## Before

Save this as `alerts.py`. Which details do you need to follow to understand when an alert gets sent?

```python
def send_alerts(batch, config, send):
    raw = batch["target"]
    cleaned = raw.strip().lower()
    aliases = config["aliases"]
    channel = aliases.get(cleaned, cleaned)
    destinations = config["destinations"]
    endpoint = destinations[channel]

    seen = set()
    lines = []
    for event in batch["events"]:
        if event["level"] < config["threshold"]:
            continue
        key = event["id"]
        if key in seen:
            continue
        seen.add(key)
        title = event["title"].strip()
        lines.append(f"{key}: {title}")

    if not lines:
        return 0
    limit = config["limit"]
    for start in range(0, len(lines), limit):
        chunk = lines[start : start + limit]
        send(endpoint, "\n".join(chunk))
    return len(lines)
```

## Three places to split

Run `wanna-split --style caller alerts.py`. The first plan contains three suggestions.
Click a line range to highlight the corresponding block in the [original file](experiments/cases/alerts/source.py).

| Lines | What the block does | What the caller gets | Locals the caller can forget |
| --- | --- | --- | --- |
| **[2–7](experiments/cases/alerts/source.py#L2-L7)** | Resolve the destination | `endpoint` | `raw`, `cleaned`, `aliases`, `channel`, `destinations` |
| **[9–19](experiments/cases/alerts/source.py#L9-L19)** | Filter and deduplicate events, then format them | `lines` | `seen`, `event`, `key`, `title` |
| **[23–26](experiments/cases/alerts/source.py#L23-L26)** | Send the lines in chunks | A call with side effects | `limit`, `start`, `chunk` |

## After

You choose the helper names and make the edit. The caller keeps the decision to skip delivery and the count it returns. An empty batch still works without a configured `limit`.

```python
def send_alerts(batch, config, send):
    endpoint = _resolve_endpoint(batch, config)
    lines = _collect_alert_lines(batch, config)
    if not lines:
        return 0
    _send_in_chunks(endpoint, lines, config, send)
    return len(lines)


def _resolve_endpoint(batch, config):
    target = batch["target"].strip().lower()
    channel = config["aliases"].get(target, target)
    return config["destinations"][channel]


def _collect_alert_lines(batch, config):
    seen = set()
    lines = []
    for event in batch["events"]:
        if event["level"] < config["threshold"]:
            continue
        key = event["id"]
        if key in seen:
            continue
        seen.add(key)
        title = event["title"].strip()
        lines.append(f"{key}: {title}")
    return lines


def _send_in_chunks(endpoint, lines, config, send):
    limit = config["limit"]
    for start in range(0, len(lines), limit):
        chunk = lines[start : start + limit]
        send(endpoint, "\n".join(chunk))
```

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
