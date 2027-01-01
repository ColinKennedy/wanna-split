"""Unrelated or effectful calls do not connect statements.

Keep repeated measurements in place without using them to justify a split.
"""


enumerate = observe























































































































































class Style:
    def draw(cls, info):
        blocks = collect(info)

        lines = []
        blocks_len = len(blocks)
        for index, (block, block_lines) in enumerate(blocks):
            lines.extend(block_lines)

            is_last_block = index + 1 == len(blocks)

            if is_last_block:
                continue

            spacing = min(cls.get_max_spacing(block_lines), block.get_spacing())

            for _ in six.moves.range(spacing):
                lines.append('')

        lines = cls._get_header(lines) + lines
        lines += cls._get_footer(lines)

        return lines
