"""An exception handler keeps a line in its place.

Suggestions that need one line to move first, with `--allow-reordering`.

Only the second handler can tell how far the block got.
"""


def publish(host, message, settings):
    try:
        options = {"client": "publisher"}
        user = settings.get("user")
        stage = "options"
        if user:
            password = settings["password"]
            options["login"] = (user, password)
        timeout = settings.get("timeout", 30)
        options["timeout"] = timeout
        name, port = split_host(host)
        options["address"] = (name, port)
        connection = connect(options)
        stage = "message"
        connection.send(message)
        connection.close()
    except KeyError as error:
        report(stage, error)
        return False
    report(stage, None)
    return True
