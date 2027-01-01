"""Unrelated or effectful calls do not connect statements.

Keep repeated measurements in place without using them to justify a split.

``Was`` compares with ``Style`` in
bad/spacing_keeps_the_entire_spacing_loop_with_its_accumulator.
"""


# Was: blocks_len = len(blocks)
# Now: blocks_len = len(info)
class Style:
    def draw(cls, info):
        blocks = collect(info)

        lines = []
        blocks_len = len(info)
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


# Was: blocks_len = len(blocks)
# Now: blocks_len = notify(blocks)
class Style_2:
    def draw(cls, info):
        blocks = collect(info)

        lines = []
        blocks_len = notify(blocks)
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


# Was: blocks_len = len(blocks)
# Was: is_last_block = index + 1 == len(blocks)
# Now: blocks_len = next(blocks)
# Now: is_last_block = index + 1 == next(blocks)
class Style_3:
    def draw(cls, info):
        blocks = collect(info)

        lines = []
        blocks_len = next(blocks)
        for index, (block, block_lines) in enumerate(blocks):
            lines.extend(block_lines)

            is_last_block = index + 1 == next(blocks)

            if is_last_block:
                continue

            spacing = min(cls.get_max_spacing(block_lines), block.get_spacing())

            for _ in six.moves.range(spacing):
                lines.append('')

        lines = cls._get_header(lines) + lines
        lines += cls._get_footer(lines)

        return lines


# Was: blocks_len = len(blocks)
# Was: is_last_block = index + 1 == len(blocks)
# Now: blocks_len = blocks.pop()
# Now: is_last_block = index + 1 == blocks.pop()
class Style_4:
    def draw(cls, info):
        blocks = collect(info)

        lines = []
        blocks_len = blocks.pop()
        for index, (block, block_lines) in enumerate(blocks):
            lines.extend(block_lines)

            is_last_block = index + 1 == blocks.pop()

            if is_last_block:
                continue

            spacing = min(cls.get_max_spacing(block_lines), block.get_spacing())

            for _ in six.moves.range(spacing):
                lines.append('')

        lines = cls._get_header(lines) + lines
        lines += cls._get_footer(lines)

        return lines


# Was: blocks_len = len(blocks)
# Was: is_last_block = index + 1 == len(blocks)
# Now: blocks_len = len(blocks, flag=True)
# Now: is_last_block = index + 1 == len(blocks, flag=True)
class Style_5:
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


# Was: blocks_len = len(blocks)
# Was: is_last_block = index + 1 == len(blocks)
# Now: blocks_len = len(load(blocks))
# Now: is_last_block = index + 1 == len(load(blocks))
class Style_6:
    def draw(cls, info):
        blocks = collect(info)

        lines = []
        blocks_len = len(load(blocks))
        for index, (block, block_lines) in enumerate(blocks):
            lines.extend(block_lines)

            is_last_block = index + 1 == len(load(blocks))

            if is_last_block:
                continue

            spacing = min(cls.get_max_spacing(block_lines), block.get_spacing())

            for _ in six.moves.range(spacing):
                lines.append('')

        lines = cls._get_header(lines) + lines
        lines += cls._get_footer(lines)

        return lines


# Was: def draw(cls, info):
# Now: def draw(cls, info, len):
class Style_7:
    def draw(cls, info, len):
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


# Was: def draw(cls, info):
# Now: def draw(cls, info, enumerate):
class Style_8:
    def draw(cls, info, enumerate):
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


# Now: from lib import len
class Style_9:
    def draw(cls, info):
        from lib import len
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


# Now: len = notify
class Style_10:
    def draw(cls, info):
        len = notify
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


# Was: for index, (block, block_lines) in enumerate(blocks):
# Now: for index, (block, block_lines) in enumerate(info):
class Style_11:
    def draw(cls, info):
        blocks = collect(info)

        lines = []
        blocks_len = len(blocks)
        for index, (block, block_lines) in enumerate(info):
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


# Was: lines.extend(block_lines)
# Now: blocks.append(block_lines)
class Style_12:
    def draw(cls, info):
        blocks = collect(info)

        lines = []
        blocks_len = len(blocks)
        for index, (block, block_lines) in enumerate(blocks):
            blocks.append(block_lines)

            is_last_block = index + 1 == len(blocks)

            if is_last_block:
                continue

            spacing = min(cls.get_max_spacing(block_lines), block.get_spacing())

            for _ in six.moves.range(spacing):
                lines.append('')

        lines = cls._get_header(lines) + lines
        lines += cls._get_footer(lines)

        return lines


# Was: lines.extend(block_lines)
# Now: mutate(blocks)
class Style_13:
    def draw(cls, info):
        blocks = collect(info)

        lines = []
        blocks_len = len(blocks)
        for index, (block, block_lines) in enumerate(blocks):
            mutate(blocks)

            is_last_block = index + 1 == len(blocks)

            if is_last_block:
                continue

            spacing = min(cls.get_max_spacing(block_lines), block.get_spacing())

            for _ in six.moves.range(spacing):
                lines.append('')

        lines = cls._get_header(lines) + lines
        lines += cls._get_footer(lines)

        return lines


# Was: lines.extend(block_lines)
# Now: audit(block_lines)
class Style_14:
    def draw(cls, info):
        blocks = collect(info)

        lines = []
        blocks_len = len(blocks)
        for index, (block, block_lines) in enumerate(blocks):
            audit(block_lines)

            is_last_block = index + 1 == len(blocks)

            if is_last_block:
                continue

            spacing = min(cls.get_max_spacing(block_lines), block.get_spacing())

            for _ in six.moves.range(spacing):
                lines.append('')

        lines = cls._get_header(lines) + lines
        lines += cls._get_footer(lines)

        return lines


# Was: is_last_block = index + 1 == len(blocks)
# Now: len(blocks)
# Now: is_last_block = index == 1
class Style_15:
    def draw(cls, info):
        blocks = collect(info)

        lines = []
        blocks_len = len(blocks)
        for index, (block, block_lines) in enumerate(blocks):
            lines.extend(block_lines)

            len(blocks)
            is_last_block = index == 1

            if is_last_block:
                continue

            spacing = min(cls.get_max_spacing(block_lines), block.get_spacing())

            for _ in six.moves.range(spacing):
                lines.append('')

        lines = cls._get_header(lines) + lines
        lines += cls._get_footer(lines)

        return lines


# Was: if is_last_block:
# Now: if index == 1:
class Style_16:
    def draw(cls, info):
        blocks = collect(info)

        lines = []
        blocks_len = len(blocks)
        for index, (block, block_lines) in enumerate(blocks):
            lines.extend(block_lines)

            is_last_block = index + 1 == len(blocks)

            if index == 1:
                continue

            spacing = min(cls.get_max_spacing(block_lines), block.get_spacing())

            for _ in six.moves.range(spacing):
                lines.append('')

        lines = cls._get_header(lines) + lines
        lines += cls._get_footer(lines)

        return lines


# Was: continue
# Now: pass
class Style_17:
    def draw(cls, info):
        blocks = collect(info)

        lines = []
        blocks_len = len(blocks)
        for index, (block, block_lines) in enumerate(blocks):
            lines.extend(block_lines)

            is_last_block = index + 1 == len(blocks)

            if is_last_block:
                pass

            spacing = min(cls.get_max_spacing(block_lines), block.get_spacing())

            for _ in six.moves.range(spacing):
                lines.append('')

        lines = cls._get_header(lines) + lines
        lines += cls._get_footer(lines)

        return lines
