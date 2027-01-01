"""Finish all lookups before constructing records.

A named stage can hide an eager intermediate list that has no binding.

``Was`` compares with ``compile_form`` in
bad/comprehensions_finish_all_lookups_before_constructing_records.
"""


def compile_form(schema, policy):
    fields = [Field(result if result else entry.default, origin=entry.kind)
              for entry, result in [(entry, (later := lookup(entry))) for entry in schema.options]]
    if policy.strict:
        check(policy)
    return Form(fields, policy)
