# Lines that cannot move safely

Each file checks one decision of wanna-split: would the program still do the same if
exactly these lines became a helper? Here the answer is no.

```text
immovable/<topic>.py   the code, with the lines marked by hand
```

- `# split` ends the first and the last of these lines, after two spaces. A single line
  has one mark. wanna-split never sees the marks.
- There is no `after.py`, because the marked lines stay.
- wanna-split does suggest another split in the same code. If it suggests nothing at
  all, the example belongs in [`good`](../good/README.md).

The text at the top of a file says what would go wrong. The opposite is in
[`movable`](../movable/README.md).

[Examples of splits](../README.md) explains the names and other comments.
