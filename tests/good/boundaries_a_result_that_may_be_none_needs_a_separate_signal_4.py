"""A result that may be none needs a separate signal.

Check the candidate boundaries before the planner ranks or rejects them.

``Was`` compares with ``f`` in
good/boundaries_a_result_that_may_be_none_needs_a_separate_signal.py.
"""


# Was: return url
# Now: return None
def f(package, path, suffix):
    for part in package.parts:  # split
        is_cached, url, other = part.revision.strip().lower(), part.url, part.other
        if is_cached:
            return None  # split

    publish(path, suffix)
