"""A prepared argument and the call that reports success stay together.

Leave selection in the caller, including enclosing loops and handlers.

``Was`` compares with ``export`` in
bad/branch_operations_a_prepared_argument_and_the_call_that_reports_success_stay_together.
"""


# Was: storage.publish(data, folder, destination=target)
# Now: storage.publish(data, other, destination=target)
def export(data, target):
    folder = temporary_directory()
    saved = True
    try:
        storage.publish(data, other, destination=target)
    except OSError:
        saved = False
    return summary(data, saved)


# Was: storage.publish(data, folder, destination=target)
# Now: storage.publish(saved, folder, destination=target)
def export_2(data, target):
    folder = temporary_directory()
    saved = True
    try:
        storage.publish(saved, folder, destination=target)
    except OSError:
        saved = False
    return summary(data, saved)


# Was: storage.publish(data, folder, destination=target)
# Now: target.publish(data, folder, destination=target)
def export_3(data, target):
    folder = temporary_directory()
    saved = True
    try:
        target.publish(data, folder, destination=target)
    except OSError:
        saved = False
    return summary(data, saved)


# Was: folder = temporary_directory()
# Now: folder = target.pop()
def export_4(data, target):
    folder = target.pop()
    saved = True
    try:
        storage.publish(data, folder, destination=target)
    except OSError:
        saved = False
    return summary(data, saved)


# Was: folder = temporary_directory()
# Now: folder = temporary_directory(folder)
def export_5(data, target):
    folder = temporary_directory(folder)
    saved = True
    try:
        storage.publish(data, folder, destination=target)
    except OSError:
        saved = False
    return summary(data, saved)


# Was: saved = False
# Now: saved = True
def export_6(data, target):
    folder = temporary_directory()
    saved = True
    try:
        storage.publish(data, folder, destination=target)
    except OSError:
        saved = True
    return summary(data, saved)


# Now: log_failure(data)
def export_7(data, target):
    folder = temporary_directory()
    saved = True
    try:
        storage.publish(data, folder, destination=target)
    except OSError:
        saved = False
        log_failure(data)
    return summary(data, saved)


# Was: except OSError:
# Now: except OSError as err:
def export_8(data, target):
    folder = temporary_directory()
    saved = True
    try:
        storage.publish(data, folder, destination=target)
    except OSError as err:
        saved = False
    return summary(data, saved)


# Was: except OSError:
# Now: except lookup():
def export_9(data, target):
    folder = temporary_directory()
    saved = True
    try:
        storage.publish(data, folder, destination=target)
    except lookup():
        saved = False
    return summary(data, saved)


# Was: except OSError:
# Now: except:
def export_10(data, target):
    folder = temporary_directory()
    saved = True
    try:
        storage.publish(data, folder, destination=target)
    except:
        saved = False
    return summary(data, saved)


# Now: finally:
# Now: close()
def export_11(data, target):
    folder = temporary_directory()
    saved = True
    try:
        storage.publish(data, folder, destination=target)
    except OSError:
        saved = False
    finally:
        close()
    return summary(data, saved)


# Was: return summary(data, saved)
# Now: return summary(folder, saved)
def export_12(data, target):
    folder = temporary_directory()
    saved = True
    try:
        storage.publish(data, folder, destination=target)
    except OSError:
        saved = False
    return summary(folder, saved)


# Was: return summary(data, saved)
# Now: return saved
def export_13(data, target):
    folder = temporary_directory()
    saved = True
    try:
        storage.publish(data, folder, destination=target)
    except OSError:
        saved = False
    return saved


# Was: def export(data, target):
# Now: def export(data, target, folder):
def export_14(data, target, folder):
    folder = temporary_directory()
    saved = True
    try:
        storage.publish(data, folder, destination=target)
    except OSError:
        saved = False
    return summary(data, saved)
