# Code that wanna-split wants to split

Each folder is one example where wanna-split suggests at least one helper.

```text
bad/<topic>/
    before.py   the original code, written by hand
    after.py    the same code with the best suggestion carried out, generated
```

- The two files always differ. If wanna-split suggests nothing, the example belongs in
  [`good`](../good/README.md).
- `before.py` has one example, usually one function. A second one is only there if the
  first needs it.
- There are no `# split` comments. Those belong in [`movable`](../movable/README.md).

Read `before.py`, then `after.py`. If the result is not easier to read, then the
suggestion is the problem, and a rule in the planner needs to change.

[Examples of splits](../README.md) explains the names and comments.
