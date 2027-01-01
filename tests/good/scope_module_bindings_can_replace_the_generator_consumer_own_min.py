"""Module bindings can replace the generator consumer.

The spelling in another scope does not shadow this module's builtin.
"""

vals = [min for min in xs]


def other(min): return min
