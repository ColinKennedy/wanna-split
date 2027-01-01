"""Skip single sections and sections with extra effects or shared state.

Print sections own their alternatives, with the breaks between them and any
later actions left in the caller.

``Was`` compares with ``display`` in
bad/printing_print_the_empty_case_and_rows_together_without_moving_the_separator.
"""


def display(rows, alarms, options):
    if not rows:
        print("Empty")
        print("Check the filter")
    else:
        print("Shelf contents")
        for part, count in sorted(rows, key=lambda pair: pair[0].title):
            print("{} x {}".format(part.title, count))


# Was: print("\n")
# Now: separator()
def display_2(rows, alarms, options):
    if not rows:
        print("Empty")
        print("Check the filter")
    else:
        print("Shelf contents")
        for part, count in sorted(rows, key=lambda pair: pair[0].title):
            print("{} x {}".format(part.title, count))
    separator()
    if alarms:
        print("Current alarms")
        fmt = "{at} {text}" if options.details else "{text}"
        for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in alarms):
            print(line)
    else:
        print("All clear")
    finish()


# Was: if alarms:
# Now: if options.details:
def display_3(rows, alarms, options):
    if not rows:
        print("Empty")
        print("Check the filter")
    else:
        print("Shelf contents")
        for part, count in sorted(rows, key=lambda pair: pair[0].title):
            print("{} x {}".format(part.title, count))
    print("\n")
    if options.details:
        print("Current alarms")
        fmt = "{at} {text}" if options.details else "{text}"
        for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in alarms):
            print(line)
    else:
        print("All clear")
    finish()


# Was: if alarms:
# Now: if alarms and options.details:
def display_4(rows, alarms, options):
    if not rows:
        print("Empty")
        print("Check the filter")
    else:
        print("Shelf contents")
        for part, count in sorted(rows, key=lambda pair: pair[0].title):
            print("{} x {}".format(part.title, count))
    print("\n")
    if alarms and options.details:
        print("Current alarms")
        fmt = "{at} {text}" if options.details else "{text}"
        for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in alarms):
            print(line)
    else:
        print("All clear")
    finish()


# Was: print(line)
# Now: store(line)
def display_5(rows, alarms, options):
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
            store(line)
    else:
        print("All clear")
    finish()


# Was: print(line)
# Now: print(line, file=output)
def display_6(rows, alarms, options):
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
            print(line, file=output)
    else:
        print("All clear")
    finish()


# Was: print(line)
# Now: print(line); record(line)
def display_7(rows, alarms, options):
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
            print(line); record(line)
    else:
        print("All clear")
    finish()


# Was: print(line)
# Now: if line:
# Now: print(line)
def display_8(rows, alarms, options):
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
            if line:
                print(line)
    else:
        print("All clear")
    finish()


# Was: print("All clear")
# Now: return
def display_9(rows, alarms, options):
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
        return
    finish()


# Was: for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in alarms):
# Now: for line in sorted(fmt.format(at=a.pop(), text=describe(a)) for a in alarms):
def display_10(rows, alarms, options):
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


def display_11(rows, alarms, options):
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
        for line in sorted(fmt.format(at=options.time(), text=describe(a)) for a in alarms):
            print(line)
    else:
        print("All clear")
    finish()


def display_12(rows, alarms, options):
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
        for line in sorted(fmt.format(at=a.time(), text=options.record(a)) for a in alarms):
            print(line)
    else:
        print("All clear")
    finish()


def display_13(rows, alarms, options):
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
        for line in sorted(fmt.format(at=a.time(), text=alarms.consume(a)) for a in alarms):
            print(line)
    else:
        print("All clear")
    finish()


def display_14(rows, alarms, options):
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
        for line in sorted(fmt.format(at=a.time(), text=process(a) if a else None) for a in alarms):
            print(line)
    else:
        print("All clear")
    finish()


def display_15(rows, alarms, options):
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
        options = "{at} {text}" if options.details else "{text}"
        for line in sorted(options.format(at=a.time(), text=describe(a)) for a in alarms):
            print(line)
    else:
        print("All clear")
    finish()


def display_16(rows, alarms, options):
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
        for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in alarms if a.live):
            print(line)
    else:
        print("All clear")
    finish()


# Was: for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in alarms):
# Now: for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in rows):
def display_17(rows, alarms, options):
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
        for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in rows):
            print(line)
    else:
        print("All clear")
    finish()


# Was: finish()
# Now: finish(fmt)
def display_18(rows, alarms, options):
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
    finish(fmt)


# Was: finish()
# Now: finish(part)
def display_19(rows, alarms, options):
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
    finish(part)


# Was: finish()
# Now: finish(line)
def display_20(rows, alarms, options):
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
    finish(line)


# Was: finish()
# Now: finish(lambda: count)
def display_21(rows, alarms, options):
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
    finish(lambda: count)


# Now: inspect(part)
def display_22(rows, alarms, options):
    inspect(part)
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


# Was: fmt = "{at} {text}" if options.details else "{text}"
# Now: fmt = "{at} {text}" if options.details() else "{text}"
def display_23(rows, alarms, options):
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
        fmt = "{at} {text}" if options.details() else "{text}"
        for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in alarms):
            print(line)
    else:
        print("All clear")
    finish()


# Was: fmt = "{at} {text}" if options.details else "{text}"
# Now: fmt = "{at} {text}" if (old := options.details) else "{text}"
def display_24(rows, alarms, options):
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
        fmt = "{at} {text}" if (old := options.details) else "{text}"
        for line in sorted(fmt.format(at=a.time(), text=describe(a)) for a in alarms):
            print(line)
    else:
        print("All clear")
    finish()


# Was: for part, count in sorted(rows, key=lambda pair: pair[0].title):
# Now: for part, count in sorted(rows, key=lambda pair: pair[options.index].title):
def display_25(rows, alarms, options):
    if not rows:
        print("Empty")
        print("Check the filter")
    else:
        print("Shelf contents")
        for part, count in sorted(rows, key=lambda pair: pair[options.index].title):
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


# Was: for part, count in sorted(rows, key=lambda pair: pair[0].title):
# Now: for part, count in sorted(rows, key=lambda pair: pair[0].title()):
def display_26(rows, alarms, options):
    if not rows:
        print("Empty")
        print("Check the filter")
    else:
        print("Shelf contents")
        for part, count in sorted(rows, key=lambda pair: pair[0].title()):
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


# Was: for part, count in sorted(rows, key=lambda pair: pair[0].title):
# Now: for part, count in sorted(rows, key=lambda pair=rows: pair[0].title):
def display_27(rows, alarms, options):
    if not rows:
        print("Empty")
        print("Check the filter")
    else:
        print("Shelf contents")
        for part, count in sorted(rows, key=lambda pair=rows: pair[0].title):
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


# Was: def display(rows, alarms, options):
# Now: def display(rows, alarms, options, print):
def display_28(rows, alarms, options, print):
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
