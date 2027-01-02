"""Control flow keeps a line in its place.

Suggestions that need one line to move first, with `--allow-reordering`.

Any work would be done too early, or not at all.

``Was`` compares with ``publish`` in
bad/reordering_a_second_name_for_a_parameter_moves_up.
"""


# Was: original_host = host
# Now: assert user, host
# Now: original_host = find_name(host)
# Now: assert host
def publish(host, message, settings):
    options = {"client": "publisher"}
    user = settings.get("user")
    assert user, host
    original_host = find_name(host)
    assert host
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
