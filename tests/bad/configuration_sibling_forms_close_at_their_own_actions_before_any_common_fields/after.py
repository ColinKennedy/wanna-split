"""Sibling forms close at their own actions before any common fields.

Distinguish self-contained configuration policy from ordinary assignments.
"""


def register(panels):
    prices = panels.create('store')
    weather = panels.create('forecast')
    _lines_10_13(prices)
    _lines_14_16(weather)
    prices.field('units', label='Display')
    weather.field('units', label='Display')
    return panels.show()


# WS209, changes prices
def _lines_10_13(prices):
    prices.field('region', label='Region')
    prices.field('category', label='Type', required=True)
    prices.field('size', label='Size', default=DEFAULT_SIZE)
    prices.submit(handler=quote)


# WS209, changes weather
def _lines_14_16(weather):
    weather.field('city', label='City')
    weather.field('country', label='Country')
    weather.submit(handler=forecast)


# Now: prices.field('user', label='Name')
def register_2(panels):
    prices = panels.create('store')
    weather = panels.create('forecast')
    _lines_26_29(prices)
    _lines_30_32(weather)
    prices.field('user', label='Name')
    prices.field('units', label='Display')
    weather.field('units', label='Display')
    return panels.show()


# WS209, changes prices
def _lines_26_29(prices):
    prices.field('region', label='Region')
    prices.field('category', label='Type', required=True)
    prices.field('size', label='Size', default=DEFAULT_SIZE)
    prices.submit(handler=quote)


# WS209, changes weather
def _lines_30_32(weather):
    weather.field('city', label='City')
    weather.field('country', label='Country')
    weather.submit(handler=forecast)


# Now: stats.add('start')
# Now: stats.add('end')
def register_3(panels):
    prices = panels.create('store')
    weather = panels.create('forecast')
    _lines_44_47(prices)
    _lines_48_50(weather)
    stats.add('start')
    stats.add('end')
    prices.field('units', label='Display')
    weather.field('units', label='Display')
    return panels.show()


# WS209, changes prices
def _lines_44_47(prices):
    prices.field('region', label='Region')
    prices.field('category', label='Type', required=True)
    prices.field('size', label='Size', default=DEFAULT_SIZE)
    prices.submit(handler=quote)


# WS209, changes weather
def _lines_48_50(weather):
    weather.field('city', label='City')
    weather.field('country', label='Country')
    weather.submit(handler=forecast)


def register_4(panels):
    prices = panels.create('store')
    weather = panels.create('forecast')
    _lines_61_64(prices)
    _lines_65_67(weather)
    prices.column('units', label='Display')
    weather.column('units', label='Display')
    return panels.show()


# WS209, changes prices
def _lines_61_64(prices):
    prices.column('region', label='Region')
    prices.column('category', label='Type', required=True)
    prices.column('size', label='Size', default=DEFAULT_SIZE)
    prices.bind(callback=quote)


# WS209, changes weather
def _lines_65_67(weather):
    weather.column('city', label='City')
    weather.column('country', label='Country')
    weather.bind(callback=forecast)
