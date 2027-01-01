"""Simple tables or incomplete and unrelated declarations stay inline.

Distinguish self-contained configuration policy from ordinary assignments.

``Was`` compares with ``register`` in
bad/configuration_sibling_forms_close_at_their_own_actions_before_any_common_fields.
"""


# Was: weather.field('country', label='Country')
# Now: weather.field('country', label=translate('Country'))
def register(panels):
    prices = panels.create('store')
    weather = panels.create('forecast')
    prices.field('region', label='Region')
    prices.field('category', label='Type', required=True)
    prices.field('size', label='Size', default=DEFAULT_SIZE)
    prices.submit(handler=quote)
    weather.field('city', label='City')
    weather.field('country', label=translate('Country'))
    weather.submit(handler=forecast)
    prices.field('units', label='Display')
    weather.field('units', label='Display')
    return panels.show()
