"""A name without a certain value needs review.

Suggestions that need one line to move first, with `--allow-reordering`.

``Was`` compares with ``publish`` in
good/reordering_a_second_name_for_a_parameter_moves_up.
"""


# Was: original_host = host
# Now: if host:
# Now: alias = host
# Now: original_host = alias
def publish(host, message, settings):
    if host:
        alias = host
    original_host = alias
    connection = _lines_17_28(host, settings)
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
# Line 19 moves above line 17, needs review: `alias` may not have a value there
def _lines_17_28(host, settings):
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
