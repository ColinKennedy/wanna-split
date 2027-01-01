"""Both ends of a socket pair have to survive.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

``Was`` compares with ``connect`` in
bad/cleanup_both_ends_of_a_socket_pair_have_to_survive_with_more_lines.
"""


# Was: send(near, name)
# Now: send(near, far, name)
def connect(start, send, name):
    near, far = socket.socketpair()  # split
    number = near.fileno()
    worker = start(far.fileno(), number)
    send(near, far, name)
    return worker


# Was: near, far = socket.socketpair()
# Now: near, far = make_pair()
def connect_2(start, send, name):
    near, far = make_pair()  # split
    number = near.fileno()
    worker = start(far.fileno(), number)  # split
    send(near, name)
    return worker
