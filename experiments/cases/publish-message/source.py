def _publish_message(host, amqp_settings, routing_key, data) -> bool:
    if host == 'stdout':
        print('Published to %s: %s' % (routing_key, data))
        return True
    if config.debug('context_tracking'):
        mod_name = 'rez.vendor.pika'
        if config.debug('context_tracking'):
            logging.getLogger(mod_name).setLevel(logging.DEBUG)
    conn_kwargs = dict()
    conn_kwargs['client_properties'] = {'connection_name': 'rez.publish.%s' % socket.gethostname()}
    original_host = host
    url = host
    if '://' not in url and (not url.startswith('//')):
        url = '//' + url
    _url = urllib.parse.urlsplit(url)
    host = _url.hostname
    port = _url.port
    conn_kwargs['host'] = host
    if port is not None:
        conn_kwargs['port'] = port
    if amqp_settings.get('userid'):
        conn_kwargs['credentials'] = PlainCredentials(username=amqp_settings.get('userid'), password=amqp_settings.get('password'))
    params = ConnectionParameters(socket_timeout=amqp_settings.get('connect_timeout'), **conn_kwargs)
    props = BasicProperties(content_type='application/json', content_encoding='utf-8', delivery_mode=amqp_settings.get('message_delivery_mode'))
    try:
        conn = BlockingConnection(params)
    except (socket.error, AMQPConnectionError) as e:
        if original_host:
            print_warning('Cannot connect to the message broker: %s' % e)
        elif config.debug('context_tracking'):
            print_debug('Cannot connect to the message broker: %s' % e)
        return False
    try:
        channel = conn.channel()
        channel.basic_publish(exchange=amqp_settings['exchange_name'], routing_key=routing_key, body=json.dumps(data), properties=props)
    except Exception as e:
        print_error('Failed to publish message: %s' % e)
        return False
    finally:
        conn.close()
    return True
