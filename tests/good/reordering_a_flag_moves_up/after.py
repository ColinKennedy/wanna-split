"""A flag moves up.

Suggestions that need one line to move first, with `--allow-reordering`.
"""


def deploy(name, servers, client):
    has_failed = False
    image = _lines_8_13(client, name)

    for server in servers:
        client.log(f"{server} gets {image}")
        if not client.start(server, image):
            has_failed = True
            client.log(f"{server} did not start")
            break
        client.log(f"{server} started")

    if has_failed:
        for server in servers:
            client.stop(server)
        client.log("stopped everything")
        return None

    client.finish(image)
    return image


# WS201
# Line 10 moves above line 8, proven safe: it only stores a constant in `has_failed`, which nothing it passes uses
def _lines_8_13(client, name):
    settings = client.load_settings(name)
    region = settings.get("region", "eu")
    base = settings["image"]
    tag = settings.get("tag") or "latest"
    image = f"{region}.example.org/{base}:{tag}"
    return image
