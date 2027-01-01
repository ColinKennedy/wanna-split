"""Neither the whole summary nor a prefix of the same appends is a step.

A useful helper leaves another meaningful step in its caller.
"""


def summarize(label, result):
    'One line per result.'
    parts = [label]
    target = result.get('target')
    if target:
        name = target.get('name') or target.get('class')
        parts.append(name)
    for key in ('method', 'sizes', 'value'):
        if key in result:
            parts.append(f'{key}={result[key]}')
    if result.get('items'):
        parts.append(str(result['items']))
    if result.get('pending'):
        parts.append('pending')
    return ' '.join(parts)
