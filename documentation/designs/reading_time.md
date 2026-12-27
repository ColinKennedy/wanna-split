# Reading time

A function's score is how long a person would take to read it, estimated from
the words they would say out loud. `_get_foo_bar(settings='fizz buzz')` is read
as "get foo bar settings fizz buzz". Each word then adds to the time according to
its weight.

## What counts

- Names split on underscores and capital letters. `HTTPResponse` is two words.
- Keywords, numbers and the text of strings count.
- An operator between two values is one word. `a * b` is "a times b".
- Punctuation, comments and docstrings are free.
- A nested function counts towards the function around it, and also has its own
  score.

The default speed is 200 words per minute. It has not been measured against
real readers. It scales every score equally, so it never changes which of two
functions is longer.

## Limits

The scoring library classifies a function as soft above 30 seconds
and hard above 45 seconds by default. The [planner](splits.md) runs
independently of these classifications. Its CLI reports suggestions
without failing CI over reading time. In
`rez_developer_packages`, about 13% of functions are over 30 seconds and 4% are
over 45.

A short function can still be hard to read. Length does not notice a bad name,
or a step that mixes high and low levels of detail.

## Weights

Every kind of word has a weight that says how much it counts. 1 is in full, 0.5
is half, 0 is free and below 0 is a reward that lowers the score. The preset
counts everything in full except for argument names. The scoring library exposes the weights as TOML.

| Part | Example | Preset |
|---|---|---|
| `names` | `get_foo` | 1 |
| `keywords` | `if`, `return` | 1 |
| `operators` | `+`, `==` | 1 |
| `numbers` | `10` | 1 |
| `strings` | `"fizz buzz"` | 1 |
| `annotations` | `: int` | 1 |
| `argument-names` | the `force` in `copy(path, force=True)` | 0 |
| `plain-arguments` | the `path` in `copy(path, force=True)` | 1 |
| `import-namespaces` | the `os.path.` in `os.path.join()` | 1 |

A word can be several parts at once. `path` above is a name and a plain
argument. Its weights multiply, and the result is a reward if any of them is. A
function never takes less than 0 seconds.

### Argument names

Argument names are free so that `copy(path, force=True)` costs the same as
`copy(path, True)`. If they counted, dropping a helpful name would improve the
score. The values still count, so a call with 20 arguments is still long.

A reward goes further and makes named arguments cheaper than unnamed ones. It
applies to each word, so long argument names earn more than short ones. A large
reward can hide a call that has too many arguments.

### Plain arguments

A plain argument is a name, a dotted name or a literal. It only passes a value
along and is easy to skim. An argument that does work, such as `sorted(names)`,
is not plain.

### Import namespaces

At 0, `os.path.join()` is only "join". This works for anything that the file
imports. A variable or a parameter with the same name as an import is not a
namespace. Python source does not say whether an imported name is a module or an
object, so `os.environ.items()` is only "items".

The preset counts namespaces because repeating `os.path.dirname` is part of what
makes low-level code slow to read.
