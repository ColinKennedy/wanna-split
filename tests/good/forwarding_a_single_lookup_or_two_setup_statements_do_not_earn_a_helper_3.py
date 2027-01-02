"""A single lookup or two setup statements do not earn a helper.

Identify validation that belongs to a computed result, even without a private
local.
"""


def prepare(cls):
    value = len(cls.__members__)
    member = int.__new__(cls, value)
    member._value_ = value
    member.description = describe(member)
    return member
