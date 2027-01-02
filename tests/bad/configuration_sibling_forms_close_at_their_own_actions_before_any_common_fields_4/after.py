"""Sibling forms close at their own actions before any common fields.

Distinguish self-contained configuration policy from ordinary assignments.
"""


def register(panels):
    prices = panels.create('store')
    weather = panels.create('forecast')
    _lines_10_13(prices)
    _lines_14_16(weather)
    prices.column('units', label='Display')
    weather.column('units', label='Display')
    return panels.show()


# WS209, changes prices
def _lines_10_13(prices):
    prices.column('region', label='Region')
    prices.column('category', label='Type', required=True)
    prices.column('size', label='Size', default=DEFAULT_SIZE)
    prices.bind(callback=quote)


# WS209, changes weather
def _lines_14_16(weather):
    weather.column('city', label='City')
    weather.column('country', label='Country')
    weather.bind(callback=forecast)
