"""Run the example. The Rust tests compare what each version logs."""

TEXTS = {
    "good": "number,amount\na,1\nb,2",
    "refused": "number,amount\na,1\nb,-2",
    "broken": "number,amount\na,one",
}

def read_text(path):
    log("read", path)
    return TEXTS[path]

def parse_rows(text):
    log("parse", text)
    return [line.split(",") for line in text.splitlines()]

def notify(path, failures):
    log("notify", path, list(failures))

class Store:
    def save(self, order):
        log("save", order)
        if order[1] < 0:
            raise ValueError("negative")

CALLS = [lambda path=path: import_orders(path, Store()) for path in [*TEXTS, "missing"]]
