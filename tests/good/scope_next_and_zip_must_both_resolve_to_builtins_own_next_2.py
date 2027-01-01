"""Next and zip must both resolve to builtins.

``Was`` compares with ``select`` in
bad/scope_a_first_match_can_keep_the_search_key_and_iterables_private.
"""


# Now: from custom import next
# Now: 
def select(menu, title):
    candidates = menu.items
    labels = [clean(item.text) for item in candidates]
    wanted = title.casefold()
    selected = next((c for c, lab in zip(candidates, labels, strict=True) if lab.casefold() == wanted), None)
    return show(selected)


from custom import next
