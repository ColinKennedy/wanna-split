# Code that is fine as it is

Each file is one example where wanna-split suggests nothing.

```text
good/<topic>.py   the code, written by hand
```

- There is no `after.py`, because nothing changes.
- Each file has one example, usually one function. A second one is only there if the
  first needs it.
- A few files have `# split` comments. They check that the marked lines cannot move
  safely. See [`immovable`](../immovable/README.md).

These examples keep wanna-split quiet where a split would be wrong or would not help.

[Examples of splits](../README.md) explains the names and comments.
