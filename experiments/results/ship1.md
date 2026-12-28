# Shipping · ship1

[Source](../cases/shipping/source.py)

## Unaided

Editor `claude-haiku-5-5`

```python
def shipping_quote(order, carrier):
    destination = order["destination"]
    postal_code = destination["postal_code"]

    # Normalize the postal code and use its first three characters as the zone key.
    prefix = postal_code.replace(" ", "").upper()[:3]
    zone = carrier["zones"].get(prefix, "remote")
    rate = carrier["rates"][zone]

    total_grams = 0
    for item in order["items"]:
        total_grams += item["quantity"] * item["grams"]

    packed_grams = total_grams + carrier["packaging_grams"]

    # Round up to the next whole kilogram.
    billable_kilograms = (packed_grams + 999) // 1000

    cost = rate * billable_kilograms
    return max(cost, carrier["minimum"])
```

## Ranges · unaided

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
shipping_quote
Plan 1
Lines 2-9: (carrier, order) -> rate
Lines 11-18: (carrier, order) -> kilograms
```

```python
def _rate(carrier, order):
    destination = order["destination"]
    postal_code = destination["postal_code"]
    compact_code = postal_code.replace(" ", "").upper()
    prefix = compact_code[:3]
    zones = carrier["zones"]
    zone = zones.get(prefix, "remote")
    rates = carrier["rates"]
    return rates[zone]


def _kilograms(carrier, order):
    total_grams = 0
    for item in order["items"]:
        quantity = item["quantity"]
        unit_grams = item["grams"]
        total_grams += quantity * unit_grams
    packed_grams = total_grams + carrier["packaging_grams"]
    return (packed_grams + 999) // 1000


def shipping_quote(order, carrier):
    rate = _rate(carrier, order)
    kilograms = _kilograms(carrier, order)
    cost = rate * kilograms
    return max(cost, carrier["minimum"])
```

### A = guided, B = unaided

Judge `claude-sonnet-5-6` chose **unaided**.

Both are correct and readable. A's `shipping_quote` shows the top-level formula (rate × billable kilograms, floored at `carrier["minimum"]`), and `_rate` and `_kilograms` give the two stages names. However, their names hide important decisions: the "remote" fallback and postal-code normalization sit inside `_rate`, and round-up-to-whole-kilogram plus packaging weight sit inside `_kilograms`. A reader explaining the rules must follow both calls, which take `(carrier, order)` in the reverse order of the public signature. B is a short linear function where every rule is visible in execution order. For example, the fallback zone is changed directly at `carrier["zones"].get(prefix, "remote")`, and rounding at `billable_kilograms`, with comments marking the normalization and round-up steps. The name `billable_kilograms` also conveys intent better than A's `kilograms`. A's separation would help if the stages were larger or reused, but here it mostly adds navigation, so B has a modest edge.

Risk reported by the judge — none

### A = unaided, B = guided

Judge `claude-sonnet-5-6` chose **unaided**.

A reads as one short linear sequence: normalize the postcode, look up the zone and rate, total the grams, add packaging, round up to whole kilograms, then apply the minimum. Names such as `packed_grams` and `billable_kilograms` carry the intent, and the unknown-prefix fallback to "remote" is visible directly in `shipping_quote`, where you would change it. Its one compressed line, which strips spaces, uppercases and slices the prefix, is explained by a comment, and the `(packed_grams + 999) // 1000` rounding is labelled too. B's entry point gives a clean outline of rate times weight with a minimum charge, but changing the "remote" fallback means going into `_rate`, and the packaging and round-up rules are in `_kilograms`. The name `_rate` hides that it also normalizes the postcode and picks a zone, and `_kilograms` does not say the result is rounded-up billable weight. Both helpers also take `(carrier, order)`, the reverse of the public signature. For a function this small, the extra navigation in B is not repaid.

Risk reported by the judge — none

## Deep · unaided

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
Let the caller describe the steps and final decision. Name each helper for the result or rule it owns. Skip any split that adds indirection without clarifying the caller.
Indented ranges are optional helpers inside the parent. Extract innermost first.
shipping_quote
Plan 1
Lines 2-9: (carrier, order) -> rate
  Keep internal: compact, destination, prefix, rates, raw_code, zone, zones
  Lines 2-7: (carrier, order) -> zone
    Keep internal: compact, destination, prefix, raw_code, zones
    Lines 2-5: (order) -> prefix
      Keep internal: compact, destination, raw_code
Lines 11-18: (carrier, order) -> kilograms
  Keep internal: grams, item, packaging, packed, quantity, unit_weight
  Lines 11-15: (order) -> grams
    Keep internal: item, quantity, unit_weight
```

```python
def shipping_quote(order, carrier):
    rate = _rate_for(carrier, order)
    kilograms = _billable_kilograms(order, carrier)
    cost = rate * kilograms
    return max(cost, carrier["minimum"])


def _postal_prefix(order):
    raw_code = order["destination"]["postal_code"]
    compact = raw_code.replace(" ", "").upper()
    return compact[:3]


def _zone_for(carrier, order):
    prefix = _postal_prefix(order)
    return carrier["zones"].get(prefix, "remote")


def _rate_for(carrier, order):
    zone = _zone_for(carrier, order)
    return carrier["rates"][zone]


def _total_grams(order):
    grams = 0
    for item in order["items"]:
        quantity = item["quantity"]
        unit_weight = item["grams"]
        grams += quantity * unit_weight
    return grams


def _billable_kilograms(order, carrier):
    grams = _total_grams(order)
    packaging = carrier["packaging_grams"]
    packed = grams + packaging
    return (packed + 999) // 1000
```

### A = guided, B = unaided

Judge `claude-sonnet-5-6` chose **unaided**.

B reads top to bottom in one place: normalize the postal code, look up the zone and rate, sum item weights, add packaging, round up to whole kilograms, then apply the minimum. Names such as `total_grams`, `packed_grams` and `billable_kilograms` carry the intent, and the fallback to the "remote" zone is visible directly in `shipping_quote`, where you would change it. A's entry point is a tidy summary, and `_billable_kilograms` is a reasonably useful abstraction. However, finding the "remote" fallback means going from `shipping_quote` through `_rate_for` to `_zone_for`, and the normalization rule is one level further down in `_postal_prefix`. Several of these are thin wrappers, and the argument order is inconsistent (`_rate_for(carrier, order)` versus `_billable_kilograms(order, carrier)`), which adds tracing effort. B's one weakness is the unnamed constants in `(packed_grams + 999) // 1000` and `[:3]`, though comments explain both, and A leaves them unexplained.

Risk reported by the judge — none

### A = unaided, B = guided

Judge `claude-sonnet-5-6` chose **unaided**.

A reads top to bottom as one short function: normalize the postal prefix, find the zone and rate, sum item weights, add packaging, round up to whole kilograms, apply the minimum. Intermediate names such as total_grams, packed_grams and billable_kilograms make each step clear. The fallback to the "remote" zone is visible in shipping_quote where the zone is looked up, so it is easy to find and change. The comment on the rounding line explains the (packed_grams + 999) // 1000 expression, although 999 and 1000 remain unnamed. B's entry point gives a clean summary of rate, weight and minimum, and _billable_kilograms is a reasonably focused helper. However, finding the "remote" fallback means going from shipping_quote to _rate_for to _zone_for, and changing how postal codes are normalized means going one level further to _postal_prefix. _rate_for and _zone_for mostly forward single lookups. The argument order also switches between (carrier, order) and (order, carrier), which adds effort and invites mistakes. B leaves the rounding expression unexplained.

Risk reported by the judge — none

## Caller · disagreement

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
Let the caller describe the steps and final decision. Name each helper for the result or rule it owns. Skip any split that adds indirection without clarifying the caller.
shipping_quote
Plan 1
Lines 2-9: (carrier, order) -> rate
  Keep internal: compact, destination, prefix, rates, raw_code, zone, zones
Lines 11-18: (carrier, order) -> kilograms
  Keep internal: grams, item, packaging, packed, quantity, unit_weight
```

```python
def _destination_rate(carrier, order):
    destination = order["destination"]
    raw_code = destination["postal_code"]
    compact = raw_code.replace(" ", "").upper()
    prefix = compact[:3]
    zones = carrier["zones"]
    zone = zones.get(prefix, "remote")
    rates = carrier["rates"]
    return rates[zone]


def _billable_kilograms(carrier, order):
    grams = 0
    for item in order["items"]:
        quantity = item["quantity"]
        unit_weight = item["grams"]
        grams += quantity * unit_weight
    packaging = carrier["packaging_grams"]
    packed = grams + packaging
    return (packed + 999) // 1000


def shipping_quote(order, carrier):
    rate = _destination_rate(carrier, order)
    kilograms = _billable_kilograms(carrier, order)
    cost = rate * kilograms
    return max(cost, carrier["minimum"])
```

### A = unaided, B = guided

Judge `claude-sonnet-5-6` chose **guided**.

In B, `shipping_quote` reads as a short statement of the pricing rule: rate by destination, times billable kilograms, floored at `carrier["minimum"]`. `_destination_rate` and `_billable_kilograms` are focused and well named, so a maintainer can change the `"remote"` zone fallback or the round-up-to-kilogram rule in an obvious place and skip the other. Its drawbacks are step-by-step temporaries (`compact`, `zones`, `rates`, `quantity`, `unit_weight`) that add noise, the unexplained `999`/`1000`, and helpers that take `(carrier, order)`, reversed from the public `(order, carrier)`. A is a clear linear function with tighter code, better unit-bearing names (`total_grams`, `packed_grams`, `billable_kilograms`) and helpful comments on postal normalization and rounding up. It is very nearly as easy to follow, but the entry point mixes parsing and weight accumulation with the final pricing rule. B's edge from naming the two stages is slight.

Risk reported by the judge — Both behave like the original. An unknown postal prefix silently falls back to the "remote" zone, and a carrier with no rate for the resolved zone raises KeyError. Only ASCII spaces are stripped from postal codes, so tabs or other whitespace could cause a silent misclassification as remote.

### A = guided, B = unaided

Judge `claude-sonnet-5-6` chose **unaided**.

Both keep the original order of operations and are easy to follow. B is a short linear function where every decision is visible at the entry point: postal-code normalization, the "remote" fallback, packaging weight, whole-kilogram round-up and the carrier minimum. For example, the fallback is changed directly on the `zone = carrier["zones"].get(prefix, "remote")` line. Names such as `total_grams`, `packed_grams` and `billable_kilograms` state units and intent, and short comments explain the prefix and the `+ 999) // 1000` rounding. A has a clean four-line entry point, and `_billable_kilograms` is a well-named home for the rounding rule. However, `_destination_rate` hides the "remote" fallback behind a name that does not suggest it, so a reader has to open the helper to find that policy. Its helpers also take `(carrier, order)`, the reverse of the public `(order, carrier)`, and keep many one-use intermediates. For a function this small, the extra navigation gains little, so B is modestly easier to understand and change.

Risk reported by the judge — No behavioral change is apparent in either version. Both keep the original behavior where an unrecognized postal prefix silently falls back to the "remote" zone.
