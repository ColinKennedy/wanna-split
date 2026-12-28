//! Print private helper recommendations for Python source files.
use clap::Parser;
use read_that_back::splits::planner::{analyze, render, Style};
use std::{fs, num::NonZeroUsize, path::PathBuf};

#[derive(Parser)]
#[command(version)]
struct Args {
    #[arg(required = true)]
    files: Vec<PathBuf>,
    #[arg(long, default_value = "1")]
    maximum_plans: NonZeroUsize,
    #[arg(long, value_enum, default_value = "review")]
    style: Style,
    #[arg(long)]
    json: bool,
}
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let args = Args::parse();
    let mut reports = vec![];
    for file in args.files {
        let findings = analyze(&fs::read_to_string(&file)?, args.maximum_plans.get())?;
        if args.json {
            reports.push(serde_json::json!({"file":file,"findings":findings}));
        } else if !findings.is_empty() {
            println!("{}\n{}", file.display(), render(&findings, args.style));
        }
    }
    if args.json {
        println!("{}", serde_json::to_string_pretty(&reports)?);
    }
    Ok(())
}
