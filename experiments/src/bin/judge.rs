//! Independently compare each guided rewrite to the unaided rewrite.
use clap::Parser;
use serde_json::{Value, json};
use std::{
    collections::BTreeMap,
    fs,
    path::{Path, PathBuf},
};
use wanna_split_eval::{Result, request_model};

#[derive(Parser)]
struct Args {
    /// Directory produced by wanna-split-eval, after reviewing behavior.
    run: PathBuf,
    #[arg(long)]
    model: String,
    #[arg(long, default_value = "experiments/judge-v2.md")]
    rubric: PathBuf,
    /// Request a second independent verdict with A and B reversed.
    #[arg(long)]
    reverse: bool,
    #[arg(long)]
    dry_run: bool,
    #[arg(long, default_value = "judgments")]
    output_name: String,
}

fn vote(value: &Value, field: &str, guided_first: bool) -> Result<&'static str> {
    match value[field].as_str() {
        Some("tie") => Ok("tie"),
        Some(letter @ ("A" | "B")) if (letter == "A") == guided_first => Ok("guided"),
        Some("A" | "B") => Ok("unaided"),
        _ => Err(format!("invalid judge verdict for {field}").into()),
    }
}

#[derive(Default)]
struct Votes {
    overall: Vec<&'static str>,
    caller: Vec<&'static str>,
    implementation: Vec<&'static str>,
}

fn consensus(votes: &[&'static str]) -> &'static str {
    if votes.iter().all(|&vote| vote == votes[0]) {
        votes[0]
    } else {
        "disagreement"
    }
}

impl Votes {
    fn record(&mut self, result: &str, guided_first: bool, dimensions: bool) -> Result<Value> {
        let value: Value = serde_json::from_str(
            result
                .trim()
                .trim_start_matches("```json")
                .trim_end_matches("```")
                .trim(),
        )?;
        let overall = vote(&value, "winner", guided_first)?;
        let required: &[&str] = if dimensions {
            &["reason", "caller_reason", "implementation_reason", "risk"]
        } else {
            &["reason"]
        };
        for &field in required {
            if value[field].as_str().is_none_or(|s| s.trim().is_empty()) {
                return Err(format!("missing judge field {field}").into());
            }
        }
        if dimensions {
            let caller = vote(&value, "caller", guided_first)?;
            let implementation = vote(&value, "implementation", guided_first)?;
            self.caller.push(caller);
            self.implementation.push(implementation);
        }
        self.overall.push(overall);
        Ok(value)
    }

    fn summary(&self, id: &str, label: &str, base: &str) -> Value {
        let mut summary = json!({"id":id, "condition":label, "baseline":base, "votes":self.overall, "outcome":consensus(&self.overall)});
        if !self.caller.is_empty() {
            summary["caller_votes"] = json!(self.caller);
            summary["caller_outcome"] = json!(consensus(&self.caller));
            summary["implementation_votes"] = json!(self.implementation);
            summary["implementation_outcome"] = json!(consensus(&self.implementation));
        }
        summary
    }
}

fn pairs(run: &Path) -> Result<Vec<(String, String, String)>> {
    let mut groups: BTreeMap<String, Vec<(String, String)>> = BTreeMap::new();
    for entry in fs::read_dir(run.join("key"))? {
        let path = entry?.path();
        let Some(name) = path
            .file_name()
            .and_then(|s| s.to_str())
            .and_then(|s| s.strip_suffix(".json"))
        else {
            continue;
        };
        if name.contains('.') {
            continue;
        }
        let (trial, _) = name.split_once('-').ok_or("invalid trial")?;
        let key: Value = serde_json::from_slice(&fs::read(&path)?)?;
        let label = key["condition"].as_str().ok_or("missing condition")?;
        groups
            .entry(trial.into())
            .or_default()
            .push((name.into(), label.into()));
    }
    let mut pairs = vec![];
    for group in groups.values() {
        let mut baselines = group.iter().filter(|(_, label)| label == "unaided");
        let base = &baselines.next().ok_or("missing baseline")?.0;
        if baselines.next().is_some() {
            return Err("multiple baselines in one trial".into());
        }
        for (id, label) in group {
            if id != base {
                pairs.push((base.clone(), id.clone(), label.clone()));
            }
        }
    }
    Ok(pairs)
}

fn main() -> Result<()> {
    run(Args::parse(), request_model)
}

fn run(args: Args, judge: impl Fn(&str, &str) -> Result<Value>) -> Result<()> {
    let rubric = fs::read_to_string(&args.rubric)?;
    // Custom rubrics can opt into the same response format as the default.
    let dimensions = args.rubric.ends_with("judge-v2.md")
        || (rubric.contains("caller_reason") && rubric.contains("implementation_reason"));
    let source = fs::read_to_string(args.run.join("source.py"))?;
    let dir = args.run.join(args.output_name);
    fs::create_dir(&dir)?;
    fs::write(dir.join("rubric.md"), &rubric)?;
    let read = |id: &str| fs::read_to_string(args.run.join("review").join(format!("{id}.py")));
    let mut results = vec![];
    for (base, id, label) in pairs(&args.run)? {
        let original = read(&base)?;
        let guided = read(&id)?;
        let first = rand::random::<bool>();
        let mut verdicts = Votes::default();
        for pass in 0..=usize::from(args.reverse) {
            let guided_first = first ^ (pass == 1);
            let (a, b) = if guided_first {
                (&guided, &original)
            } else {
                (&original, &guided)
            };
            let prompt = format!("{rubric}\nOriginal\n{source}\nA\n{a}\nB\n{b}");
            let file = dir.join(format!("{id}-{pass}.json"));
            let mut record = json!({"prompt":prompt,"guided_first":guided_first,"model":args.model,"condition":label});
            fs::write(&file, serde_json::to_vec_pretty(&record)?)?;
            if args.dry_run {
                continue;
            }
            let response = judge(&args.model, &prompt)?;
            record["response"] = response;
            fs::write(&file, serde_json::to_vec_pretty(&record)?)?;
            let detail = verdicts.record(
                record["response"]["result"]
                    .as_str()
                    .ok_or("missing verdict")?,
                guided_first,
                dimensions,
            )?;
            println!(
                "{id} {label} {} {}",
                verdicts.overall[pass], detail["reason"]
            );
        }
        if !verdicts.overall.is_empty() {
            results.push(verdicts.summary(&id, &label, &base));
            fs::write(
                dir.join("results.json"),
                serde_json::to_vec_pretty(&results)?,
            )?;
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn position_does_not_change_the_winner() -> Result<()> {
        for (letter, first, second) in [
            ("A", "guided", "unaided"),
            ("B", "unaided", "guided"),
            ("tie", "tie", "tie"),
        ] {
            let response = json!({"winner":letter,"reason":"comparison","risk":"none"}).to_string();
            let mut votes = Votes::default();
            votes.record(&response, true, false)?;
            votes.record(&response, false, false)?;
            assert_eq!(votes.overall, [first, second]);
        }
        Ok(())
    }

    #[test]
    fn invalid_votes_never_count_as_ties() {
        for invalid in [
            "",
            "{}",
            "A",
            r#"{"winner":"C","reason":"clearer"}"#,
            r#"{"winner":"A"}"#,
            r#"{"winner":"tie","reason":" "}"#,
        ] {
            assert!(
                Votes::default().record(invalid, true, false).is_err(),
                "{invalid:?}"
            );
        }
    }

    fn review() -> Value {
        json!({
            "caller":"A",
            "implementation":"B",
            "winner":"A",
            "caller_reason":"A shows the minimum charge in the caller while B hides it.",
            "implementation_reason":"B names the weight rule that A embeds in arithmetic.",
            "reason":"Seeing the minimum makes the pricing policy easier to follow.",
            "risk":"none"
        })
    }

    #[test]
    fn incomplete_dimension_reports_do_not_count_as_votes() {
        for field in [
            "caller",
            "implementation",
            "winner",
            "caller_reason",
            "implementation_reason",
            "reason",
            "risk",
        ] {
            for bad in [Value::Null, json!("  "), json!(2)] {
                let mut response = review();
                response[field] = bad;
                let mut votes = Votes::default();
                assert!(
                    votes.record(&response.to_string(), true, true).is_err(),
                    "{field}"
                );
                assert!(
                    votes.overall.is_empty()
                        && votes.caller.is_empty()
                        && votes.implementation.is_empty()
                );
            }
        }
    }

    #[test]
    fn opposite_orders_can_agree_on_one_dimension_and_disagree_on_the_other() -> Result<()> {
        let mut votes = Votes::default();
        let mut response = review();
        votes.record(&response.to_string(), true, true)?;
        response["caller"] = json!("B");
        response["implementation"] = json!("tie");
        response["winner"] = json!("B");
        votes.record(&response.to_string(), false, true)?;
        let summary = votes.summary("1-2", "Review", "1-1");
        assert_eq!(summary["votes"], json!(["guided", "guided"]));
        assert_eq!(summary["outcome"], "guided");
        assert_eq!(summary["caller_votes"], json!(["guided", "guided"]));
        assert_eq!(summary["caller_outcome"], "guided");
        assert_eq!(summary["implementation_votes"], json!(["unaided", "tie"]));
        assert_eq!(summary["implementation_outcome"], "disagreement");
        Ok(())
    }

    #[test]
    fn default_rubric_requires_both_dimensions_but_legacy_rubric_does_not() -> Result<()> {
        let temp = tempfile::tempdir()?;
        let root = temp.path();
        fs::create_dir(root.join("key"))?;
        fs::create_dir(root.join("review"))?;
        key(root, "1-1", "unaided")?;
        key(root, "1-2", "Review")?;
        fs::write(root.join("source.py"), "input")?;
        fs::write(root.join("review/1-1.py"), "one")?;
        fs::write(root.join("review/1-2.py"), "two")?;
        let legacy =
            |_: &str, _: &str| Ok(json!({"result":r#"{"winner":"tie","reason":"same rule"}"#}));
        let options = |output: &str| {
            let mut args = Args::parse_from(["judge", "placeholder", "--model", "offline"]);
            args.rubric = Path::new(env!("CARGO_MANIFEST_DIR"))
                .parent()
                .unwrap()
                .join(args.rubric);
            args.run = root.to_owned();
            args.output_name = output.into();
            args
        };
        assert!(run(options("missing"), legacy).is_err());
        assert!(!root.join("missing/results.json").exists());
        run(options("current"), |_, _| {
            Ok(json!({"result":review().to_string()}))
        })?;
        let current: Value = serde_json::from_slice(&fs::read(root.join("current/results.json"))?)?;
        assert_eq!(current[0]["caller_outcome"], current[0]["outcome"]);
        assert_ne!(current[0]["implementation_outcome"], current[0]["outcome"]);
        let mut args = options("legacy");
        args.rubric.set_file_name("judge.md");
        run(args, legacy)?;
        let result: Value = serde_json::from_slice(&fs::read(root.join("legacy/results.json"))?)?;
        assert_eq!(result[0]["outcome"], "tie");
        assert!(result[0].get("caller_votes").is_none());
        Ok(())
    }

    fn key(root: &Path, id: &str, label: &str) -> Result<()> {
        fs::write(
            root.join("key").join(format!("{id}.json")),
            json!({"condition":label,"prompt":"private request"}).to_string(),
        )?;
        Ok(())
    }

    #[test]
    fn trials_never_share_baselines() -> Result<()> {
        let temp = tempfile::tempdir()?;
        let root = temp.path();
        fs::create_dir(root.join("key"))?;
        key(root, "1-2", "unaided")?;
        key(root, "1-1", "Review")?;
        key(root, "2-2", "Deep")?;
        assert!(pairs(root).is_err());
        key(root, "2-1", "unaided")?;
        fs::write(root.join("key/1-1.response.json"), "ignored")?;
        assert_eq!(
            pairs(root)?,
            vec![
                ("1-2".into(), "1-1".into(), "Review".into()),
                ("2-1".into(), "2-2".into(), "Deep".into())
            ]
        );
        key(root, "1-3", "unaided")?;
        assert!(pairs(root).is_err());
        Ok(())
    }

    #[test]
    fn judge_gets_only_the_disk_rubric_source_and_anonymous_candidates() -> Result<()> {
        let temp = tempfile::tempdir()?;
        let root = temp.path();
        fs::create_dir(root.join("key"))?;
        fs::create_dir(root.join("review"))?;
        key(root, "1-1", "unaided")?;
        key(root, "1-2", "Review")?;
        fs::write(root.join("source.py"), "input")?;
        fs::write(root.join("review/1-1.py"), "one")?;
        fs::write(root.join("review/1-2.py"), "two")?;
        let rubric = root.join("judge.md");
        fs::write(&rubric, "rubric from disk")?;
        let args = Args {
            run: root.to_owned(),
            model: "offline".into(),
            rubric,
            reverse: true,
            dry_run: false,
            output_name: "votes".into(),
        };
        run(args, |_, prompt| {
            assert!(matches!(
                prompt,
                "rubric from disk\nOriginal\ninput\nA\none\nB\ntwo"
                    | "rubric from disk\nOriginal\ninput\nA\ntwo\nB\none"
            ));
            // A grader that always chooses the first slot must give conflicting votes.
            Ok(json!({"result":r#"{"winner":"A","reason":"first","risk":"none"}"#}))
        })?;
        let result: Value = serde_json::from_slice(&fs::read(root.join("votes/results.json"))?)?;
        assert_eq!(result[0]["outcome"], "disagreement");
        let votes = result[0]["votes"].as_array().unwrap();
        assert_eq!(votes.len(), 2);
        assert!(votes.contains(&json!("guided")));
        assert!(votes.contains(&json!("unaided")));
        Ok(())
    }
}
