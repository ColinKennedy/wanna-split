//! Find the nearest configured project. Each pattern is relative to the file defining it.
use clap::ValueEnum;
use globset::{GlobBuilder, GlobMatcher};
use serde::Deserialize;
use std::{
    collections::{BTreeMap, HashMap, HashSet},
    env, fs, io,
    num::NonZeroUsize,
    path::{Component, Path, PathBuf},
    sync::Arc,
};
use wanna_split::{codes::Code, splits::planner::Style};

const DEFAULT_EXCLUDE: [&str; 15] = [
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
    pub allow_reordering: bool,
    pub style: Style,
    pub json: bool,
    pub respect_gitignore: bool,
    pub force_exclude: bool,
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
    fn defaults(cwd: &Path, root: &Path) -> Result<Self, String> {
        Ok(Self {
            path: None,
            cwd: cwd.to_owned(),
            maximum_plans: NonZeroUsize::MIN,
            allow_reordering: false,
            style: Style::Review,
            json: false,
            respect_gitignore: true,
            force_exclude: false,
            include: Patterns::new(root, &["*.py", "*.pyi", "*.pyw"].map(String::from), &[])?,
            exclude: Patterns::new(root, &DEFAULT_EXCLUDE.map(String::from), &[])?,
            select: None,
            ignore: Vec::new(),
            extend_select: Vec::new(),
            extend_ignore: Vec::new(),
            per_file: Vec::new(),
        })
    }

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
                read_settings(&cwd, &path, true)?.ok_or_else(|| missing_settings(&path))?
            }
            None => Settings::defaults(&cwd, &cwd).map_err(invalid)?,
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

    /// Files in the same project share its settings, including across workers.
    pub fn for_path(&mut self, path: &Path) -> io::Result<Arc<Settings>> {
        if !self.discover {
            return Ok(Arc::clone(&self.fallback));
        }
        let mut directory = resolve(&self.fallback.cwd, path);
        if !directory.is_dir() {
            directory.pop();
        }
        if !self.directories.contains_key(&directory) {
            self.load_ancestors(&directory)?;
        }
        Ok(Arc::clone(&self.directories[&directory]))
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

fn missing_settings(path: &Path) -> io::Error {
    invalid(format!(
        "{} has no [tool.wanna-split] section",
        path.display()
    ))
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
        let mut patterns = Self::default();
        patterns.configure(root, Some(base), extra)?;
        Ok(patterns)
    }

    fn configure(
        &mut self,
        root: &Path,
        base: Option<&[String]>,
        extra: &[String],
    ) -> Result<(), String> {
        if let Some(patterns) = base {
            self.base = patterns
                .iter()
                .map(|p| Pattern::new(root, p))
                .collect::<Result<_, _>>()?;
        }
        for pattern in extra {
            self.extra.push(Pattern::new(root, pattern)?);
        }
        Ok(())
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
    extend: Option<PathBuf>,
    maximum_plans: Option<NonZeroUsize>,
    allow_reordering: Option<bool>,
    style: Option<String>,
    json: Option<bool>,
    output_format: Option<Format>,
    respect_gitignore: Option<bool>,
    force_exclude: Option<bool>,
    include: Option<Vec<String>>,
    extend_include: Vec<String>,
    exclude: Option<Vec<String>>,
    extend_exclude: Vec<String>,
    select: Option<Vec<String>>,
    extend_select: Vec<String>,
    ignore: Option<Vec<String>>,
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

    fn apply(self, settings: &mut Settings, file: &Path) -> Result<(), String> {
        let root = file.parent().unwrap_or(&settings.cwd);
        // Catch typos even if a per-file pattern currently matches no files.
        for selector in self
            .select
            .iter()
            .flatten()
            .chain(&self.extend_select)
            .chain(self.ignore.iter().flatten())
            .chain(&self.extend_ignore)
            .chain(self.per_file_ignores.values().flatten())
        {
            Code::validate_selector(selector)?;
        }
        settings.path = Some(file.to_owned());
        settings.maximum_plans = self.maximum_plans.unwrap_or(settings.maximum_plans);
        settings.allow_reordering = self.allow_reordering.unwrap_or(settings.allow_reordering);
        settings.respect_gitignore = self.respect_gitignore.unwrap_or(settings.respect_gitignore);
        settings.force_exclude = self.force_exclude.unwrap_or(settings.force_exclude);
        if let Some(name) = self.style {
            settings.style = Style::from_str(&name, false).map_err(|_| {
                format!("invalid style {name:?}, expected ranges, caller, deep, review or outline")
            })?;
        }
        settings.json = match (self.json, self.output_format) {
            (Some(_), Some(_)) => return Err("set either json or output-format".to_owned()),
            (Some(flag), None) => flag,
            (None, Some(format)) => matches!(format, Format::Json),
            (None, None) => settings.json,
        };
        settings
            .include
            .configure(root, self.include.as_deref(), &self.extend_include)?;
        settings
            .exclude
            .configure(root, self.exclude.as_deref(), &self.extend_exclude)?;
        if let Some(select) = self.select {
            settings.select = Some(select);
        }
        if let Some(ignore) = self.ignore {
            settings.ignore = ignore;
        }
        settings.extend_select.extend(self.extend_select);
        settings.extend_ignore.extend(self.extend_ignore);
        for (pattern, selectors) in self.per_file_ignores {
            settings
                .per_file
                .push((Pattern::new(root, &pattern)?, selectors));
        }
        Ok(())
    }
}

fn read_options(path: &Path, required: bool) -> io::Result<Option<Options>> {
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
    Options::parse(&contents).map_err(|error| invalid(format!("{}: {error}", path.display())))
}

fn read_settings(cwd: &Path, path: &Path, required: bool) -> io::Result<Option<Settings>> {
    let Some(options) = read_options(path, required)? else {
        return Ok(None);
    };
    // Follow only explicit extensions. Canonical paths catch cycles through links,
    // while each original path supplies the base for its own relative globs.
    let mut layers = vec![(path.to_owned(), options)];
    let mut seen = HashSet::new();
    while let Some((file, options)) = layers.last() {
        let Some(parent) = &options.extend else { break };
        if !seen.insert(fs::canonicalize(file)?) {
            return Err(invalid(format!(
                "configuration extend cycle at {}",
                file.display()
            )));
        }
        if parent.as_os_str().is_empty() {
            return Err(invalid(format!("{}: empty extend path", file.display())));
        }
        let parent = resolve(file.parent().unwrap_or(cwd), parent);
        let options = read_options(&parent, true)?.ok_or_else(|| missing_settings(&parent))?;
        layers.push((parent, options));
    }
    let mut settings = Settings::defaults(cwd, path.parent().unwrap_or(cwd)).map_err(invalid)?;
    for (file, options) in layers.into_iter().rev() {
        options
            .apply(&mut settings, &file)
            .map_err(|error| invalid(format!("{}: {error}", file.display())))?;
    }
    Ok(Some(settings))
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
    fn exclusions_can_extend_or_replace_default_directories() {
        let temp = tempdir().unwrap();
        let root = temp.path();
        let mut loader = Loader::new(None, true).unwrap();
        let default = loader.for_path(root).unwrap();
        assert!(!default.force_exclude);
        for name in [
            ".git",
            ".venv",
            "__pycache__",
            "node_modules",
            "dist",
            "target",
            "build",
        ] {
            let dir = root.join("src").join(name);
            assert!(default.excludes(&dir));
            assert!(default.excludes(&dir.join("file.py")));
        }
        assert!(!default.excludes(&root.join("src/build.py")));
        for (base, skips_cache) in [("", true), ("exclude = []", false)] {
            let file = project(
                root,
                &format!("[tool.wanna-split]\n{base}\nextend-exclude = ['generated']\nforce-exclude = true"),
            );
            let mut loader = Loader::new(Some(&file), false).unwrap();
            let settings = loader.for_path(root).unwrap();
            assert!(settings.force_exclude);
            assert_eq!(settings.excludes(&root.join("src/.venv/a.py")), skips_cache);
            assert!(settings.excludes(&root.join("src/generated/a.py")));
        }
    }

    #[test]
    fn inherited_patterns_keep_their_roots_and_child_overrides_apply_last() {
        let temp = tempdir().unwrap();
        let root = temp.path();
        let package = root.join("package");
        let child = package.join("api");
        project(
            root,
            r#"
            [tool.wanna-split]
            maximum-plans = 4
            style = "deep"
            force-exclude = true
            output-format = "json"
            include = ["package/api/*.py"]
            exclude = ["vendor"]
            extend-exclude = ["package/api/hidden"]
            [tool.wanna-split.lint]
            select = ["WS201"]
            ignore = ["WS203"]
            extend-ignore = ["WS204"]
            per-file-ignores = {"package/api/*.py" = ["WS205"]}
        "#,
        );
        project(
            &package,
            r#"
            [tool.wanna-split]
            extend = "../pyproject.toml"
            extend-include = ["api/*.pyi"]
            extend-exclude = ["api/old"]
            extend-ignore = ["WS206"]
        "#,
        );
        let file = project(
            &child,
            r#"
            [tool.wanna-split]
            extend = "../pyproject.toml"
            style = "caller"
            json = false
            extend-include = ["src/*.pyw"]
            exclude = []
            extend-exclude = ["src/generated"]
            [tool.wanna-split.lint]
            ignore = []
            extend-select = ["WS208"]
            per-file-ignores = {"a.py" = ["WS207"]}
        "#,
        );
        let mut loader = Loader::new(None, false).unwrap();
        let settings = loader.for_path(&child.join("a.py")).unwrap();
        assert_eq!(settings.path.as_ref(), Some(&file));
        assert_eq!(settings.maximum_plans.get(), 4);
        assert!(settings.force_exclude);
        assert_eq!(settings.style, Style::Caller);
        assert!(!settings.json);
        for name in ["a.py", "a.pyi", "src/a.pyw"] {
            assert!(settings.includes(&child.join(name)), "{name}");
        }
        for name in ["package/api/a.py", "api/a.pyi", "a.pyw"] {
            assert!(!settings.includes(&child.join(name)), "{name}");
        }
        for name in ["hidden", "old", "src/generated"] {
            assert!(settings.excludes(&child.join(name)), "{name}");
        }
        assert!(!settings.excludes(&child.join("vendor/a.py")));
        assert_eq!(settings.select.as_deref().unwrap(), ["WS201"]);
        assert_eq!(settings.extend_select, ["WS208"]);
        assert!(settings.ignore.is_empty());
        assert_eq!(settings.extend_ignore, ["WS204", "WS206"]);
        assert_eq!(
            settings.per_file_ignores(&child.join("a.py")),
            ["WS205", "WS207"]
        );
        assert_eq!(
            settings.per_file_ignores(&child.join("src/a.py")),
            ["WS207"]
        );
    }

    #[test]
    fn inheritance_rejects_cycles_and_missing_or_invalid_parent_projects() {
        let temp = tempdir().unwrap();
        let root = temp.path();
        let path = project(
            &root.join("pkg"),
            "[tool.wanna-split]\nextend = '../pyproject.toml'",
        );
        let error = || Loader::new(Some(&path), false).err().unwrap().to_string();
        assert!(error().contains(&root.join("pyproject.toml").display().to_string()));
        for (parent, problem) in [
            ("[tool.ruff]", "no [tool.wanna-split]"),
            ("[tool.wanna-split]\nignore = ['WS999']", "WS999"),
            ("[tool.wanna-split]\nextend = './pyproject.toml'", "cycle"),
            ("[tool.wanna-split]\nextend = 'pkg/pyproject.toml'", "cycle"),
        ] {
            project(root, parent);
            let message = error();
            assert!(
                message.contains(problem) && message.contains("pyproject.toml"),
                "{message}"
            );
        }
    }

    #[test]
    fn reject_invalid_settings_with_the_offending_path() {
        let temp = tempdir().unwrap();
        for (config, detail) in [
            ("maximum-plans = 0", "maximum-plans"),
            ("force-exclude = 1", "force-exclude"),
            ("extend = ''", "extend"),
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
