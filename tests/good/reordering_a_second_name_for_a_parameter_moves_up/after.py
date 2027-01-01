"""A second name for a parameter moves up.

Suggestions that need one line to move first, with `--allow-reordering`.

The same situation as in `experiments/cases/publish-message`.
"""


def publish(host, message, settings):
    original_host = host
    connection = _lines_10_21(host, settings)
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
# Line 12 moves above line 10, proven safe: it only stores `host` in `original_host`, and nothing it passes changes those
def _lines_10_21(host, settings):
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
