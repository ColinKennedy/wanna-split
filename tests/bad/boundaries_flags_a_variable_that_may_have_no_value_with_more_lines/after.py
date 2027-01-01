"""Flags a variable that may have no value.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def f(package, kind):
    _lines_8_15(kind, package)


def _lines_8_15(kind, package):
    if kind == 'full':  # split
        text = package.read('some', 'long', 'name').strip().lower().replace('old', 'new')
    elif kind == 'short':
        text = package.describe('in', 'full', 'detail').strip().lower().replace('old', 'new')  # split

    show('Finished reading', package.name, 'and', package.version)
    show('It has', package.size, 'bytes and', package.count, 'parts')
    save(text, 'some', 'report', 'folder', 'file.txt', 'in', 'full')
