# Examples of lines that can move

Read [`README.md`](README.md) for the meaning and structure of this folder.

- **Add** `<topic>/before.py` with `# split` marks when wanna-split wrongly refuses to
  move some lines, or to show the limit of a safety rule.
- **Change** the marks only to ask about other lines. To cover another case, add a topic
  with the next number, such as `_2`.
- **Never edit `after.py`** by hand.
- **Do not judge** these by how they read. They only have to be safe.
- **Move** an example only if the lines are in fact unsafe. Then it goes to
  `../immovable/<topic>.py`, or to `../good/<topic>.py` if wanna-split suggests nothing.
  If the lines are safe and wanna-split refuses, you have found a bug.
- **Remove** an example only if its rule is gone or another example shows the same.

After every change, run `python -B experiments/fixtures.py --update` from the root of
the repository. It writes every `after.py` and names the folder of a misplaced
example. Move the file yourself, and fix any ``Was`` reference to its old path.
