//! Find the nearest configured project and resolve its patterns relative to it.
use clap::ValueEnum;
use globset::{GlobBuilder, GlobMatcher};
use serde::Deserialize;
use std::{
    collections::{BTreeMap, HashMap},
    env, fs, io,
    num::NonZeroUsize,
    path::{Component, Path, PathBuf},
    sync::Arc,
};
use wanna_split::{codes::Code, splits::planner::Style};

/// Command-line replacements and additions are always relative to the working directory.
#[derive(Default)]
pub struct Overrides {
    pub include: Vec<String>,
    pub extend_include: Vec<String>,
    pub exclude: Vec<String>,
    pub extend_exclude: Vec<String>,
}

#[derive(Clone, Debug)]
pub struct Settings {
    pub path: Option<PathBuf>,
    pub maximum_plans: NonZeroUsize,
    pub style: Style,
    pub json: bool,
    pub respect_gitignore: bool,
    pub select: Option<Vec<String>>,
    pub extend_select: Vec<String>,
    pub ignore: Vec<String>,
    pub extend_ignore: Vec<String>,
    cwd: PathBuf,
    include: Patterns,
    exclude: Patterns,
    per_file: Vec<(Pattern, Vec<String>)>,
}

impl Settings {
    /// A directory scan only includes files that match the configured extensions or globs.
    pub fn includes(&self, file: &Path) -> bool {
        self.include.matches(&resolve(&self.cwd, file), false)
    }

    pub fn excludes(&self, file: &Path) -> bool {
        self.exclude.matches(&resolve(&self.cwd, file), true)
    }

    /// Combine every matching pattern. A directory ignore applies to all its children.
    pub fn per_file_ignores(&self, file: &Path) -> Vec<String> {
        let path = resolve(&self.cwd, file);
        self.per_file
            .iter()
            .filter(|(pattern, _)| pattern.matches(&path, true))
            .flat_map(|(_, rules)| rules.iter().cloned())
            .collect()
    }
}

/// Cache the nearest project for each directory, including directories without settings.
#[derive(Clone)]
pub struct Loader {
    discover: bool,
    fallback: Arc<Settings>,
    include: Patterns,
    exclude: Patterns,
    directories: HashMap<PathBuf, Arc<Settings>>,
}

impl Loader {
    pub fn new(config: Option<&Path>, isolated: bool) -> io::Result<Self> {
        let cwd = env::current_dir()?;
        let fallback = match config {
            Some(_) if isolated => return Err(invalid("--config conflicts with --isolated")),
            Some(path) => {
                let path = resolve(&cwd, path);
                read_settings(&cwd, &path, true)?.ok_or_else(|| {
                    invalid(format!(
                        "{} has no [tool.wanna-split] section",
                        path.display()
                    ))
                })?
            }
            None => Options::default().compile(&cwd, None).map_err(invalid)?,
        };
        Ok(Self {
            discover: config.is_none() && !isolated,
            fallback: Arc::new(fallback),
            include: Patterns::default(),
            exclude: Patterns::default(),
            directories: HashMap::new(),
        })
    }

    pub fn with_overrides(mut self, options: Overrides) -> io::Result<Self> {
        let cwd = &self.fallback.cwd;
        self.include =
            Patterns::new(cwd, &options.include, &options.extend_include).map_err(invalid)?;
        self.exclude =
            Patterns::new(cwd, &options.exclude, &options.extend_exclude).map_err(invalid)?;
        let fallback = Arc::make_mut(&mut self.fallback);
        fallback.include.apply(&self.include);
        fallback.exclude.apply(&self.exclude);
        self.directories.clear();
        Ok(self)
    }

    pub fn for_path(&mut self, path: &Path) -> io::Result<&Settings> {
        if !self.discover {
            return Ok(&self.fallback);
        }
        let mut directory = resolve(&self.fallback.cwd, path);
        if !directory.is_dir() {
            directory.pop();
        }
        if !self.directories.contains_key(&directory) {
            self.load_ancestors(&directory)?;
        }
        Ok(&self.directories[&directory])
    }

    fn load_ancestors(&mut self, directory: &Path) -> io::Result<()> {
        let mut visited = Vec::new();
        let mut settings = self.fallback.clone();
        for ancestor in directory.ancestors() {
            if let Some(cached) = self.directories.get(ancestor) {
                settings = cached.clone();
                break;
            }
            visited.push(ancestor.to_owned());
            let path = ancestor.join("pyproject.toml");
            if let Some(mut found) = read_settings(&self.fallback.cwd, &path, false)? {
                found.include.apply(&self.include);
                found.exclude.apply(&self.exclude);
                settings = Arc::new(found);
                break;
            }
        }
        for path in visited {
            self.directories.insert(path, settings.clone());
        }
        Ok(())
    }
}

fn invalid(message: impl Into<String>) -> io::Error {
    io::Error::new(io::ErrorKind::InvalidInput, message.into())
}

/// Keep the caller's path for symlinks and normalize dot components for matching.
fn resolve(base: &Path, path: &Path) -> PathBuf {
    let mut result = PathBuf::new();
    for component in base.join(path).components() {
        match component {
            Component::CurDir => {}
            Component::ParentDir => {
                result.pop();
            }
            _ => result.push(component),
        }
    }
    result
}

#[derive(Clone, Debug, Default)]
struct Patterns {
    base: Vec<Pattern>,
    extra: Vec<Pattern>,
}

impl Patterns {
    fn new(root: &Path, base: &[String], extra: &[String]) -> Result<Self, String> {
        let compile = |patterns: &[String]| {
            patterns
                .iter()
                .map(|p| Pattern::new(root, p))
                .collect::<Result<Vec<_>, _>>()
        };
        Ok(Self {
            base: compile(base)?,
            extra: compile(extra)?,
        })
    }

    fn apply(&mut self, overrides: &Self) {
        if !overrides.base.is_empty() {
            self.base.clone_from(&overrides.base);
        }
        self.extra.extend_from_slice(&overrides.extra);
    }

    fn matches(&self, path: &Path, parents: bool) -> bool {
        self.base
            .iter()
            .chain(&self.extra)
            .any(|p| p.matches(path, parents))
    }
}

#[derive(Clone, Debug)]
struct Pattern {
    root: PathBuf,
    glob: GlobMatcher,
    basename: bool,
}

impl Pattern {
    fn new(root: &Path, raw: &str) -> Result<Self, String> {
        if raw.trim().is_empty() {
            return Err("empty glob pattern".to_owned());
        }
        let normalized = raw.replace('\\', "/");
        let value = normalized.trim_end_matches('/');
        let mut root = root.to_owned();
        let basename = !value.contains('/');
        // An explicit config can sit in a subdirectory of the tree it covers.
        let mut pattern = value.trim_start_matches("./");
        while let Some(rest) = pattern.strip_prefix("../") {
            root.pop();
            pattern = rest;
        }
        if Path::new(value).is_absolute() {
            root.clear();
        }
        let glob = GlobBuilder::new(pattern)
            .literal_separator(true)
            .case_insensitive(cfg!(windows))
            .build()
            .map_err(|error| format!("invalid pattern {raw:?}: {error}"))?
            .compile_matcher();
        Ok(Self {
            root,
            glob,
            basename,
        })
    }

    fn matches(&self, path: &Path, parents: bool) -> bool {
        let target = path.strip_prefix(&self.root).unwrap_or(path);
        let matches = |candidate: &Path| {
            if self.basename {
                candidate
                    .file_name()
                    .is_some_and(|name| self.glob.is_match(name))
            } else {
                self.glob.is_match(candidate)
            }
        };
        if parents {
            target
                .ancestors()
                .take_while(|p| !p.as_os_str().is_empty())
                .any(matches)
        } else {
            matches(target)
        }
    }
}

#[derive(Deserialize)]
struct Project {
    tool: Option<Tool>,
}

#[derive(Deserialize)]
struct Tool {
    #[serde(rename = "wanna-split")]
    settings: Option<toml::Table>,
}

#[derive(Deserialize)]
#[serde(rename_all = "lowercase")]
enum Format {
    Text,
    Json,
}

#[derive(Default, Deserialize)]
#[serde(default, deny_unknown_fields, rename_all = "kebab-case")]
struct Options {
    maximum_plans: Option<NonZeroUsize>,
    style: Option<String>,
    json: Option<bool>,
    output_format: Option<Format>,
    respect_gitignore: Option<bool>,
    include: Option<Vec<String>>,
    extend_include: Vec<String>,
    exclude: Vec<String>,
    extend_exclude: Vec<String>,
    select: Option<Vec<String>>,
    extend_select: Vec<String>,
    ignore: Vec<String>,
    extend_ignore: Vec<String>,
    per_file_ignores: BTreeMap<String, Vec<String>>,
}

impl Options {
    /// Allow rules at the top level or in the lint table. Never silently replace one.
    fn parse(text: &str) -> Result<Option<Self>, String> {
        let project: Project = toml::from_str(text).map_err(|e| e.to_string())?;
        let Some(mut table) = project.tool.and_then(|tool| tool.settings) else {
            return Ok(None);
        };
        if let Some(lint) = table.remove("lint") {
            let toml::Value::Table(entries) = lint else {
                return Err("expected a [tool.wanna-split.lint] table".to_owned());
            };
            for (key, value) in entries {
                match key.as_str() {
                    "select" | "ignore" | "extend-ignore" | "extend-select"
                    | "per-file-ignores" => {}
                    _ => return Err(format!("unknown [tool.wanna-split.lint] field {key:?}")),
                }
                if table.insert(key.clone(), value).is_some() {
                    return Err(format!("set {key:?} either at the top level or under lint"));
                }
            }
        }
        table.try_into().map(Some).map_err(|e| e.to_string())
    }

    fn compile(self, cwd: &Path, file: Option<&Path>) -> Result<Settings, String> {
        let root = file.and_then(Path::parent).unwrap_or(cwd);
        // Catch typos even if a per-file pattern currently matches no files.
        for selector in self
            .select
            .iter()
            .flatten()
            .chain(&self.extend_select)
            .chain(&self.ignore)
            .chain(&self.extend_ignore)
            .chain(self.per_file_ignores.values().flatten())
        {
            Code::validate_selector(selector)?;
        }
        let style = match self.style {
            Some(name) => Style::from_str(&name, false).map_err(|_| {
                format!("invalid style {name:?}, expected ranges, caller, deep, review or outline")
            })?,
            None => Style::Review,
        };
        let json = match (self.json, self.output_format) {
            (Some(_), Some(_)) => return Err("set either json or output-format".to_owned()),
            (Some(flag), None) => flag,
            (None, format) => matches!(format, Some(Format::Json)),
        };
        let include = self
            .include
            .unwrap_or_else(|| ["*.py", "*.pyi", "*.pyw"].map(String::from).into());
        let mut per_file = Vec::new();
        for (pattern, selectors) in self.per_file_ignores {
            per_file.push((Pattern::new(root, &pattern)?, selectors));
        }
        Ok(Settings {
            path: file.map(Path::to_owned),
            cwd: cwd.to_owned(),
            maximum_plans: self.maximum_plans.unwrap_or(NonZeroUsize::MIN),
            style,
            json,
            respect_gitignore: self.respect_gitignore.unwrap_or(true),
            include: Patterns::new(root, &include, &self.extend_include)?,
            exclude: Patterns::new(root, &self.exclude, &self.extend_exclude)?,
            select: self.select,
            ignore: self.ignore,
            extend_select: self.extend_select,
            extend_ignore: self.extend_ignore,
            per_file,
        })
    }
}

fn read_settings(cwd: &Path, path: &Path, required: bool) -> io::Result<Option<Settings>> {
    let contents = match fs::read_to_string(path) {
        Ok(text) => text,
        Err(error) if !required && error.kind() == io::ErrorKind::NotFound => return Ok(None),
        Err(error) => {
            return Err(io::Error::new(
                error.kind(),
                format!("{}: {error}", path.display()),
            ))
        }
    };
    Options::parse(&contents)
        .and_then(|options| options.map(|o| o.compile(cwd, Some(path))).transpose())
        .map_err(|error| invalid(format!("{}: {error}", path.display())))
}

#[cfg(test)]
mod tests {
    use super::*;
    use tempfile::tempdir;

    fn project(root: &Path, contents: &str) -> PathBuf {
        fs::create_dir_all(root).unwrap();
        let file = root.join("pyproject.toml");
        fs::write(&file, contents).unwrap();
        file
    }

    #[test]
    fn the_nearest_configured_project_wins_even_across_an_unrelated_project() {
        let temp = tempdir().unwrap();
        let root = temp.path();
        let package = root.join("src");
        let child = package.join("child");
        let outer = project(
            root,
            "[tool.wanna-split]\nmaximum-plans = 3\nstyle = 'caller'",
        );
        project(&package, "[tool.ruff]\nline-length = 120");
        let inner = project(
            &child,
            "[tool.wanna-split]\noutput-format = 'json'\nrespect-gitignore = false",
        );
        let mut loader = Loader::new(None, false).unwrap();
        let settings = loader.for_path(&package.join("sample.py")).unwrap();
        assert_eq!(settings.path.as_ref(), Some(&outer));
        assert_eq!(settings.maximum_plans.get(), 3);
        assert_eq!(settings.style, Style::Caller);
        assert!(settings.respect_gitignore);
        let settings = loader.for_path(&child).unwrap();
        assert_eq!(settings.path.as_ref(), Some(&inner));
        assert_eq!(settings.maximum_plans.get(), 1);
        assert_eq!(settings.style, Style::Review);
        assert!(settings.json);
        assert!(!settings.respect_gitignore);
        assert_eq!(loader.for_path(root).unwrap().path.as_ref(), Some(&outer));
    }

    #[test]
    fn explicit_and_isolated_loading_skip_automatic_discovery() {
        let temp = tempdir().unwrap();
        let root = temp.path();
        project(root, "[tool.wanna-split]\nunknown = true");
        let file = project(&root.join("other"), "[tool.wanna-split]\njson = true");
        let mut configured = Loader::new(Some(&file), false).unwrap();
        let mut isolated = Loader::new(None, true).unwrap();
        assert!(configured.for_path(root).unwrap().json);
        let defaults = isolated.for_path(root).unwrap();
        assert!(!defaults.json && defaults.path.is_none());
        for name in ["a.py", "a.pyi", "a.pyw"] {
            assert!(defaults.includes(Path::new(name)));
        }
        assert!(!defaults.includes(Path::new("a.md")));
        assert!(Loader::new(Some(&file), true).is_err());
        assert!(Loader::new(Some(&root.join("missing.toml")), false).is_err());
    }

    #[test]
    fn paths_are_relative_to_the_project_and_a_star_never_crosses_a_separator() {
        let temp = tempdir().unwrap();
        let root = temp.path();
        project(
            root,
            r#"
            [tool.wanna-split]
            include = ["src/*.py"]
            extend-include = ["**/*.pyi"]
            exclude = ["src/generated", "old"]
            extend-exclude = ["**/test_*.py"]
        "#,
        );
        let mut loader = Loader::new(None, false).unwrap();
        let settings = loader.for_path(root).unwrap();
        assert!(settings.includes(&root.join("src/a.py")));
        assert!(!settings.includes(&root.join("src/lib/a.py")));
        assert!(settings.includes(&root.join("src/lib/a.pyi")));
        assert!(settings.includes(&root.join("top.pyi")));
        assert!(settings.excludes(&root.join("src/generated/sub/a.py")));
        assert!(!settings.excludes(&root.join("pkg/src/generated/a.py")));
        assert!(settings.excludes(&root.join("src/old/a.py")));
        assert!(settings.excludes(&root.join("src/lib/test_a.py")));
        assert!(!settings.excludes(&root.join("src/tests.py")));
    }

    #[test]
    fn command_line_replacements_keep_extensions_and_use_the_working_directory() {
        let temp = tempdir().unwrap();
        let file = project(
            temp.path(),
            r#"
            [tool.wanna-split]
            include = ["*.txt"]
            extend-include = ["*.ipynb"]
            exclude = ["old"]
            extend-exclude = ["archived"]
        "#,
        );
        let mut loader = Loader::new(Some(&file), false)
            .unwrap()
            .with_overrides(Overrides {
                include: vec!["src/*.py".into()],
                extend_include: vec!["**/*.pyw".into()],
                exclude: vec!["src/generated".into()],
                extend_exclude: vec!["new".into()],
            })
            .unwrap();
        let settings = loader.for_path(temp.path()).unwrap();
        assert!(settings.includes(Path::new("./src/lib.py")));
        assert!(!settings.includes(&temp.path().join("src/lib.py")));
        assert!(!settings.includes(Path::new("src/a.txt")));
        assert!(settings.includes(Path::new("src/a.ipynb")));
        assert!(settings.includes(Path::new("a.pyw")));
        assert!(!settings.excludes(Path::new("old/a.py")));
        assert!(settings.excludes(Path::new("src/generated/a.py")));
        assert!(settings.excludes(Path::new("new/a.py")));
        assert!(settings.excludes(Path::new("archived/a.py")));
    }

    #[test]
    fn matching_rule_lists_stack_and_empty_selection_is_distinct_from_omitted() {
        let temp = tempdir().unwrap();
        let root = temp.path();
        project(
            root,
            r#"
            [tool.wanna-split]
            select = []
            [tool.wanna-split.lint]
            extend-select = ["WS2"]
            ignore = ["WS203"]
            extend-ignore = ["WS204"]
            [tool.wanna-split.lint.per-file-ignores]
            "test_*.py" = ["WS201"]
            "tests/**" = ["WS202"]
            "vendor" = ["ALL"]
        "#,
        );
        let mut loader = Loader::new(None, false).unwrap();
        let settings = loader.for_path(root).unwrap();
        assert_eq!(settings.select, Some(Vec::new()));
        assert_eq!(settings.extend_select, ["WS2"]);
        assert_eq!(settings.ignore, ["WS203"]);
        assert_eq!(settings.extend_ignore, ["WS204"]);
        assert_eq!(
            settings.per_file_ignores(&root.join("tests/a/test_one.py")),
            ["WS201", "WS202"]
        );
        assert!(settings
            .per_file_ignores(&root.join("a/tests/lib.py"))
            .is_empty());
        assert_eq!(
            settings.per_file_ignores(&root.join("src/vendor/a.py")),
            ["ALL"]
        );
    }

    #[test]
    fn reject_invalid_settings_with_the_offending_path() {
        let temp = tempdir().unwrap();
        for (config, detail) in [
            ("maximum-plans = 0", "maximum-plans"),
            ("style = 'terse'", "terse"),
            ("output-format = 'plain'", "output-format"),
            ("unknown = 1", "unknown"),
            ("exclude = ['[invalid']", "invalid"),
            ("lint.igmore = ['WS201']", "igmore"),
            ("lint.style = 'ranges'", "style"),
            ("lint.per-file-ignores.'never.py' = ['WS289']", "WS289"),
            ("lint.select = ['WS1']", "WS1"),
            ("ignore = []\nlint.ignore = []", "ignore"),
            ("json = true\noutput-format = 'text'", "json"),
        ] {
            let path = project(temp.path(), &format!("[tool.wanna-split]\n{config}"));
            let error = Loader::new(Some(&path), false).err().unwrap().to_string();
            assert!(
                error.contains("pyproject.toml") && error.contains(detail),
                "{config}: {error}"
            );
        }
    }
}
