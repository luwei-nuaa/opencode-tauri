/// Native dialog utilities
use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ExportOptions {
    pub format: ExportFormat,
    pub include_metadata: bool,
    pub include_tool_calls: bool,
    pub include_file_diffs: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum ExportFormat {
    Markdown,
    Json,
    Html,
}

impl Default for ExportOptions {
    fn default() -> Self {
        Self {
            format: ExportFormat::Markdown,
            include_metadata: true,
            include_tool_calls: true,
            include_file_diffs: true,
        }
    }
}

/// Build the content for session export
pub fn build_session_export(
    session_id: &str,
    messages: &[serde_json::Value],
    options: &ExportOptions,
) -> String {
    match options.format {
        ExportFormat::Markdown => build_markdown_export(session_id, messages, options),
        ExportFormat::Json => build_json_export(session_id, messages, options),
        ExportFormat::Html => build_html_export(session_id, messages, options),
    }
}

fn build_markdown_export(
    session_id: &str,
    messages: &[serde_json::Value],
    options: &ExportOptions,
) -> String {
    let mut output = String::new();
    output.push_str(&format!("# OpenCode Session Export\n\n"));
    if options.include_metadata {
        output.push_str(&format!("Session ID: {}\n", session_id));
        output.push_str(&format!("Exported: {}\n\n", chrono::Utc::now().to_rfc3339()));
    }

    for msg in messages {
        let role = msg.get("role").and_then(|r| r.as_str()).unwrap_or("unknown");
        let content = msg.get("content").and_then(|c| c.as_str()).unwrap_or("");

        output.push_str(&format!("## {}\n\n{}\n\n", role_to_heading(role), content));

        if options.include_tool_calls {
            if let Some(tools) = msg.get("tool_calls") {
                if let Some(tools_arr) = tools.as_array() {
                    for tool in tools_arr {
                        let name = tool.get("name").and_then(|n| n.as_str()).unwrap_or("unknown");
                        output.push_str(&format!("**Tool:** `{}`\n\n", name));
                    }
                }
            }
        }
    }

    output
}

fn build_json_export(
    session_id: &str,
    messages: &[serde_json::Value],
    _options: &ExportOptions,
) -> String {
    let export = serde_json::json!({
        "session_id": session_id,
        "exported_at": chrono::Utc::now().to_rfc3339(),
        "messages": messages,
    });
    serde_json::to_string_pretty(&export).unwrap_or_else(|_| "{}".to_string())
}

fn build_html_export(
    session_id: &str,
    messages: &[serde_json::Value],
    options: &ExportOptions,
) -> String {
    let mut body = String::new();
    for msg in messages {
        let role = msg.get("role").and_then(|r| r.as_str()).unwrap_or("unknown");
        let content = msg.get("content").and_then(|c| c.as_str()).unwrap_or("");
        body.push_str(&format!(
            r#"<div class="message {}"><div class="role">{}</div><div class="content">{}</div></div>"#,
            role, role, content
        ));
    }

    format!(
        r#"<!DOCTYPE html><html><head><meta charset="utf-8"><title>OpenCode Session {}</title>
<style>
body {{ font-family: system-ui; max-width: 800px; margin: 0 auto; padding: 20px; }}
.message {{ margin: 16px 0; padding: 12px; border-radius: 8px; }}
.user {{ background: #e3f2fd; }}
.assistant {{ background: #f5f5f5; }}
.role {{ font-weight: bold; margin-bottom: 8px; }}
.content {{ white-space: pre-wrap; }}
</style></head><body><h1>OpenCode Session Export</h1>{}</body></html>"#,
        session_id, body
    )
}

fn role_to_heading(role: &str) -> &'static str {
    match role {
        "user" => "User",
        "assistant" => "Assistant",
        "system" => "System",
        _ => role,
    }
}
