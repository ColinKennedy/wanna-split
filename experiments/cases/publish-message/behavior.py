"""Publish to standard output, working brokers and brokers that fail."""

import collections.abc
import json
import types
import typing
import urllib.parse


class AMQPConnectionError(Exception):
    """What pika raises if the broker does not answer."""


class _Scenario(typing.NamedTuple):
    """One message and the error of each step that can fail."""

    host: str = "broker"
    settings: collections.abc.Mapping = types.MappingProxyType(
        {"exchange_name": "exchange"}
    )
    data: object = ("message",)
    debug: bool = False
    connect: Exception | None = None
    publish: Exception | None = None
    close: Exception | None = None


_LOGIN = types.MappingProxyType(
    {
        "connect_timeout": 10,
        "exchange_name": "exchange",
        "message_delivery_mode": 1,
        "password": "password",
        "userid": "user",
    }
)

SCENARIOS = (
    _Scenario(host="stdout"),
    _Scenario(),
    _Scenario(host="broker:5672", settings=_LOGIN, debug=True),
    _Scenario(host="amqp://broker:5671"),
    _Scenario(host="//broker"),
    _Scenario(host="broker:port"),
    _Scenario(connect=OSError("refused")),
    _Scenario(connect=AMQPConnectionError("closed"), debug=True),
    _Scenario(connect=ValueError("unexpected")),
    _Scenario(host="", connect=AMQPConnectionError("closed"), debug=True),
    _Scenario(host="", connect=AMQPConnectionError("closed")),
    _Scenario(publish=AMQPConnectionError("lost")),
    _Scenario(settings=types.MappingProxyType({})),
    _Scenario(data=object()),
    _Scenario(close=OSError("already closed")),
    _Scenario(publish=ValueError("lost"), close=OSError("already closed")),
)


def prepare(events, scenario):
    """Replace pika, the configuration and everything that prints."""
    channel = types.SimpleNamespace(basic_publish=events.basic_publish)
    events.basic_publish.side_effect = scenario.publish
    events.channel.return_value = channel
    events.close.side_effect = scenario.close
    events.debug.return_value = scenario.debug
    events.connect.side_effect = (
        scenario.connect
        or types.SimpleNamespace(channel=events.channel, close=events.close),
    )
    return (scenario.host, scenario.settings, "key", scenario.data), {
        "AMQPConnectionError": AMQPConnectionError,
        "BasicProperties": events.BasicProperties,
        "BlockingConnection": events.connect,
        "ConnectionParameters": events.ConnectionParameters,
        "PlainCredentials": events.PlainCredentials,
        "config": types.SimpleNamespace(debug=events.debug),
        "json": json,
        "logging": types.SimpleNamespace(DEBUG=10, getLogger=events.getLogger),
        "print": events.print,
        "print_debug": events.print_debug,
        "print_error": events.print_error,
        "print_warning": events.print_warning,
        "socket": types.SimpleNamespace(error=OSError, gethostname=lambda: "desk"),
        "urllib": urllib,
    }
