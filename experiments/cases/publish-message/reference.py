# rez 5c598c51 src/rez/utils/amqp.py
def _publish_message(host, amqp_settings, routing_key, data) -> bool:
    """Publish an AMQP message.

    Returns:
        bool: True if message was sent successfully.
    """
    if host == "stdout":
        print("Published to %s: %s" % (routing_key, data))
        return True

    if config.debug("context_tracking"):
        set_pika_log_level()

    conn_kwargs = dict()

    # name the conn like 'rez.publish.{host}'
    conn_kwargs["client_properties"] = {
        "connection_name": "rez.publish.%s" % socket.gethostname()
    }

    original_host = host
    host, port = parse_host_and_port(url=host)
    conn_kwargs["host"] = host
    if port is not None:
        conn_kwargs["port"] = port

    if amqp_settings.get("userid"):
        conn_kwargs["credentials"] = PlainCredentials(
            username=amqp_settings.get("userid"),
            password=amqp_settings.get("password")
        )

    params = ConnectionParameters(
        socket_timeout=amqp_settings.get("connect_timeout"),
        **conn_kwargs
    )

    props = BasicProperties(
        content_type="application/json",
        content_encoding="utf-8",
        delivery_mode=amqp_settings.get("message_delivery_mode")
    )

    try:
        conn = BlockingConnection(params)
    except (socket.error, AMQPConnectionError) as e:
        if original_host:
            # Host was explicitly passed in. This is an unexpected failure.
            print_warning("Cannot connect to the message broker: %s" % e)
        elif config.debug("context_tracking"):
            # No host configured, only display this in debug.
            print_debug("Cannot connect to the message broker: %s" % e)
        return False

    try:
        channel = conn.channel()

        channel.basic_publish(
            exchange=amqp_settings["exchange_name"],
            routing_key=routing_key,
            body=json.dumps(data),
            properties=props
        )
    except Exception as e:
        print_error("Failed to publish message: %s" % (e))
        return False
    finally:
        conn.close()

    return True


def parse_host_and_port(url):
    # Prepend // unless the URL already has a scheme (e.g. "amqp://").
    # A bare "host:port" string causes urlsplit to misparse the hostname.
    if "://" not in url and not url.startswith("//"):
        url = "//" + url
    _url = urllib.parse.urlsplit(url)
    host = _url.hostname
    port = _url.port

    return host, port


def set_pika_log_level() -> None:
    mod_name = "rez.vendor.pika"

    if config.debug("context_tracking"):
        logging.getLogger(mod_name).setLevel(logging.DEBUG)
