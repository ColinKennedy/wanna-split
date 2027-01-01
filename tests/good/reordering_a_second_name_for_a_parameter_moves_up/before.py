"""A second name for a parameter moves up.

Suggestions that need one line to move first, with `--allow-reordering`.

The same situation as in `experiments/cases/publish-message`.
"""


def publish(host, message, settings):
    options = {"client": "publisher"}
    user = settings.get("user")
    original_host = host
    if user:
        password = settings["password"]
        options["login"] = (user, password)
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
