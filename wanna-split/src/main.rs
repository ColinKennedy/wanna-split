//! Print private helper recommendations without editing the input.
mod config;
mod discovery;

use clap::{Parser, ValueEnum};
use config::{Loader, Settings};
use std::io::{self, IsTerminal, Write};
use std::path::{Path, PathBuf};
use std::{fs, num::NonZeroUsize, process::ExitCode};
use wanna_split::codes::Code;
use wanna_split::splits::planner::{analyze_with_rules, render, SourcePreview, Style};

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;

#[derive(Clone, Copy, ValueEnum, PartialEq, Eq)]
enum Format {
    Text,
    Json,
}

#[derive(Parser)]
#[command(
    version,
    about = "Find groups of Python statements that could become private helpers",
    after_help = "Exit codes: 0 for no findings, 1 for findings, 2 for errors."
)]
struct Args {
    /// Python files, directories or quoted glob patterns (e.g. "src/**/*.py").
    #[arg(default_value = ".")]
    paths: Vec<PathBuf>,
    /// Apply one pyproject.toml to every input.
    #[arg(long, value_name = "PATH", conflicts_with = "isolated")]
    config: Option<PathBuf>,
    /// Skip project settings.
    #[arg(long)]
    isolated: bool,
    /// List the split rules and exit.
    #[arg(long, conflicts_with = "show_files")]
    rules: bool,
    /// List the files that would be checked and exit.
    #[arg(long)]
    show_files: bool,
    /// Maximum alternative plans per function [default: 1].
    #[arg(long)]
    maximum_plans: Option<NonZeroUsize>,
    /// Choose the level of detail in text reports [default: review].
    #[arg(long, value_enum)]
    style: Option<Style>,
    /// Show the original Python, including comments and literals, beside each text finding.
    #[arg(long)]
    show_source: bool,
    /// Choose the report format [default: text].
    #[arg(long, value_enum)]
    output_format: Option<Format>,
    /// Print JSON, including files with no findings.
    #[arg(long, conflicts_with = "output_format")]
    json: bool,
    #[command(flatten)]
    selection: Selection,
    #[command(flatten)]
    files: Files,
}

#[derive(clap::Args)]
#[command(next_help_heading = "File discovery")]
struct Files {
    /// Replace include patterns for folder and glob searches.
    #[arg(long, value_name = "GLOB")]
    include: Vec<String>,
    /// Add an include pattern.
    #[arg(long, value_name = "GLOB")]
    extend_include: Vec<String>,
    /// Replace exclude patterns.
    #[arg(long, value_name = "GLOB")]
    exclude: Vec<String>,
    /// Add an exclude pattern.
    #[arg(long, value_name = "GLOB")]
    extend_exclude: Vec<String>,
    /// Apply exclusions even to explicitly named files.
    #[arg(long)]
    force_exclude: bool,
    /// Search even paths excluded by .gitignore.
    #[arg(long, visible_alias = "no-gitignore")]
    no_respect_gitignore: bool,
}

fn selector(raw: &str) -> std::result::Result<String, String> {
    let value = raw.trim();
    Code::validate_selector(value)?;
    Ok(value.to_owned())
}

#[derive(clap::Args)]
#[command(next_help_heading = "Rule selection")]
struct Selection {
    /// Select codes or prefixes, separated by commas [default: ALL].
    #[arg(long, value_delimiter = ',', value_parser = selector)]
    select: Vec<String>,
    /// Add codes or prefixes to the selection.
    #[arg(long, value_delimiter = ',', value_parser = selector)]
    extend_select: Vec<String>,
    /// Ignore codes or prefixes, separated by commas.
    #[arg(long, value_delimiter = ',', value_parser = selector)]
    ignore: Vec<String>,
    /// Ignore additional codes or prefixes.
    #[arg(long, value_delimiter = ',', value_parser = selector)]
    extend_ignore: Vec<String>,
    /// Show findings even if the Python source suppresses them.
    #[arg(long)]
    no_inline_ignores: bool,
}

/// An explicit code wins over a prefix. An ignore wins a tie.
fn specificity<'a>(code: Code, patterns: impl Iterator<Item = &'a String>) -> Option<usize> {
    patterns
        .filter(|s| code.matches(s))
        .map(|s| if s == "ALL" { 0 } else { s.len() })
        .max()
}

impl Selection {
    fn for_file<'a>(&'a self, project: &'a Settings, file: &Path) -> impl Fn(Code) -> bool + 'a {
        let selected = if self.select.is_empty() {
            project.select.as_deref()
        } else {
            Some(self.select.as_slice())
        };
        let ignored = if self.ignore.is_empty() {
            &project.ignore
        } else {
            &self.ignore
        };
        let per_file = project.per_file_ignores(file);
        move |code| {
            let enabled = specificity(
                code,
                selected
                    .into_iter()
                    .flatten()
                    .chain(&project.extend_select)
                    .chain(&self.extend_select),
            )
            .or_else(|| selected.is_none().then_some(0));
            let disabled = specificity(
                code,
                ignored
                    .iter()
                    .chain(&project.extend_ignore)
                    .chain(&self.extend_ignore),
            );
            enabled > disabled && !per_file.iter().any(|pat| code.matches(pat))
        }
    }
}

fn json_output(args: &Args, files: &[PathBuf], loader: &mut Loader) -> Result<bool> {
    if args.json || args.output_format.is_some() {
        return Ok(args.json || args.output_format == Some(Format::Json));
    }
    let Some(first) = files.first() else {
        return Ok(loader.for_path(discovery::root(&args.paths[0]))?.json);
    };
    let json = loader.for_path(first)?.json;
    for file in &files[1..] {
        let settings = loader.for_path(file)?;
        if settings.json != json {
            let source = settings.path.as_deref().unwrap_or(file);
            return Err(format!("{} and {} use different output formats. Choose --output-format text or --output-format json", first.display(), source.display()).into());
        }
    }
    Ok(json)
}

fn report_width() -> usize {
    let stdout = io::stdout();
    if stdout.is_terminal() {
        if let Some((width, _)) = terminal_size::terminal_size_of(stdout) {
            return usize::from(width.0);
        }
    }
    // Files and pipes must not depend on the caller's terminal or environment.
    120
}

fn run(mut args: Args, mut out: impl Write) -> Result<ExitCode> {
    if args.rules {
        for code in Code::split_rules() {
            writeln!(out, "{}  {}", code.name(), code.title())?;
        }
        return Ok(ExitCode::SUCCESS);
    }
    let mut loader =
        Loader::new(args.config.as_deref(), args.isolated)?.with_overrides(config::Overrides {
            include: std::mem::take(&mut args.files.include),
            extend_include: std::mem::take(&mut args.files.extend_include),
            exclude: std::mem::take(&mut args.files.exclude),
            extend_exclude: std::mem::take(&mut args.files.extend_exclude),
        })?;
    let files = discovery::discover(
        &args.paths,
        &mut loader,
        args.files.force_exclude,
        args.files.no_respect_gitignore,
    )?;
    if args.show_files {
        for file in files {
            writeln!(out, "{}", file.display())?;
        }
        return Ok(ExitCode::SUCCESS);
    }
    let json = json_output(&args, &files, &mut loader)?;
    if json && args.show_source {
        return Err(
            "--show-source requires text output. Use --output-format text and omit --json.".into(),
        );
    }
    let mut preview = args.show_source.then(|| SourcePreview::new(report_width()));
    let mut reports = vec![];
    let mut status = ExitCode::SUCCESS;
    for file in files {
        let project = loader.for_path(&file)?;
        let source =
            fs::read_to_string(&file).map_err(|err| format!("{}: {err}", file.display()))?;
        let findings = analyze_with_rules(
            &source,
            args.maximum_plans.unwrap_or(project.maximum_plans).get(),
            args.selection.for_file(project, &file),
            !args.selection.no_inline_ignores,
        )
        .map_err(|err| format!("{}: {err}", file.display()))?;
        if !findings.is_empty() {
            status = ExitCode::FAILURE;
        }
        if json {
            reports.push(serde_json::json!({"file":file,"findings":findings}));
        } else if !findings.is_empty() {
            let style = args.style.unwrap_or(project.style);
            if let Some(preview) = &mut preview {
                writeln!(out, "{}", preview.render(&file, &source, &findings, style))?;
            } else {
                writeln!(out, "{}\n{}", file.display(), render(&findings, style))?;
            }
        }
    }
    if json {
        serde_json::to_writer_pretty(&mut out, &reports)?;
        writeln!(out)?;
    }
    Ok(status)
}

fn main() -> ExitCode {
    match run(Args::parse(), io::stdout().lock()) {
        Ok(status) => status,
        Err(error) => {
            eprintln!("wanna-split: {error}");
            ExitCode::from(2)
        }
    }
}
