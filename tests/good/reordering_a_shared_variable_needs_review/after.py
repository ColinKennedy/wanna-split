"""A shared variable needs review.

Suggestions that need one line to move first, with `--allow-reordering`.

``Was`` compares with ``publish`` in
good/reordering_a_second_name_for_a_parameter_moves_up.
"""


# Was: connection.close()
# Now: show = lambda: log(original_host)
# Now: connection.close(show)
def publish(host, message, settings):
    show = lambda: log(original_host)
    original_host = host
    connection = _lines_15_26(host, settings)
    try:
        connection.send(message)
    except OSError as error:
        report(original_host, error)
        return False
    finally:
        connection.close(show)

    report(original_host, None)
    return True


# WS201
# Line 17 moves above line 15, needs review: a nested function can read `original_host` at any time
def _lines_15_26(host, settings):
    options = {"client": "publisher"}
    user = settings.get("user")
    if user:
        password = settings["password"]
        options["login"] = (user, password)
    timeout = settings.get("timeout", 30)
    options["timeout"] = timeout
    host, port = split_host(host)
    options["address"] = (host, port)

    connection = connect(options)
    return connection
