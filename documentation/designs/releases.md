# Releasing wanna-split

Every pull request bumps `package.version` in
[`wanna-split/Cargo.toml`](../../wanna-split/Cargo.toml). Use a higher
`MAJOR.MINOR.PATCH` number. Run `cargo check -p wanna-split` and commit
`Cargo.lock` with the manifest. The CLI, wheel, source distribution and Git tag
all use this version. The experiment runner has its own version.

## Before merging

The [CI workflow](../../.github/workflows/ci.yml) checks the proposed merge
against its base commit. For example, `0.1.10` passes after `0.1.9`. Reusing
`0.1.9`, downgrading, or selecting an existing tag fails. A base commit with
no CLI manifest permits the first release. A missing Git revision fails.

Run the comparison locally with Python 3.11 or later after fetching the base.

```sh
git fetch origin master
python .github/scripts/check_version.py origin/master
```

CI also runs rustfmt, Clippy, the Rust workspace tests and the Python
regressions. Requiring **Version bump** and **Format, lint and test** in the
branch rules makes GitHub block a merge when a check fails.

## Publisher setup

Before the first merge, add a [pending trusted publisher on PyPI](https://pypi.org/manage/account/publishing/).
Use project `wanna-split`, owner `ColinKennedy`, repository `wanna-split`,
workflow `release.yml` and environment `pypi`. Restrict the GitHub environment
to deployments from `master`. Only the PyPI job requests an identity token.
The [PyPI guide](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/)
explains first-time registration.

## After merging

The [release workflow](../../.github/workflows/release.yml) checks that the
commit pushed to `master` is the merge result of a PR into `master`. The top of
a stack counts too, if [every PR below it](../../.github/scripts/find_release.py)
merged in the same push. Only its version is published. A direct
push runs the quality checks and skips publication. For a merge, CI checks
the version against the previous tip of `master` and tests the merged tree.

The build installs and checks a wheel on each supported platform. Linux and
macOS have x86-64 and ARM64 builds. Windows has an x86-64 build. The GitHub
release tags the tested commit as `vMAJOR.MINOR.PATCH` and attaches the
executables from the installed wheels. PyPI receives the same wheels and
one source distribution.

If PyPI fails after the GitHub release succeeds, correct the publisher
settings and choose **Re-run failed jobs** on the original run. This reuses
the built files and skips distributions PyPI already accepted.
