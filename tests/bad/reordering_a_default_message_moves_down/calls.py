"""Run the example. The Rust tests compare what each version logs."""

class Repository:
    def find(self, tag):
        log("find", tag)
        return {"v1": "one", "v2": "two", "v3": "three"}[tag]

    def parents(self, commit):
        log("parents", commit)
        return {"one": [], "two": ["one"], "three": ["one", "two"]}[commit]

    def diff(self, parent, commit):
        log("diff", parent, commit)
        return [f"{parent}/file", "docs/index"]

    def is_signed(self, tag):
        log("is signed", tag)
        return tag == "v2"

    def log(self, text):
        log("log", text)

CALLS = [lambda tag=tag: check_release(tag, Repository()) for tag in ("v1", "v2", "v3", "v4")]
