"""A flag moves up.

Suggestions that need one line to move first, with `--allow-reordering`.
"""


def deploy(name, servers, client):
    settings = client.load_settings(name)
    region = settings.get("region", "eu")
    has_failed = False
    base = settings["image"]
    tag = settings.get("tag") or "latest"
    image = f"{region}.example.org/{base}:{tag}"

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
