"""Never loses a value that an error handler reads.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def f(package):
    stage = 'start'
    _lines_9_14(package, stage)


def _lines_9_14(package, stage):
    try:
        stage = package.next_stage()  # split
        text = package.read()
        package.save(text)  # split
    except KeyError:
        show('It failed during', stage, 'of', package.name)


def f_2(package):
    stage = 'start'
    return _lines_19_24(package, stage)


def _lines_19_24(package, stage):
    try:
        stage = package.next_stage()  # split
        text = package.read()
        return package.save(text)  # split
    finally:
        show('It failed during', stage, 'of', package.name)
