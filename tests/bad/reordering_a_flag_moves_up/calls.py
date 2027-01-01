"""Run the example. The Rust tests compare what each version logs."""

class Client:
    def load_settings(self, name):
        log("load", name)
        return {"web": {"image": "web", "tag": "3"}, "job": {"image": "job"}, "odd": {}}[name]

    def log(self, text):
        log("log", text)

    def start(self, server, image):
        log("start", server, image)
        return server != "bad"

    def stop(self, server):
        log("stop", server)

    def finish(self, image):
        log("finish", image)

CALLS = [
    lambda: deploy("web", ["a", "b"], Client()),
    lambda: deploy("job", ["a", "bad", "c"], Client()),
    lambda: deploy("odd", ["a"], Client()),
    lambda: deploy("none", [], Client()),
]
