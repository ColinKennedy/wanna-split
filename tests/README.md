# Examples of splits

Each topic shows one rule as ordinary Python.

- `bad/<topic>/`: wanna-split found something to split. `before.py` is the original,
  and `after.py` has the best plan carried out.
- `good/<topic>.py`: the code is fine as it is, and wanna-split suggests nothing.

The start of a topic's name is the kind of code it is about, such as `mutation`.
A helper is named after the lines that it came from. The comment above it has the
[code of the suggestion](../documentation/designs/splits.md#codes) and the values
that it changes in place. `# Was` and `# Now` show how an example differs from a
similar one.

`# split` after a line asks another question: can the lines from the first mark to
the last one become a helper at all? `after.py` moves the fewest lines around them that
can. In `good`, there are none. A name that ends in `_with_more_lines` means that the
marked lines cannot move alone, only together with others. Without this comment, the
files show what wanna-split suggests by itself.

## Add or change an example

1. Write `bad/<topic>/before.py` or `good/<topic>.py`. If the module replaces a builtin, as
   in `from lib import len`, then give that example a topic of its own. It affects every
   function in the file.
2. Run `python -B experiments/fixtures.py --update`. It writes `after.py`, and tells you if
   the example belongs on the other side.
3. Read `after.py` and the rest of the diff. CI only checks that they match what
   wanna-split does, not that it makes sense.

Tests of the report text, the settings and the command line are in
[`wanna-split/tests`](../wanna-split/tests).
