"""Fonttools get advance metrics.

Suggestions that need one line to move first, with `--allow-reordering`.

From fontTools, `Lib/fontTools/varLib/__init__.py` at
2191a70e03309b5ff8372a30e4f842c954edb8b7. See LICENSES.txt.
"""


def _get_advance_metrics(font, masterModel, master_ttfs, axisTags, tableFields):
    tableTag = tableFields.tableTag
    glyphOrder = font.getGlyphOrder()

    # Build list of source font advance widths for each glyph
    metricsTag = _get_TT_tag(font, tableFields.metricsTag)
    advMetricses = [m[metricsTag].metrics for m in master_ttfs]

    # Build list of source font vertical origin coords for each glyph
    vOrigMetricses = _lines_19_24(master_ttfs, tableTag)

    vOrigDeltasAndSupports = {}
    vhAdvanceDeltasAndSupports = _lines_26_44(advMetricses, glyphOrder, masterModel)

    if vOrigMetricses:
        for glyph in glyphOrder:
            # We need to supply a vOrigs tuple with non-None default values
            # for each glyph. vOrigMetricses contains values only for those
            # glyphs which have a non-default vOrig.
            vOrigs = [
                metrics[glyph] if glyph in metrics else defaultVOrig
                for metrics, defaultVOrig in vOrigMetricses
            ]
            vOrigDeltasAndSupports[glyph] = masterModel.getDeltasAndSupports(
                vOrigs, round=round
            )

    return vhAdvanceDeltasAndSupports, vOrigDeltasAndSupports


# WS201
def _lines_19_24(master_ttfs, tableTag):
    if tableTag == "VVAR" and "VORG" in master_ttfs[0]:
        vOrigMetricses = [m["VORG"].VOriginRecords for m in master_ttfs]
        defaultYOrigs = [m["VORG"].defaultVertOriginY for m in master_ttfs]
        vOrigMetricses = list(zip(vOrigMetricses, defaultYOrigs))
    else:
        vOrigMetricses = None
    return vOrigMetricses


# WS201
# Line 27 moves above line 26, proven safe: it only stores a constant in `vOrigDeltasAndSupports`, which nothing it passes uses
def _lines_26_44(advMetricses, glyphOrder, masterModel):
    vhAdvanceDeltasAndSupports = {}
    # HACK: we treat width 65535 as a sentinel value to signal that a glyph
    # from a non-default master should not participate in computing {H,V}VAR,
    # as if it were missing. Allows to variate other glyph-related data independently
    # from glyph metrics
    sparse_advance = 0xFFFF
    for glyph in glyphOrder:
        vhAdvances = [
            (
                metrics[glyph][0]
                if glyph in metrics and metrics[glyph][0] != sparse_advance
                else None
            )
            for metrics in advMetricses
        ]
        vhAdvanceDeltasAndSupports[glyph] = masterModel.getDeltasAndSupports(
            vhAdvances, round=round
        )
    return vhAdvanceDeltasAndSupports
