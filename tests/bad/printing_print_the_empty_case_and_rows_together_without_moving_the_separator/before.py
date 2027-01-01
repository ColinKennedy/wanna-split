"""Print the empty case and rows together without moving the separator.

Print sections own their alternatives, with the breaks between them and any
later actions left in the caller.
"""


def display(rows, alarms, options):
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
    finish()


# Was: print("\n")
# Now: print()
def display_2(rows, alarms, options):
    if not rows:
        print("Empty")
        print("Check the filter")
    else:
        print("Shelf contents")
        for part, count in sorted(rows, key=lambda pair: pair[0].title):
            print("{} x {}".format(part.title, count))
    print()
    if alarms:
        print("Current alarms")
        fmt = "{at} {text}" if options.details else "{text}"
        for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in alarms):
            print(line)
    else:
        print("All clear")
    finish()


# Was: for part, count in sorted(rows, key=lambda pair: pair[0].title):
# Now: for part, count in sorted(rows, key=lambda pair: pair.title):
def display_3(rows, alarms, options):
    if not rows:
        print("Empty")
        print("Check the filter")
    else:
        print("Shelf contents")
        for part, count in sorted(rows, key=lambda pair: pair.title):
            print("{} x {}".format(part.title, count))
    print("\n")
    if alarms:
        print("Current alarms")
        fmt = "{at} {text}" if options.details else "{text}"
        for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in alarms):
            print(line)
    else:
        print("All clear")
    finish()
