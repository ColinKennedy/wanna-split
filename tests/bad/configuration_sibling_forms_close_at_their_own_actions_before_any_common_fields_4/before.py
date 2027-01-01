"""Sibling forms close at their own actions before any common fields.

Distinguish self-contained configuration policy from ordinary assignments.
"""


def register(panels):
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
