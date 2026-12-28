class _DuplicateListAttribute(base_checker.BaseChecker):

    @classmethod
    def run(cls, package, _):
        values = cls._get_list_attribute(package)
        if not values:
            return []
        requirements = values
        counter = collections.Counter([requirement.name for requirement in requirements])
        duplicates = {package_name for package_name, count in counter.most_common() if count > 1}
        if not duplicates:
            return []
        path = package.filepath
        if len(duplicates) == 1:
            beginning = 'A Rez package was'
        else:
            beginning = 'Multiple Rez packages were'
        summary = beginning + ' listed in ``{cls._attribute_name}`` more than once'.format(cls=cls)
        full = [summary, 'Requirements should only list each Rez package once. But "{duplicates}" requirements was listed multiple times.'.format(duplicates=sorted(duplicates))]
        row = package_parser.get_definition_row(path, cls._attribute_name)
        code = base_checker.Code(short_name='D', long_name=cls.get_long_code())
        text = package_parser.get_line_at_row(path, row)
        location = message_description.Location(path=path, row=row, column=0, text=text)
        return [message_description.Description([summary], location, code=code, full=full)]
