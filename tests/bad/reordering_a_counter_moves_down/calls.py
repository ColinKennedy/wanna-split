"""Run the example. The Rust tests compare what each version logs."""

def digest(content):
    log("digest", content)
    return len(content)

class Folder:
    def __init__(self, **files):
        self.files = files

    def list(self):
        log("list")
        return list(self.files)

    def read(self, name):
        log("read", name)
        return self.files[name]

class Remote:
    def list(self):
        log("list remote")
        return {"a": 1}

    def upload(self, path, content):
        log("upload", path, content)

    def flush(self):
        log("flush")

    def log(self, text):
        log("log", text)

CALLS = [
    lambda: sync_folder(Folder(b="22", a="1", c="333"), Remote()),
    lambda: sync_folder(Folder(a="1"), Remote()),
    lambda: sync_folder(Folder(a=None), Remote()),
]
