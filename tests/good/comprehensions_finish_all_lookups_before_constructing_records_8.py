"""Finish all lookups before constructing records.

A named stage can hide an eager intermediate list that has no binding.

``Was`` compares with ``compile_form`` in
bad/comprehensions_finish_all_lookups_before_constructing_records.
"""


# Was: if policy.strict:
# Was: check(policy)
# Was: return Form(fields, policy)
# Now: return fields
def compile_form(schema, policy):
    fields = [Field(result if result else entry.default, origin=entry.kind)
              for entry, result in [(entry, lookup(entry)) for entry in schema.options]]
    return fields
