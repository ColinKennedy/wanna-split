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
