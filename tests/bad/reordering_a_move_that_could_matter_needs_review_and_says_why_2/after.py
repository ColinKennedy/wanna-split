"""A move that could matter needs review and says why.

Suggestions that need one line to move first, with `--allow-reordering`.

``Was`` compares with ``publish`` in
bad/reordering_a_second_name_for_a_parameter_moves_up.
"""


# Was: original_host = host
# Now: original_host = find_name(host)
def publish(host, message, settings):
    original_host = find_name(host)
    connection = _lines_13_24(host, settings)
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
# Line 15 moves above line 13, needs review: calling `find_name(host)` can have effects or fail
def _lines_13_24(host, settings):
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
