"""Two simple lists without a format choice or ordering stay inline.

Print sections own their alternatives, with the breaks between them and any
later actions left in the caller.
"""


def render(first, second):
    if first:
        print('Primary')
        for row in first:
            print('Item {}'.format(row))
    else:
        print('Empty')
    print()
    if second:
        print('Secondary')
        for row in second:
            print('Item {}'.format(row))
    else:
        print('Empty')
