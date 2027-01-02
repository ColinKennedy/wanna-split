# Examples without a suggestion

Read [`README.md`](README.md) for the meaning and structure of this folder.

- **Add** `<topic>.py` when wanna-split suggested something wrong or useless, or to show
  the limit of a rule. Use one example for each file.
- **Change** a file only if it no longer shows its rule. To cover another case, add a
  topic with the next number, such as `_2`.
- **Never add an `after.py`** or a folder for a topic.
- **Move** an example to `../bad/<topic>/before.py` if a new suggestion for it is an
  improvement. If it is not, you have found a bug. Do not move the file.
- **Remove** an example only if its rule is gone or another example shows the same.

After every change, run `python -B experiments/fixtures.py --update` from the root of
the repository. It writes every `after.py` and names the folder of a misplaced
example. Move the file yourself, and fix any ``Was`` reference to its old path.
