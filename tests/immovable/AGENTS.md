# Examples of lines that cannot move

Read [`README.md`](README.md) for the meaning and structure of this folder.

- **Add** `<topic>.py` with `# split` marks when wanna-split wrongly allows some lines to
  move. Say at the top of the file what would go wrong.
- **Change** the marks only to ask about other lines. To cover another case, add a topic
  with the next number, such as `_2`.
- **Never add an `after.py`** or a folder for a topic.
- **Be careful** if an example wants to go to `movable`. wanna-split now thinks that the
  lines are safe. Show that this is true first, because a mistake here breaks code.
- **Move** an example to `../good/<topic>.py` if wanna-split no longer suggests any other
  split in it, and that is right.
- **Remove** an example only if its rule is gone or another example shows the same.

After every change, run `python -B experiments/fixtures.py --update` from the root of
the repository. It writes every `after.py` and names the folder of a misplaced
example. Move the file yourself, and fix any ``Was`` reference to its old path.
