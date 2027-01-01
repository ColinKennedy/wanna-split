"""A deleted name keeps its place.

Suggestions that need one line to move first, with `--allow-reordering`.

``Was`` compares with ``publish`` in
good/reordering_a_second_name_for_a_parameter_moves_up.
"""


# Was: if user:
# Now: del user
# Now: if settings:
# Now: user = host
def publish(host, message, settings):
    original_host = host
    connection = _lines_15_28(host, settings)
    try:
        connection.send(message)
    except OSError as error:
        report(original_host, error)
        return False
    finally:
        connection.close()

    report(original_host, None)
    return True


# WS201
# Line 17 moves above line 15, proven safe: it only stores `host` in `original_host`, and nothing it passes changes those
def _lines_15_28(host, settings):
    options = {"client": "publisher"}
    user = settings.get("user")
    del user
    if settings:
        user = host
        password = settings["password"]
        options["login"] = (user, password)
    timeout = settings.get("timeout", 30)
    options["timeout"] = timeout
    host, port = split_host(host)
    options["address"] = (host, port)

    connection = connect(options)
    return connection
