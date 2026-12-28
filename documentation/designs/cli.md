# wanna-split

Find groups of Python statements that could become private helpers. Each
recommendation shows which lines move together, which values cross the
boundary and which local names disappear from the caller.

```sh
python -m pip install wanna-split
wanna-split example.py
```

The CLI reads Python source without importing or modifying it. The default
report shows one plan per function. A single plan can suggest several
helpers. When there are no recommendations, the text report stays silent.

To compare alternatives, run `wanna-split --maximum-plans 3 example.py`.
To process the findings in another tool, run `wanna-split --json example.py`.
JSON includes an entry for each input file, even when its findings are empty.

Review the proposed boundaries before extracting anything. Calls can change
state or raise exceptions, so keep the original execution order.
