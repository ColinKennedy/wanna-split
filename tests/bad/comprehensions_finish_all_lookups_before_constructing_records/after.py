"""Finish all lookups before constructing records.

A named stage can hide an eager intermediate list that has no binding.
"""


def compile_form(schema, policy):
    fields = _lines_8_9(schema)
    if policy.strict:
        check(policy)
    return Form(fields, policy)


# WS201
def _lines_8_9(schema):
    fields = [Field(result if result else entry.default, origin=entry.kind)
              for entry, result in [(entry, lookup(entry)) for entry in schema.options]]
    return fields
