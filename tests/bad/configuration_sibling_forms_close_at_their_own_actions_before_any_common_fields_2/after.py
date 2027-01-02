"""Sibling forms close at their own actions before any common fields.

Distinguish self-contained configuration policy from ordinary assignments.

``Was`` compares with ``register`` in
bad/configuration_sibling_forms_close_at_their_own_actions_before_any_common_fields.
"""


# Now: prices.field('user', label='Name')
def register(panels):
    prices = panels.create('store')
    weather = panels.create('forecast')
    _lines_14_17(prices)
    _lines_18_20(weather)
    prices.field('user', label='Name')
    prices.field('units', label='Display')
    weather.field('units', label='Display')
    return panels.show()


# WS209, changes prices
def _lines_14_17(prices):
    prices.field('region', label='Region')
    prices.field('category', label='Type', required=True)
    prices.field('size', label='Size', default=DEFAULT_SIZE)
    prices.submit(handler=quote)


# WS209, changes weather
def _lines_18_20(weather):
    weather.field('city', label='City')
    weather.field('country', label='Country')
    weather.submit(handler=forecast)
