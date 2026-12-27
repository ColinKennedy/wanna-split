def get_replacement_indices(names, parts):
    """Find the start and end indices of some import that need to be changed by `move_break`.

    Args:
        names (iter[:class:`parso.python.tree.Name`]):
            The nodes that represent some Python import namespace.
        parts (iter[str]):
            Some tokens that should match with all or part of `names`,
            in the same order. This parameter is used to figure out if
            any part of `names` will be overwritten by other functions.

    Returns:
        tuple[int, int]:
            The start and end index. If no part of `parts` matches with
            `names`, this function returns (-1, -1).

    """
    names_to_change = []

    for name, old in zip(names, parts):
        if name.value == old:
            names_to_change.append(name)
        else:
            break

    if not names_to_change:
        return [-1, -1]

    parent = names_to_change[0].parent
    indices = {parent.children.index(name) for name in names_to_change}
    start = min(indices)
    end = max(indices)

    return start, end
