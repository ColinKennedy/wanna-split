# Repository Guidelines

`wanna-split` estimates how long a person takes to read each Python
function and recommends where to split the long ones.

Whenever you write a new feature, look at `documentation/` first.

## Checks

Run all of these before calling work done. For each PR, [bump the CLI
version](documentation/designs/releases.md) and commit the updated lockfile.

- `cargo fmt --all -- --check`
- `cargo clippy --all-targets -- -D warnings`
- `cargo test`
