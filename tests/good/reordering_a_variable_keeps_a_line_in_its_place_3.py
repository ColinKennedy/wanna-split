"""A variable keeps a line in its place.

Suggestions that need one line to move first, with `--allow-reordering`.

The lines above make `user`, and the lines below use the new one.

The lines above make `user`, and the lines below replace `host`.

``Was`` compares with ``publish`` in
bad/reordering_a_second_name_for_a_parameter_moves_up.
"""


# Was: original_host = host
# Now: original_host, settings = host, settings.copy()
def publish(host, message, settings):
    options = {"client": "publisher"}
    user = settings.get("user")
    original_host, settings = host, settings.copy()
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
