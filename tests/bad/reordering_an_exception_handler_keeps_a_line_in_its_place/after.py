"""An exception handler keeps a line in its place.

Suggestions that need one line to move first, with `--allow-reordering`.

Only the second handler can tell how far the block got.
"""


def publish(host, message, settings):
    try:
        stage = "options"
        connection = _lines_11_21(host, settings)
        stage = "message"
        connection.send(message)
        connection.close()
    except KeyError as error:
        report(host, error)
        return False
    report(stage, None)
    return True


# WS201
# Line 13 moves above line 11, proven safe: it only stores a constant in `stage`, which nothing it passes uses
def _lines_11_21(host, settings):
    options = {"client": "publisher"}
    user = settings.get("user")
    if user:
        password = settings["password"]
        options["login"] = (user, password)
    timeout = settings.get("timeout", 30)
    options["timeout"] = timeout
    name, port = split_host(host)
    options["address"] = (name, port)
    connection = connect(options)
    return connection
