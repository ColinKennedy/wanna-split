"""A prepared argument and the call that reports success stay together.

Leave selection in the caller, including enclosing loops and handlers.

``Was`` compares with ``export`` in
bad/branch_operations_a_prepared_argument_and_the_call_that_reports_success_stay_together.
"""


# Was: storage.publish(data, folder, destination=target)
# Now: storage.publish(saved, folder, destination=target)
def export(data, target):
    folder = temporary_directory()
    saved = True
    try:
        storage.publish(saved, folder, destination=target)
    except OSError:
        saved = False
    return summary(data, saved)
