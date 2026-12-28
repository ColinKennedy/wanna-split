//! Collect files in operand order, with stable ordering inside each search.
use globset::{GlobBuilder, GlobMatcher};
use ignore::{DirEntry, WalkBuilder};
use std::collections::HashSet;
use std::path::{Component, Path, PathBuf};
use std::{fs, io};

fn has_pattern(path: &Path) -> bool {
    path.components().any(|component| {
        let Component::Normal(name) = component else {
            return false;
        };
        name.as_encoded_bytes().iter().any(|b| b"*?[{".contains(b))
    })
}

/// Directory in which to start looking for configuration for one operand.
/// An existing name wins over glob syntax, including in a parent directory.
pub fn root(path: &Path) -> &Path {
    if path.is_dir() {
        return path;
    }
    path.ancestors()
        .skip(1)
        .take_while(|p| !p.as_os_str().is_empty())
        .find(|p| !has_pattern(p) || p.is_dir())
        .unwrap_or(Path::new("."))
}

/// A literal root can name a cache explicitly. Prune caches encountered below it.
fn visit(entry: &DirEntry) -> bool {
    const SKIP: &[&str] = &[
        ".git",
        ".hg",
        ".svn",
        ".tox",
        ".nox",
        ".venv",
        "venv",
        ".mypy_cache",
        ".pytest_cache",
        ".ruff_cache",
        "__pycache__",
        "node_modules",
        "target",
        "dist",
        "build",
    ];
    entry.depth() == 0
        || !entry.file_type().is_some_and(|kind| kind.is_dir())
        || !entry
            .file_name()
            .to_str()
            .is_some_and(|name| SKIP.contains(&name))
}

struct Search<'a> {
    directory: &'a Path,
    pattern: Option<GlobMatcher>,
    max_depth: Option<usize>,
}

fn no_matches(path: &Path) -> io::Error {
    io::Error::new(
        io::ErrorKind::NotFound,
        format!("No files match {}", path.display()),
    )
}

impl<'a> Search<'a> {
    fn new(path: &'a Path) -> io::Result<Self> {
        let directory = root(path);
        if path == directory {
            return Ok(Self {
                directory,
                pattern: None,
                max_depth: None,
            });
        }
        let relative = path.strip_prefix(directory).unwrap_or(path);
        let text = relative.to_str().ok_or_else(|| {
            io::Error::new(
                io::ErrorKind::InvalidInput,
                format!("Invalid glob {}", path.display()),
            )
        })?;
        let glob = GlobBuilder::new(text)
            .literal_separator(true)
            .case_insensitive(cfg!(windows))
            .build()
            .map_err(|error| io::Error::new(io::ErrorKind::InvalidInput, error))?;
        if !directory.try_exists()? {
            return Err(no_matches(path));
        }
        let recursive = relative.components().any(|part| part.as_os_str() == "**");
        Ok(Self {
            directory,
            pattern: Some(glob.compile_matcher()),
            max_depth: (!recursive).then(|| relative.components().count()),
        })
    }

    fn files(&self, respect_gitignore: bool) -> impl Iterator<Item = io::Result<PathBuf>> + '_ {
        WalkBuilder::new(self.directory)
            .standard_filters(respect_gitignore)
            .require_git(false)
            .hidden(false)
            .follow_links(false)
            .max_depth(self.max_depth)
            .filter_entry(visit)
            .build()
            .filter_map(|result| {
                let entry = match result {
                    Ok(entry) => entry,
                    Err(error) => return Some(Err(io::Error::other(error))),
                };
                if !entry.file_type()?.is_file() {
                    return None;
                }
                let relative = entry.path().strip_prefix(self.directory).ok()?;
                if self
                    .pattern
                    .as_ref()
                    .is_some_and(|pattern| !pattern.is_match(relative))
                {
                    return None;
                }
                Some(Ok(if self.directory == Path::new(".") {
                    relative.to_owned()
                } else {
                    entry.into_path()
                }))
            })
    }

    fn collect(
        &self,
        path: &Path,
        respect_gitignore: bool,
        include: &mut impl FnMut(&Path) -> io::Result<bool>,
    ) -> io::Result<Vec<PathBuf>> {
        let mut matches = self.files(respect_gitignore).peekable();
        // A real match excluded by configuration or .gitignore is different
        // from a mistyped pattern. Only retry an empty glob search.
        if self.pattern.is_some()
            && matches.peek().is_none()
            && (!respect_gitignore || self.files(false).next().transpose()?.is_none())
        {
            return Err(no_matches(path));
        }
        let mut hits = Vec::new();
        for hit in matches {
            let file = hit?;
            if include(&file)? {
                hits.push(file);
            }
        }
        hits.sort_unstable();
        Ok(hits)
    }
}

/// Expand folders and quoted patterns, preserving explicit file arguments.
/// The caller applies configured include patterns to discovered files only.
pub fn discover<'a>(
    inputs: impl IntoIterator<Item = (&'a PathBuf, bool)>,
    mut include: impl FnMut(&Path) -> io::Result<bool>,
) -> io::Result<Vec<PathBuf>> {
    let mut files = Vec::new();
    let mut seen = HashSet::new();
    for (path, respect_gitignore) in inputs {
        let hits = match fs::metadata(path) {
            Ok(metadata) if metadata.is_file() => vec![path.clone()],
            Ok(metadata) if !metadata.is_dir() => {
                return Err(io::Error::new(
                    io::ErrorKind::InvalidInput,
                    format!("Expected a file or directory at {}", path.display()),
                ));
            }
            Err(error) if !has_pattern(path) => {
                return Err(io::Error::new(
                    error.kind(),
                    format!("{}: {error}", path.display()),
                ));
            }
            _ => Search::new(path)?.collect(path, respect_gitignore, &mut include)?,
        };
        for file in hits {
            if seen.insert(fs::canonicalize(&file)?) {
                files.push(file);
            }
        }
    }
    Ok(files)
}

#[cfg(test)]
mod tests {
    use super::*;
    use tempfile::tempdir;

    fn discover(
        paths: &[PathBuf],
        respect_gitignore: bool,
        include: impl FnMut(&Path) -> io::Result<bool>,
    ) -> io::Result<Vec<PathBuf>> {
        super::discover(paths.iter().map(|p| (p, respect_gitignore)), include)
    }

    fn create(base: &Path, name: &str) -> PathBuf {
        let file = base.join(name);
        fs::create_dir_all(file.parent().unwrap()).unwrap();
        fs::write(&file, "").unwrap();
        file
    }

    fn python(path: &Path) -> io::Result<bool> {
        Ok(path.extension().is_some_and(|ext| ext == "py"))
    }

    #[test]
    fn scan_in_argument_order_and_keep_the_first_spelling() {
        let dir = tempdir().unwrap();
        let here = dir.path();
        let second = create(here, "2.py");
        let tenth = create(here, "10.py");
        let nested = create(here, "pkg/a.py");
        let first = here.join("pkg/../2.py");
        let paths = [first.clone(), here.to_owned(), second, here.join("**/*.py")];
        assert_eq!(
            discover(&paths, false, python).unwrap(),
            [first, tenth, nested]
        );
    }

    #[test]
    fn one_star_cannot_cross_a_separator_but_two_can_match_any_depth() {
        let dir = tempdir().unwrap();
        let here = dir.path();
        let a = create(here, "a.py");
        let b = create(here, "b.py");
        let other = create(here, "nested/c.py");
        let deep = create(here, "nested/sub/d.py");
        create(here, "nested/stub.pyi");
        let scan = |pattern: &str| discover(&[here.join(pattern)], false, python).unwrap();
        assert_eq!(scan("*.py"), [a.clone(), b.clone()]);
        assert_eq!(scan("*/?.py"), std::slice::from_ref(&other));
        assert_eq!(scan("**/[ac].py"), [a.clone(), other.clone()]);
        assert_eq!(scan("**/*.py"), [a, b, other, deep]);
    }

    #[test]
    fn existing_brackets_are_literal_and_an_explicit_file_bypasses_the_filter() {
        let dir = tempdir().unwrap();
        let here = dir.path();
        let file = create(here, "pkg[1]/[ab].script");
        let a = create(here, "pkg[1]/a.py");
        create(here, "pkg1/b.py");
        let glob = here.join("pkg[1]/*.py");
        assert_eq!(root(&file), here.join("pkg[1]"));
        assert_eq!(root(&glob), here.join("pkg[1]"));
        assert_eq!(root(here), here);
        assert_eq!(root(Path::new("**/*.py")), Path::new("."));
        let found = discover(&[file.clone(), glob], false, python).unwrap();
        assert_eq!(found, [file, a]);
    }

    #[test]
    fn ignored_matches_are_silent_and_explicit_files_still_win() {
        let dir = tempdir().unwrap();
        let here = dir.path();
        fs::write(here.join(".gitignore"), "drop*.py\n!drop_keep.py\n").unwrap();
        let excluded = create(here, "drop.py");
        let included = create(here, "drop_keep.py");
        let pattern = here.join("drop?.py");
        let another = create(here, "drop2.py");
        assert!(discover(&[pattern], true, python).unwrap().is_empty());
        assert_eq!(
            discover(&[here.to_owned(), excluded.clone()], true, python).unwrap(),
            [included.clone(), excluded.clone()]
        );
        assert_eq!(
            discover(&[here.to_owned()], false, python).unwrap(),
            [excluded, another, included]
        );
    }

    #[test]
    fn include_is_configurable_and_errors_propagate() {
        let dir = tempdir().unwrap();
        let here = dir.path();
        let custom = create(here, "module.pyx");
        let paths = [here.join("*.pyx")];
        assert!(discover(&paths, false, python).unwrap().is_empty());
        assert_eq!(discover(&paths, false, |_| Ok(true)).unwrap(), [custom]);
        let error = discover(&paths, false, |_| Err(io::Error::other("bad project")));
        assert_eq!(error.unwrap_err().to_string(), "bad project");
    }

    #[test]
    fn distinguish_empty_directories_from_missing_and_invalid_operands() {
        let dir = tempdir().unwrap();
        let here = dir.path();
        assert!(discover(&[here.to_owned()], true, python)
            .unwrap()
            .is_empty());
        for name in ["no-file.py", "missing*.py", "unclosed[.py"] {
            let error = discover(&[here.join(name)], true, python).unwrap_err();
            assert!(error.to_string().contains(name), "{error}");
        }
        let missing = here.join("absent").join("*.py");
        let error = discover(std::slice::from_ref(&missing), true, python).unwrap_err();
        assert_eq!(error.kind(), io::ErrorKind::NotFound);
        assert_eq!(
            error.to_string(),
            format!("No files match {}", missing.display())
        );
    }

    #[test]
    fn skip_nested_caches_and_directory_symlinks() {
        let dir = tempdir().unwrap();
        let here = dir.path();
        let file = create(here, "app/main.py");
        for name in [".git", ".venv", "__pycache__", "target", "node_modules"] {
            create(here, &format!("app/{name}/module.py"));
        }
        #[cfg(unix)]
        std::os::unix::fs::symlink(here, here.join("app/link")).unwrap();
        assert_eq!(discover(&[here.to_owned()], false, python).unwrap(), [file]);
    }
}
