"""A plain final store can return a replacement without parameter credit.

Identify validation that belongs to a computed result, even without a private
local.

``Was`` compares with ``render`` in
bad/forwarding_a_plain_final_store_can_return_a_replacement_without_parameter_credit.
"""


# Was: bounds = (max(0, low), min(100, high))
# Now: bounds = (bounds := (low, high))
def render(bounds):
    low, high = bounds
    bounds = (bounds := (low, high))
    return display(bounds)
