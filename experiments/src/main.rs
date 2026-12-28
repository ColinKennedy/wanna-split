//! Compare independent Claude rewrites without editing or executing the source.
use clap::Parser;
use rand::seq::SliceRandom;
use serde_json::json;
use std::{error::Error, fs, path::PathBuf};
use wanna_split::splits::planner::{Style, analyze, render};
use wanna_split_eval::request_model;

type Result<T> = std::result::Result<T, Box<dyn Error>>;

#[derive(Parser)]
#[command(about = "Compare unaided Claude refactors with one or more guidance files")]
struct Options {
    /// Directory containing source.py
    #[arg(long, default_value = "experiments/cases/shipping")]
    case: PathBuf,
    /// Claude alias or full model ID
    #[arg(long)]
    model: String,
    /// Guidance file relative to the case directory. Repeat to compare more conditions.
    #[arg(long)]
    guidance: Vec<PathBuf>,
    /// Generate actual wanna-split findings with these presentation styles.
    #[arg(long, value_enum, value_delimiter = ',')]
    styles: Vec<Style>,
    /// Maximum number of mutually exclusive plans per function.
    #[arg(long, default_value = "1")]
    maximum_plans: std::num::NonZeroUsize,
    /// Fresh directory for anonymous candidates and a separate answer key
    #[arg(long)]
    out: PathBuf,
    #[arg(long, default_value = "1")]
    repeat: std::num::NonZeroUsize,
    /// Save prompts without calling Claude
    #[arg(long)]
    dry_run: bool,
}

fn prompt(source: &str, guidance: &str) -> String {
    let mut text = format!(
        "revise this function for readability\n\nReturn only the complete Python module without Markdown. Preserve behavior, evaluation order and public API. Assume existing globals are provided. Do not add imports.\n\n{source}"
    );
    if !guidance.is_empty() {
        text.push('\n');
        text.push_str(guidance);
    }
    text
}

fn module(result: &str) -> Result<String> {
    let text = result.trim();
    let body = if text.starts_with("```") {
        let (tag, rest) = text.split_once('\n').ok_or("missing module")?;
        if !matches!(tag.trim(), "```python" | "```py" | "```") {
            return Err("unexpected format".into());
        }
        rest.strip_suffix("```")
            .ok_or("unclosed code block")?
            .trim()
    } else {
        text
    };
    if body.is_empty() || body.contains("```") {
        return Err("expected one module".into());
    }
    Ok(format!("{body}\n"))
}

fn main() -> Result<()> {
    run(Options::parse())
}

fn run(options: Options) -> Result<()> {
    let source = fs::read_to_string(options.case.join("source.py"))?;
    let mut arms = vec![("unaided".to_owned(), prompt(&source, ""))];
    if !options.styles.is_empty() || options.guidance.is_empty() {
        let findings = analyze(&source, options.maximum_plans.get())?;
        let styles = if options.styles.is_empty() {
            vec![Style::Review]
        } else {
            options.styles
        };
        for style in styles {
            let guidance = render(&findings, style);
            if guidance.is_empty() {
                eprintln!("wanna-split abstained. Skipping {style:?}");
                continue;
            }
            arms.push((format!("{style:?}"), prompt(&source, &guidance)));
        }
    }
    for file in &options.guidance {
        let guidance = fs::read_to_string(options.case.join(file))?;
        arms.push((file.display().to_string(), prompt(&source, &guidance)));
    }
    fs::create_dir_all(options.out.parent().ok_or("invalid output directory")?)?;
    fs::create_dir(&options.out)?;
    let key = options.out.join("key");
    let review = options.out.join("review");
    fs::create_dir(&key)?;
    fs::create_dir(&review)?;
    fs::write(options.out.join("source.py"), &source)?;
    let mut failed = 0;
    for trial in 1..=options.repeat.get() {
        arms.shuffle(&mut rand::rng());
        for (index, (label, request)) in arms.iter().enumerate() {
            let id = format!("{trial}-{}", index + 1);
            let metadata =
                json!({"condition":label,"requested_model":options.model,"prompt":request});
            fs::write(
                key.join(format!("{id}.json")),
                serde_json::to_vec_pretty(&metadata)?,
            )?;
            if options.dry_run {
                continue;
            }
            eprintln!("Generating {id}");
            let result = request_model(&options.model, request).and_then(|response| {
                fs::write(
                    key.join(format!("{id}.response.json")),
                    serde_json::to_vec_pretty(&response)?,
                )?;
                module(response["result"].as_str().ok_or("missing response text")?)
            });
            match result {
                Ok(code) => fs::write(review.join(format!("{id}.py")), code)?,
                Err(error) => {
                    failed += 1;
                    eprintln!("{id}: {error}");
                    fs::write(key.join(format!("{id}.error.txt")), error.to_string())?;
                }
            }
        }
    }
    if failed > 0 {
        return Err(format!("{failed} failed generations").into());
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn only_guided_requests_include_the_actual_linter_report() -> Result<()> {
        let root = tempfile::tempdir()?;
        let out = root.path().join("experiment");
        let source = include_str!("../cases/shipping/source.py");
        fs::write(root.path().join("source.py"), source)?;
        run(Options {
            case: root.path().to_owned(),
            model: "offline".into(),
            guidance: vec![],
            styles: vec![Style::Ranges, Style::Deep],
            maximum_plans: 3.try_into()?,
            out: out.clone(),
            repeat: 1.try_into()?,
            dry_run: true,
        })?;
        let mut prompts = std::collections::BTreeMap::new();
        for key in fs::read_dir(out.join("key"))? {
            let record: serde_json::Value = serde_json::from_slice(&fs::read(key?.path())?)?;
            let condition = record["condition"].as_str().unwrap().to_owned();
            assert!(
                prompts
                    .insert(condition, record["prompt"].clone())
                    .is_none()
            );
        }
        let baseline = format!(
            "revise this function for readability\n\nReturn only the complete Python module without Markdown. Preserve behavior, evaluation order and public API. Assume existing globals are provided. Do not add imports.\n\n{source}"
        );
        assert_eq!(prompts.len(), 3);
        assert_eq!(prompts["unaided"], baseline);
        let findings = analyze(source, 3)?;
        assert!(findings.iter().any(|f| f.plans.len() > 1));
        for style in [Style::Ranges, Style::Deep] {
            let advice = render(&findings, style);
            assert!(!advice.is_empty());
            assert_eq!(
                prompts[&format!("{style:?}")],
                format!("{baseline}\n{advice}")
            );
        }
        assert_eq!(fs::read_dir(out.join("review"))?.count(), 0);
        Ok(())
    }

    #[test]
    fn accepts_one_module() {
        assert_eq!(module("x = 1").unwrap(), "x = 1\n");
        assert_eq!(module("```python\nx = 1\n```").unwrap(), "x = 1\n");
        for invalid in [
            "",
            "  ",
            "```python\nx = 1",
            "```rust\nx = 1\n```",
            "```python\n```",
            "```python\nx = 1\n```\n```python\nx = 2\n```",
        ] {
            assert!(module(invalid).is_err(), "{invalid:?}");
        }
    }
}
