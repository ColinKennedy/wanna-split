# Examples with a suggestion

Read [`README.md`](README.md) for the meaning and structure of this folder.

- **Add** `<topic>/before.py` when wanna-split should suggest a split that it did not
  suggest before, or when a bug gave a wrong one. Use one example for each folder.
- **Change** `before.py` only if it no longer shows its rule. To cover another case, add
  a topic with the next number, such as `_2`.
- **Never edit `after.py`** by hand. If it looks wrong, fix the planner.
- **Review** every `after.py` that your change rewrites. It has to do the same as
  `before.py` and be easier to read. CI only checks that it is up to date.
- **Move** an example to `../good/<topic>.py` if wanna-split is right to suggest nothing.
  If it should suggest something, you have found a bug. Do not move the file.
- **Remove** an example only if its rule is gone or another example shows the same.

After every change, run `python -B experiments/fixtures.py --update` from the root of
the repository. It writes every `after.py` and names the folder of a misplaced
example. Move the file yourself, and fix any ``Was`` reference to its old path.
