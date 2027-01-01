# Examples of splits

Each topic shows one example as ordinary Python. Topics that end in a number, such as
`_2`, are variants of the same rule.

- `bad/<topic>/`: wanna-split found something to split. `before.py` is the original,
  and `after.py` has the best plan carried out.
- `good/<topic>.py`: the code is fine as it is, and wanna-split suggests nothing.

The start of a topic's name is the kind of code it is about, such as `mutation`.
A helper is named after the lines that it came from. The comment above it has the
[code of the suggestion](../documentation/designs/splits.md#codes) and the values
that it changes in place. `# Was` and `# Now` show how an example differs from a
similar one.

`# split` after a line asks another question: can the lines from the first mark to
the last one become a helper at all? In `bad` they can, and `after.py` moves exactly
those. In `good` they cannot. wanna-split never sees the comment, because it gets a copy
without it. Examples without the comment show what wanna-split suggests by itself.

## Add or change an example

1. Write `bad/<topic>/before.py` or `good/<topic>.py`. Keep to one example for
   each topic, and give a variant the next number.
2. Run `python -B experiments/fixtures.py --update`. It writes `after.py`, and tells you if
   the example belongs on the other side.
3. Read `after.py` and the rest of the diff. CI only checks that they match what
   wanna-split does, not that it makes sense.

Tests of the report text, the settings and the command line are in
[`wanna-split/tests`](../wanna-split/tests).
