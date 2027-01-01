"""Run the example. The Rust tests compare what each version logs."""

from types import SimpleNamespace as Space

def _get_TT_tag(font, tag):
    log("tag", tag)
    return tag

class Font:
    def getGlyphOrder(self):
        log("glyph order")
        return ["a", "b"]

class Model:
    def getDeltasAndSupports(self, values, round):
        log("deltas", list(values))
        if values[0] is None:
            raise ValueError("no default")
        return [round(value or 0) for value in values]

def call(tag, *widths):
    fonts = [
        {
            "hmtx": Space(metrics={"a": (width, 0), "b": (5.5, 0)}),
            "VORG": Space(VOriginRecords={"b": width}, defaultVertOriginY=880),
        }
        for width in widths
    ]
    fields = Space(tableTag=tag, metricsTag="hmtx")
    return _get_advance_metrics(Font(), Model(), fonts, ["wght"], fields)

CALLS = [
    lambda: call("HVAR", 1.2, 3),
    lambda: call("VVAR", 1.2, 0xFFFF),
    lambda: call("VVAR", 0xFFFF, 1),
]
