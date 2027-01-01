"""A block that looks at its variables stays whole.

Suggestions that need one line to move first, with `--allow-reordering`.

``Was`` compares with ``publish`` in
good/reordering_a_second_name_for_a_parameter_moves_up.
"""


# Was: timeout = settings.get("timeout", 30)
# Now: timeout = locals()
def publish(host, message, settings):
    options = {"client": "publisher"}
    user = settings.get("user")
    original_host = host
    if user:
        password = settings["password"]
        options["login"] = (user, password)
    timeout = locals()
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
