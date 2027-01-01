"""A replaced object needs review because its cleanup would move.

Suggestions that need one line to move first, with `--allow-reordering`.

Python agrees: the cleanup of the first object moves with the line.
"""


def watch(names, pool):
    for name in names:
        holder = None
        connection = _lines_11_21(name, pool)
        if not connection.is_ready(name):
            pool.report(name, holder, None)
            continue
        holder = pool.hold(connection)
        pool.report(name, holder, connection)


# WS201
# Line 13 moves above line 11, needs review: `holder` may already hold an object, and replacing it can run its cleanup code
def _lines_11_21(name, pool):
    options = {"client": "watcher"}
    user = pool.find_user(name)
    if user:
        password = pool.find_password(user)
        options["login"] = (user, password)
    timeout = pool.find_timeout(name)
    options["timeout"] = timeout
    host, port = pool.find_address(name)
    options["address"] = (host, port)
    connection = pool.connect(options)
    return connection
