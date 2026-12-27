# Score reading time and recommend splits

Existing linters count branches, statements or variables. AIs satisfy those with
the smallest possible edit, such as merging two lines, and the result is no
easier to read. Counting spoken words removes that shortcut because merged lines
still have the same words.

## Evidence so far

Eight readable functions from `rez_developer_packages` had their helpers inlined
by hand. The originals take 8 to 33 seconds and the inlined versions take 32 to
116. The original helper boundaries are known, so they also test the splits: 19
of 21 are found with at least half overlap and 13 are nearly exact.

The split rules were adjusted while looking at these same eight functions. Treat
those results as a best case until they are repeated on other code.

## Known gaps

- `_bump` in `rez_batch_plugins` is hard to read because it mixes levels of
  detail, but it is only 22 seconds long. No length limit catches it without also
  catching good functions.
- A long, flat list of calls such as an `argparse` setup has few clean
  boundaries. The splits found there are poor.
- An AI can lower a score with badly named helpers.

## Next

- Test the splits on functions that were not used to adjust the rules.
- Time real people and set `words-per-minute` from the result.
