/// Notification utilities for system-level notifications
use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct NotificationPayload {
    pub title: String,
    pub body: String,
    pub session_id: Option<String>,
    pub action: Option<String>,
}

/// Build a notification for when an agent completes a long-running task
pub fn build_task_completion_notification(
    session_id: &str,
    task_description: &str,
    duration_secs: u64,
) -> NotificationPayload {
    let duration_str = if duration_secs >= 60 {
        format!("{}m {}s", duration_secs / 60, duration_secs % 60)
    } else {
        format!("{}s", duration_secs)
    };

    NotificationPayload {
        title: "OpenCode - Task Completed".to_string(),
        body: format!("Agent task completed ({}): {}", duration_str, task_description),
        session_id: Some(session_id.to_string()),
        action: Some("focus-session".to_string()),
    }
}

/// Build a notification for when the server crashes and auto-recovers
pub fn build_crash_recovery_notification(port: u16) -> NotificationPayload {
    NotificationPayload {
        title: "OpenCode - Server Recovered".to_string(),
        body: format!("The server crashed and has been auto-restarted on port {}", port),
        session_id: None,
        action: Some("check-logs".to_string()),
    }
}
