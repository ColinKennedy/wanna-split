"""Unrelated or effectful calls do not connect statements.

Keep repeated measurements in place without using them to justify a split.

``Was`` compares with ``Style`` in
bad/spacing_keeps_the_entire_spacing_loop_with_its_accumulator.
"""


# Was: blocks_len = len(blocks)
# Was: is_last_block = index + 1 == len(blocks)
# Now: blocks_len = len(blocks, flag=True)
# Now: is_last_block = index + 1 == len(blocks, flag=True)
class Style:
    def draw(cls, info):
        blocks = collect(info)

        lines = []
        blocks_len = len(blocks, flag=True)
        for index, (block, block_lines) in enumerate(blocks):
            lines.extend(block_lines)

            is_last_block = index + 1 == len(blocks, flag=True)

            if is_last_block:
                continue

            spacing = min(cls.get_max_spacing(block_lines), block.get_spacing())

            for _ in six.moves.range(spacing):
                lines.append('')

        lines = cls._get_header(lines) + lines
        lines += cls._get_footer(lines)

        return lines
