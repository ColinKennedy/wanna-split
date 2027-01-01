"""Repeated declarations do not become helpers.

Check the split planner without calling a model.
"""


def configure(parser):
    parser.add_argument('--output')
    parser.add_argument('--mode')
    parser.add_argument('--color')
    return parser
