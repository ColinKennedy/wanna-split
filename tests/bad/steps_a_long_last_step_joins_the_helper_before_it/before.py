"""A long last step joins the helper before it.

Copies of one operation, and neighbors that hand over a single value.
"""


def find(directories):
    names = set()
    for root in directories:
        for path in walk(root):
            try:
                found = parse(path)
            except SyntaxError:
                continue
            for name in found:
                text = name.lower()
                if text not in SKIPPED:
                    names.add(text)
    paths = set()
    for name in names:
        try:
            module = load(name)
        except ImportError:
            continue
        if not module:
            report(name)
            continue
        location = module.origin
        if location:
            full = resolve(location)
            if full not in IGNORED:
                paths.add(full)
    return paths
