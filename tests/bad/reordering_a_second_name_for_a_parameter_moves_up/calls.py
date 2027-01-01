"""Run the example. The Rust tests compare what each version logs."""

def split_host(host):
    log("split", host)
    name, port = host.split(":")
    return name, int(port)

def report(host, error):
    log("report", host, repr(error))

class Connection:
    def send(self, message):
        log("send", message)
        if message == "lost":
            raise OSError("gone")

    def close(self):
        log("close")

def connect(options):
    log("connect", dict(options))
    return Connection()

CALLS = [
    lambda: publish("a:1", "hello", {}),
    lambda: publish("a:1", "lost", {"user": "me", "password": "x", "timeout": 5}),
    lambda: publish("a:1", "hello", {"user": "me"}),
    lambda: publish("a", "hello", {}),
]
