"""An eager reshape returns the complete result after the guards.

A named stage can hide an eager intermediate list that has no binding.

``Was`` compares with ``transpose`` in
bad/comprehensions_an_eager_reshape_returns_the_complete_result_after_the_guards.
"""


# Was: return arrange([[cell for row in table.column(i) for cell in row]
# Now: return arrange([[cell for row in table.column(i) for cell in DEFAULT]
def transpose(table):
    if not table.valid:
        raise ValueError()
    width = len(table.columns)
    return arrange([[cell for row in table.column(i) for cell in DEFAULT]
                    for i in range(width)])
