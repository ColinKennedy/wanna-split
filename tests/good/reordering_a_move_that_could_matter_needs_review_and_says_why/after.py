"""A move that could matter needs review and says why.

Suggestions that need one line to move first, with `--allow-reordering`.

``Was`` compares with ``publish`` in
good/reordering_a_second_name_for_a_parameter_moves_up.
"""


# Was: original_host = host
# Now: original_host = message.host
def publish(host, message, settings):
    original_host = message.host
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
# Line 15 moves above line 13, needs review: reading `message.host` can run code or fail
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


# Was: original_host = host
# Now: original_host = find_name(host)
def publish_2(host, message, settings):
    original_host = find_name(host)
    connection = _lines_40_51(host, settings)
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
# Line 42 moves above line 40, needs review: calling `find_name(host)` can have effects or fail
def _lines_40_51(host, settings):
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


# Was: original_host = host
# Now: original_host = host[0]
def publish_3(host, message, settings):
    original_host = host[0]
    connection = _lines_67_78(host, settings)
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
# Line 69 moves above line 67, needs review: looking up `host[0]` can run code or fail
def _lines_67_78(host, settings):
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


# Was: original_host = host
# Now: original_host = host + message
def publish_4(host, message, settings):
    original_host = host + message
    connection = _lines_94_105(host, settings)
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
# Line 96 moves above line 94, needs review: evaluating `host + message` can run code or fail
def _lines_94_105(host, settings):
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


# Was: original_host = host
# Now: original_host = HOST
def publish_5(host, message, settings):
    original_host = HOST
    connection = _lines_121_132(host, settings)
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
# Line 123 moves above line 121, needs review: other code can change `HOST`, which is not a local variable
def _lines_121_132(host, settings):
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
