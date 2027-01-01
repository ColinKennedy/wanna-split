# Repository Guidelines

`wanna-split` recommends groups of Python statements that could become
private helpers. The CLI and the evaluation runner use the same planner.

Whenever you write a new feature, look at `documentation/` first.

Show what a rule does with Python files in [`tests/`](tests/README.md): `before.py` and
`after.py` for code to split, or one file for code that stays. Use Rust tests for
everything else.

## Checks

Run all of these before calling work done. For each PR, [bump the CLI
version](documentation/designs/releases.md) and commit the updated lockfile.

- `cargo fmt --all -- --check`
- `cargo clippy --all-targets -- -D warnings`
- `cargo test`
- `python -B experiments/fixtures.py`, which compares `tests/` with what wanna-split does
- `ruff check .`
- `colint .`, after `deadcode` and `privata` pass
- `cargo run --release --locked -p wanna-split -- .`
- `make-space check .`
- `python .github/scripts/run_privata.py` (runs `privata` from `privatable`)
- `deadcode .` (from `lapsed`)
- `mypy`, then `MYPYPATH=. mypy -m experiments.holdout.study -m experiments.holdout.test_study -m experiments.results.holdout_export`
