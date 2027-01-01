"""Both ends of a socket pair have to survive.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.
"""


def connect(start, send, name):
    near, far = socket.socketpair()  # split
    number = near.fileno()
    worker = start(far.fileno(), number)  # split
    send(near, name)
    return worker
