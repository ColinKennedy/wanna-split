class TimestampPackageOrder(PackageOrder):

    def _get_first_after(self, package_family: str) -> Version | None:
        try:
            first_after = self._cached_first_after[package_family]
        except KeyError:
            descending = sorted(iter_packages(package_family), key=lambda p: p.version, reverse=True)
            first_after = None
            for i, package in enumerate(descending):
                if not package.timestamp:
                    continue
                if package.timestamp > self.timestamp:
                    first_after = package.version
                else:
                    break
            if self.rank:
                trimmed_version = package.version.trim(self.rank - 1)
                first_after = None
                for after_package in reversed(descending[:i]):
                    if after_package.version.trim(self.rank - 1) != trimmed_version:
                        first_after = after_package.version
                        break
            self._cached_first_after[package_family] = first_after
        return first_after
