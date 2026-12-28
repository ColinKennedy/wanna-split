use serde_json::Value;
use std::{
    io::Write,
    process::{Command, Stdio},
};
pub type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;
pub fn request_model(model: &str, request: &str) -> Result<Value> {
    let dir = tempfile::tempdir()?;
    let mut child = Command::new("claude")
        .args([
            "-p",
            "--model",
            model,
            "--output-format",
            "json",
            "--no-session-persistence",
            "--safe-mode",
            "--strict-mcp-config",
            "--tools",
            "",
            "--disable-slash-commands",
        ])
        .current_dir(dir.path())
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .spawn()?;
    child.stdin.take().unwrap().write_all(request.as_bytes())?;
    let output = child.wait_with_output()?;
    let response: Value = serde_json::from_slice(&output.stdout)?;
    if !output.status.success() || response["is_error"] == true {
        return Err(format!("Claude failed: {}", response["result"]).into());
    }
    Ok(response)
}
