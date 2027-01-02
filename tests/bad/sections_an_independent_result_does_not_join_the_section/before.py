"""An independent result does not join the section.

A caller can own a report without owning every formatting decision.
"""


class Inspector:
    def describe(self, window):
        rows = self.measure(window)
        if window.native:
            lines = ['native']
        else:
            lines = ['embedded']
        lines.append(f'{len(rows)} rows')
        for index, row in enumerate(rows):
            top = min(y for _, y in row)
            bottom = max(y for _, y in row)
            lines.append(f'{index}: {top}..{bottom}')

        unrelated = fetch(window)
        columns = self.columns(rows)
        if columns:
            lines.append('Columns')
            for x, members in columns:
                text = ', '.join(name for name in members if name)
                lines.append(f'{x}: {text}')

        order: list
        refs: list = []
        if window.native:
            order = self.tabs(window)
        else:
            order = self.items(window)
        if order:
            lines.append('Tabs')
            named = []
            for item in order:
                key = register(item)
                if key is not None:
                    named.append((key, item.name))
            refs = [ref for ref, _ in named]
            for n, (ref, label) in enumerate(named, 1):
                lines.append(f'{n}: {ref} {label}')

        pairs = []
        for child in window.children:
            buddy = child.buddy()
            if buddy:
                pairs.append((child, buddy))
        if pairs:
            lines.append('Labels')
            for widget, target in pairs:
                identity = register(widget)
                lines.append(f'{identity}: {register(target)}')
        if window.truncated:
            lines.append('Truncated')
        return {'text': '\n'.join(lines), 'tabs': refs, 'pairs': pairs, 'flags': unrelated}
