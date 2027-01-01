"""A later closure does not hide an independent validation step."""


def normalize(entries, aliases):
    for name, value in list(entries.items()):
        problem = None
        if not name.isidentifier():
            problem = 'Invalid name'
        else:
            try:
                reference = parse(value)
            except ValueError as exc:
                problem = str(exc)
            else:
                if not reference.source:
                    problem = 'Missing source'
        if problem:
            report(name, problem)
            del entries[name]

    def resolve(key):
        return aliases[key]

    return resolve
