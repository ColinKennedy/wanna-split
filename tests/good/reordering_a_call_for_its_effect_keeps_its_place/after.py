"""A call for its effect keeps its place.

Suggestions that need one line to move first, with `--allow-reordering`.

Work never passes the call, because that could show. It goes down instead.

A plain copy cannot make a difference to the call.

``Was`` compares with ``publish`` in
good/reordering_a_second_name_for_a_parameter_moves_up.
"""


# Was: original_host = host
# Now: log.debug(user)
# Now: original_host = find_name(host)
def publish(host, message, settings):
    options = _lines_18_24(settings)
    original_host = find_name(host)
    timeout = settings.get("timeout", 30)
    options["timeout"] = timeout
    host, port = split_host(host)
    options["address"] = (host, port)

    connection = connect(options)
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
# Line 21 moves below line 24, needs review: calling `find_name(host)` can have effects or fail
def _lines_18_24(settings):
    options = {"client": "publisher"}
    user = settings.get("user")
    log.debug(user)
    if user:
        password = settings["password"]
        options["login"] = (user, password)
    return options


# Now: log.debug(user)
def publish_2(host, message, settings):
    original_host = host
    connection = _lines_45_57(host, settings)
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
# Line 48 moves above line 45, proven safe: it only stores `host` in `original_host`, and nothing it passes changes those
def _lines_45_57(host, settings):
    options = {"client": "publisher"}
    user = settings.get("user")
    log.debug(user)
    if user:
        password = settings["password"]
        options["login"] = (user, password)
    timeout = settings.get("timeout", 30)
    options["timeout"] = timeout
    host, port = split_host(host)
    options["address"] = (host, port)

    connection = connect(options)
    return connection
