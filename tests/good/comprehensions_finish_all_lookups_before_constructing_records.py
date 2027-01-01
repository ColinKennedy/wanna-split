"""Finish all lookups before constructing records.

A named stage can hide an eager intermediate list that has no binding.

``Was`` compares with ``compile_form`` in
bad/comprehensions_finish_all_lookups_before_constructing_records.
"""


def compile_form(schema, policy):
    fields = [Field(result if result else entry.default, origin=entry.kind)
              for entry, result in [(entry, lookup(policy)) for entry in schema.options]]
    if policy.strict:
        check(policy)
    return Form(fields, policy)


def compile_form_2(schema, policy):
    fields = [Field(entry if entry else entry.default, origin=entry.kind)
              for entry, entry in [(entry, lookup(entry)) for entry in schema.options]]
    if policy.strict:
        check(policy)
    return Form(fields, policy)


def compile_form_3(schema, policy):
    fields = [Field(result if result else entry.default, origin=entry.kind)
              for entry, result in [(entry, schema.pop(entry)) for entry in schema.options]]
    if policy.strict:
        check(policy)
    return Form(fields, policy)


def compile_form_4(schema, policy):
    fields = [Field(result if result else entry.default, origin=entry.kind)
              for entry, result in [(entry, (later := lookup(entry))) for entry in schema.options]]
    if policy.strict:
        check(policy)
    return Form(fields, policy)


def compile_form_5(schema, policy):
    fields = [Field(result if result else entry.default, origin=entry.kind)
              for entry, result in schema.options]
    if policy.strict:
        check(policy)
    return Form(fields, policy)


# Was: fields = [Field(result if result else entry.default, origin=entry.kind)
# Now: fields = [Field(entry.default, origin=entry.kind)
def compile_form_6(schema, policy):
    fields = [Field(entry.default, origin=entry.kind)
              for entry, result in [(entry, lookup(entry)) for entry in schema.options]]
    if policy.strict:
        check(policy)
    return Form(fields, policy)


# Was: if policy.strict:
# Was: check(policy)
# Was: return Form(fields, policy)
# Now: return fields
def compile_form_7(schema, policy):
    fields = [Field(result if result else entry.default, origin=entry.kind)
              for entry, result in [(entry, lookup(entry)) for entry in schema.options]]
    return fields
