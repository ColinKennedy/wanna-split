"""Sibling forms close at their own actions before any common fields.

Distinguish self-contained configuration policy from ordinary assignments.

``Was`` compares with ``register`` in
bad/configuration_sibling_forms_close_at_their_own_actions_before_any_common_fields.
"""


# Now: stats.add('start')
# Now: stats.add('end')
def register(panels):
    prices = panels.create('store')
    weather = panels.create('forecast')
    _lines_15_18(prices)
    _lines_19_21(weather)
    stats.add('start')
    stats.add('end')
    prices.field('units', label='Display')
    weather.field('units', label='Display')
    return panels.show()


# WS209, changes prices
def _lines_15_18(prices):
    prices.field('region', label='Region')
    prices.field('category', label='Type', required=True)
    prices.field('size', label='Size', default=DEFAULT_SIZE)
    prices.submit(handler=quote)


# WS209, changes weather
def _lines_19_21(weather):
    weather.field('city', label='City')
    weather.field('country', label='Country')
    weather.submit(handler=forecast)
