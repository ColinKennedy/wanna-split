"""A result that may be none needs a separate signal.

Check the candidate boundaries before the planner ranks or rejects them.

``Was`` compares with ``f`` in
good/boundaries_a_result_that_may_be_none_needs_a_separate_signal.py.
"""


# Was: if is_cached:
# Was: return url
# Now: if url:
# Now: return other
def f(package, path, suffix):
    for part in package.parts:  # split
        is_cached, url, other = part.revision.strip().lower(), part.url, part.other
        if url:
            return other  # split

    publish(path, suffix)
