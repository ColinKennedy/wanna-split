# Understand `return` and `raise`, and give findings a code

A `return` or a `raise` is strong evidence of where a function separates, but
each one changes what the caller has to do. The report has to say that exactly,
because the AI that reads it will do what it says.

## Insights

- Comparing nested blocks is not enough to know what a `return` or `raise` rules
  out. Following every path is, and it needs no special cases for each statement.
- `None` can mean "carry on" whenever no early result can be `None`. One check,
  `is not None`, is right for every guard. A truth test is not.
- The dangerous mistakes are about values that never come back: an error leaves
  the new function, and a handler outside of it reads an old value.

## Evidence so far

Every possible run in 40 small functions, each with a known trap, was moved by a
script and both versions were run. Another 3,600 random functions were checked
the same way with up to 25 runs each. Behavior only changed in splits that the
report marks with "might have no value", and those are never clean. Random
functions found one mistake that the written examples did not: `suppress` was
treated as hiding every kind of error.

Those functions test whether a split is safe. They say nothing about whether it
is a good idea.

## Known gaps

- "Give back the value, or `None` to stop" is often a good function when an early
  return has nothing to give. The program does not suggest it.
- `yield from` could move a run with a `yield`.
- An early return of a checked attribute, such as `self.url`, needs a signal.
- `sys.exit()` is not known to stop the function.
