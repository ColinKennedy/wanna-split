# rez_developer_packages 33d13d42 rez_lint/python/rez_lint/plugins/checkers/dangers.py
# inline: _get_duplicates_message.package -> path
class _DuplicateListAttribute(base_checker.BaseChecker):
    @classmethod
    def run(cls, package, _):
        """Find every duplicated dependency in the Rez package.

        Args:
            package (:class:`rez.packages_.Package`):
                The package that will be used to query a list attribute
                for dependencies.

        Returns:
            list[:class:`.Description`]:
                If there's an issue, get all formatted messages.
                Otherwise, return an empty list to show that there's no
                issues.

        """
        values = cls._get_list_attribute(package)

        if not values:
            return []

        duplicates = cls._get_duplicates(values)

        if not duplicates:
            return []

        return cls._get_duplicates_message(package.filepath, duplicates)

    @staticmethod
    def _get_duplicates(requirements):
        """Get every Rez package family that is listed more than once.

        Args:
            requirements (iter[:class`rez.utils.formatting.PackageRequest`]):
                Every recorded Rez package + version range.

        Returns:
            set[str]: The found package families.

        """
        counter = collections.Counter(
            [requirement.name for requirement in requirements]
        )

        return {
            package_name for package_name, count in counter.most_common() if count > 1
        }

    @classmethod
    def _get_duplicates_message(cls, package, duplicates):
        """Create a readable message.

        Args:
            package (str): The path on-disk to the Rez package definition file.
            duplicates (set[str]): The name of every Rez package family that has 2-or-more entries.

        Returns:
            list[:class:`.Description`]: The full, formatted message.

        """
        if len(duplicates) == 1:
            beginning = "A Rez package was"
        else:
            beginning = "Multiple Rez packages were"

        summary = (
            beginning
            + " listed in ``{cls._attribute_name}`` more than once".format(cls=cls)
        )

        full = [
            summary,
            "Requirements should only list each Rez package once. "
            'But "{duplicates}" requirements was listed multiple times.'.format(
                duplicates=sorted(duplicates)
            ),
        ]

        row = package_parser.get_definition_row(package, cls._attribute_name)
        code = base_checker.Code(short_name="D", long_name=cls.get_long_code())
        text = package_parser.get_line_at_row(package, row)

        location = message_description.Location(
            path=package, row=row, column=0, text=text
        )

        return [
            message_description.Description([summary], location, code=code, full=full),
        ]
