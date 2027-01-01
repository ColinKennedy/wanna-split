"""Sibling forms close at their own actions before any common fields.

Distinguish self-contained configuration policy from ordinary assignments.
"""


def register(panels):
    prices = panels.create('store')
    weather = panels.create('forecast')
    prices.field('region', label='Region')
    prices.field('category', label='Type', required=True)
    prices.field('size', label='Size', default=DEFAULT_SIZE)
    prices.submit(handler=quote)
    weather.field('city', label='City')
    weather.field('country', label='Country')
    weather.submit(handler=forecast)
    prices.field('units', label='Display')
    weather.field('units', label='Display')
    return panels.show()


# Now: prices.field('user', label='Name')
def register_2(panels):
    prices = panels.create('store')
    weather = panels.create('forecast')
    prices.field('region', label='Region')
    prices.field('category', label='Type', required=True)
    prices.field('size', label='Size', default=DEFAULT_SIZE)
    prices.submit(handler=quote)
    weather.field('city', label='City')
    weather.field('country', label='Country')
    weather.submit(handler=forecast)
    prices.field('user', label='Name')
    prices.field('units', label='Display')
    weather.field('units', label='Display')
    return panels.show()


# Now: stats.add('start')
# Now: stats.add('end')
def register_3(panels):
    prices = panels.create('store')
    weather = panels.create('forecast')
    prices.field('region', label='Region')
    prices.field('category', label='Type', required=True)
    prices.field('size', label='Size', default=DEFAULT_SIZE)
    prices.submit(handler=quote)
    weather.field('city', label='City')
    weather.field('country', label='Country')
    weather.submit(handler=forecast)
    stats.add('start')
    stats.add('end')
    prices.field('units', label='Display')
    weather.field('units', label='Display')
    return panels.show()


def register_4(panels):
    prices = panels.create('store')
    weather = panels.create('forecast')
    prices.column('region', label='Region')
    prices.column('category', label='Type', required=True)
    prices.column('size', label='Size', default=DEFAULT_SIZE)
    prices.bind(callback=quote)
    weather.column('city', label='City')
    weather.column('country', label='Country')
    weather.bind(callback=forecast)
    prices.column('units', label='Display')
    weather.column('units', label='Display')
    return panels.show()
