"""Print the empty case and rows together without moving the separator.

Print sections own their alternatives, with the breaks between them and any
later actions left in the caller.

``Was`` compares with ``display`` in
bad/printing_print_the_empty_case_and_rows_together_without_moving_the_separator.
"""


# Was: for part, count in sorted(rows, key=lambda pair: pair[0].title):
# Now: for part, count in sorted(rows, key=lambda pair: pair.title):
def display(rows, alarms, options):
    _lines_14_20(rows)
    print("\n")
    _lines_22_28(alarms, options)
    finish()


# WS208
def _lines_14_20(rows):
    if not rows:
        print("Empty")
        print("Check the filter")
    else:
        print("Shelf contents")
        for part, count in sorted(rows, key=lambda pair: pair.title):
            print("{} x {}".format(part.title, count))


# WS208
def _lines_22_28(alarms, options):
    if alarms:
        print("Current alarms")
        fmt = "{at} {text}" if options.details else "{text}"
        for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in alarms):
            print(line)
    else:
        print("All clear")
