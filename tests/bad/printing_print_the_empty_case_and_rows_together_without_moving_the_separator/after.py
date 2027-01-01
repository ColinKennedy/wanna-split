"""Print the empty case and rows together without moving the separator.

Print sections own their alternatives, with the breaks between them and any
later actions left in the caller.
"""


def display(rows, alarms, options):
    _lines_9_15(rows)
    print("\n")
    _lines_17_23(alarms, options)
    finish()


# WS208
def _lines_9_15(rows):
    if not rows:
        print("Empty")
        print("Check the filter")
    else:
        print("Shelf contents")
        for part, count in sorted(rows, key=lambda pair: pair[0].title):
            print("{} x {}".format(part.title, count))


# WS208
def _lines_17_23(alarms, options):
    if alarms:
        print("Current alarms")
        fmt = "{at} {text}" if options.details else "{text}"
        for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in alarms):
            print(line)
    else:
        print("All clear")


# Was: print("\n")
# Now: print()
def display_2(rows, alarms, options):
    _lines_30_36(rows)
    print()
    _lines_38_44(alarms, options)
    finish()


# WS208
def _lines_30_36(rows):
    if not rows:
        print("Empty")
        print("Check the filter")
    else:
        print("Shelf contents")
        for part, count in sorted(rows, key=lambda pair: pair[0].title):
            print("{} x {}".format(part.title, count))


# WS208
def _lines_38_44(alarms, options):
    if alarms:
        print("Current alarms")
        fmt = "{at} {text}" if options.details else "{text}"
        for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in alarms):
            print(line)
    else:
        print("All clear")


# Was: for part, count in sorted(rows, key=lambda pair: pair[0].title):
# Now: for part, count in sorted(rows, key=lambda pair: pair.title):
def display_3(rows, alarms, options):
    _lines_51_57(rows)
    print("\n")
    _lines_59_65(alarms, options)
    finish()


# WS208
def _lines_51_57(rows):
    if not rows:
        print("Empty")
        print("Check the filter")
    else:
        print("Shelf contents")
        for part, count in sorted(rows, key=lambda pair: pair.title):
            print("{} x {}".format(part.title, count))


# WS208
def _lines_59_65(alarms, options):
    if alarms:
        print("Current alarms")
        fmt = "{at} {text}" if options.details else "{text}"
        for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in alarms):
            print(line)
    else:
        print("All clear")
