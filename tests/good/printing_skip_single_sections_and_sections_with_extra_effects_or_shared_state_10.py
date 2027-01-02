"""Skip single sections and sections with extra effects or shared state.

Print sections own their alternatives, with the breaks between them and any
later actions left in the caller.

``Was`` compares with ``display`` in
bad/printing_print_the_empty_case_and_rows_together_without_moving_the_separator.
"""


# Was: for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in alarms):
# Now: for line in sorted(fmt.format(at=a.pop(), text=describe(a)) for a in alarms):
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
        for line in sorted(fmt.format(at=a.pop(), text=describe(a)) for a in alarms):
            print(line)
    else:
        print("All clear")
    finish()
