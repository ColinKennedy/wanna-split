"""Reused local spellings are private when each populated branch rebinds them.

Print sections own their alternatives, with the breaks between them and any
later actions left in the caller.
"""


def display(rows, alarms, options, waits):
    if not rows:
        print("Empty")
        print("Check the filter")
    else:
        print("Shelf contents")
        for part, count in sorted(rows, key=lambda pair: pair[0].title):
            print("{} x {}".format(part.title, count))
    print("\n")
    if alarms:
        print("Current alarms")
        fmt = "{at} {text}" if options.details else "{text}"
        for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in alarms):
            print(line)
    else:
        print("All clear")
    print()
    if not waits:
        print('Ready')
    else:
        print('Waiting')
        fmt = '{0.title}' if options.details else '{}'
        for line in waits:
            print(fmt.format(line))
    finish()
