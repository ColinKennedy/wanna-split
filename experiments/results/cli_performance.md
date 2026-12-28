# CLI runtime on a Python project

On Windows x86-64, the median time for `wanna-split .` fell from 8.40 s
to 0.94 s. Both builds reported the same 576 functions across 200 files.
The text and JSON reports matched byte for byte. The new CLI signaled the
findings with status 1. Version 0.1.1 returned 0.

| Command arguments | PyPI 0.1.1 | Release build 0.1.2 | Runs per binary |
| --- | ---: | ---: | ---: |
| `. --show-files` | 0.32 s | 0.32 s | 3 |
| `.` | 8.40 s | 0.94 s | 5 |
| `. --json` | 8.32 s | 1.08 s | 3 |

## Inputs and timing

The 320 Python files and 9 stubs match
[clew at 939c584](https://github.com/ColinKennedy/clew/tree/939c5846e779fedec2cb898f1336410ea6d9fddc).
The input also included the root `.gitignore` and `pyproject.toml`, with
`wanna-split~=0.1.1` added to the development dependencies. There were no
project-specific split rules. No Python from the project was executed.

We timed each process from launch through exit with stdout captured,
alternating which binary ran first. The measurement includes startup, file
discovery, analysis and rendering. It excludes installation and `uv run`.
The host exposed 56 logical processors. The CLI used at most eight, so the
ratio will vary on smaller CI machines and on projects dominated by one file.

## What changed

Profiling a separate 271-file revision showed that candidate scans spent
much of their time following control flow and combining sets of variables.
The first 64 variable IDs now fit in one integer, with additional storage
for higher IDs. Iteration visits only the IDs present in a set. This change
alone roughly halved elapsed time on that sample.

The planner also skips evidence scoring when its earlier checks have
already settled the choice. Independent files can run concurrently.
Each file keeps a slot in the original discovery order so the report
does not depend on which worker finishes first.
