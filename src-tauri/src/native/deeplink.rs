/// Deep link handling for opencode:// protocol
use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DeepLinkAction {
    pub action: String,
    pub params: serde_json::Value,
}

/// Parse a deep link URL into an action
/// Supported schemes:
///   opencode://session/{session_id}  - Open a specific session
///   opencode://new?mode={build|plan|general} - Create a new session
///   opencode://settings - Open settings
pub fn parse_deep_link(url: &str) -> Result<DeepLinkAction, String> {
    let url = url.strip_prefix("opencode://").ok_or("Invalid deep link scheme")?;

    let parts: Vec<&str> = url.splitn(2, '?').collect();
    let path = parts[0];
    let query = parts.get(1).unwrap_or(&"");

    match path {
        "session" | p if p.starts_with("session/") => {
            let session_id = path.strip_prefix("session/").unwrap_or("");
            Ok(DeepLinkAction {
                action: "open-session".to_string(),
                params: serde_json::json!({ "session_id": session_id }),
            })
        }
        "new" => {
            let mode = parse_query_param(query, "mode").unwrap_or("general".to_string());
            Ok(DeepLinkAction {
                action: "new-session".to_string(),
                params: serde_json::json!({ "mode": mode }),
            })
        }
        "settings" => Ok(DeepLinkAction {
            action: "open-settings".to_string(),
            params: serde_json::json!({}),
        }),
        _ => Err(format!("Unknown deep link path: {}", path)),
    }
}

fn parse_query_param(query: &str, key: &str) -> Option<String> {
    query.split('&').find_map(|pair| {
        let mut kv = pair.splitn(2, '=');
        let k = kv.next()?;
        let v = kv.next()?;
        if k == key {
            Some(urlencoding::decode(v).ok()?.to_string())
        } else {
            None
        }
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_parse_session_deep_link() {
        let action = parse_deep_link("opencode://session/abc-123").unwrap();
        assert_eq!(action.action, "open-session");
        assert_eq!(action.params["session_id"], "abc-123");
    }

    #[test]
    fn test_parse_new_session_deep_link() {
        let action = parse_deep_link("opencode://new?mode=build").unwrap();
        assert_eq!(action.action, "new-session");
        assert_eq!(action.params["mode"], "build");
    }

    #[test]
    fn test_parse_settings_deep_link() {
        let action = parse_deep_link("opencode://settings").unwrap();
        assert_eq!(action.action, "open-settings");
    }
}
