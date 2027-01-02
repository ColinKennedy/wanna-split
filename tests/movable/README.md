# Lines that can move safely

Each folder checks one decision of wanna-split: would the program still do the same if
exactly these lines became a helper? Here the answer is yes.

This is not advice. Nobody has to want the split, and `after.py` can look silly. An
example of a good suggestion belongs in [`bad`](../bad/README.md).

```text
movable/<topic>/
    before.py   the original code, with the lines marked by hand
    after.py    the same code with exactly those lines moved, generated
```

`# split` ends the first and the last line that should move, after two spaces. A single
line has one mark:

```python
def show(item):
    raw = item.code  # split
    label = raw.strip()  # split
    return label
```

wanna-split never sees the marks, because it gets a copy without them.

A wrong decision could break code. The helper could fail to return a value that the
caller still needs, get a variable that has no value yet, or delete a temporary folder
too early.

[Examples of splits](../README.md) explains the names and other comments.
