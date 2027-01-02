"""Finish all lookups before constructing records.

A named stage can hide an eager intermediate list that has no binding.

``Was`` compares with ``compile_form`` in
bad/comprehensions_finish_all_lookups_before_constructing_records.
"""


# Was: fields = [Field(result if result else entry.default, origin=entry.kind)
# Now: fields = [Field(entry.default, origin=entry.kind)
def compile_form(schema, policy):
    fields = [Field(entry.default, origin=entry.kind)
              for entry, result in [(entry, lookup(entry)) for entry in schema.options]]
    if policy.strict:
        check(policy)
    return Form(fields, policy)
