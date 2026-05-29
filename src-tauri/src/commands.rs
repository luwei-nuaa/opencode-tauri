use crate::native::filesystem::{build_file_tree, validate_project_path};
use crate::native::dialogs::{ExportOptions, build_session_export};
use crate::server::manager::{ServerConfig, ServerStatus};
use crate::AppState;
use serde::{Deserialize, Serialize};
use tauri::State;

#[derive(Debug, Serialize)]
pub struct ServerStatusResponse {
    pub status: String,
    pub port: u16,
    pub message: Option<String>,
}

/// Start the OpenCode server
#[tauri::command]
pub async fn start_server(
    state: State<'_, AppState>,
    config: Option<ServerConfig>,
) -> Result<u16, String> {
    let config = config.unwrap_or_default();
    let mut manager = state.server_manager.lock().await;
    manager.start(config).await
}

/// Stop the OpenCode server
#[tauri::command]
pub async fn stop_server(state: State<'_, AppState>) -> Result<(), String> {
    let mut manager = state.server_manager.lock().await;
    manager.stop().await
}

/// Restart the OpenCode server
#[tauri::command]
pub async fn restart_server(state: State<'_, AppState>) -> Result<u16, String> {
    let mut manager = state.server_manager.lock().await;
    manager.restart().await
}

/// Get the current server status
#[tauri::command]
pub async fn get_server_status(state: State<'_, AppState>) -> Result<ServerStatusResponse, String> {
    let mut manager = state.server_manager.lock().await;
    manager.health_check().await;

    let (status_str, message) = match manager.status() {
        ServerStatus::Stopped => ("stopped".to_string(), None),
        ServerStatus::Starting => ("starting".to_string(), None),
        ServerStatus::Running => ("running".to_string(), None),
        ServerStatus::Stopping => ("stopping".to_string(), None),
        ServerStatus::Failed(msg) => ("failed".to_string(), Some(msg.clone())),
    };

    Ok(ServerStatusResponse {
        status: status_str,
        port: manager.port(),
        message,
    })
}

/// Get server logs
#[tauri::command]
pub async fn get_server_logs(state: State<'_, AppState>) -> Result<Vec<crate::server::manager::LogEntry>, String> {
    let manager = state.server_manager.lock().await;
    Ok(manager.logs().to_vec())
}

/// Open a project directory and return the file tree
#[tauri::command]
pub async fn open_project_directory(
    path: String,
    depth: Option<usize>,
) -> Result<crate::native::filesystem::FileEntry, String> {
    let project_info = validate_project_path(&path)?;
    let depth = depth.unwrap_or(2);
    let children = build_file_tree(&path, depth)?;

    Ok(crate::native::filesystem::FileEntry {
        name: project_info.name,
        path: project_info.path,
        is_dir: true,
        children: Some(children),
        size: None,
        modified: None,
    })
}

/// Get recently opened projects
#[tauri::command]
pub async fn get_recent_projects(
    state: State<'_, AppState>,
) -> Result<Vec<crate::RecentProject>, String> {
    let projects = state.recent_projects.lock().await;
    Ok(projects.clone())
}

/// Add a project to recent projects list
#[tauri::command]
pub async fn add_recent_project(
    state: State<'_, AppState>,
    name: String,
    path: String,
) -> Result<(), String> {
    let mut projects = state.recent_projects.lock().await;

    // Remove duplicate if exists
    projects.retain(|p| p.path != path);

    // Add to front
    projects.insert(0, crate::RecentProject {
        id: uuid::Uuid::new_v4().to_string(),
        name,
        path,
        last_opened: chrono::Utc::now().to_rfc3339(),
    });

    // Keep only last 20 projects
    projects.truncate(20);

    Ok(())
}

/// Remove a project from recent projects
#[tauri::command]
pub async fn remove_recent_project(
    state: State<'_, AppState>,
    id: String,
) -> Result<(), String> {
    let mut projects = state.recent_projects.lock().await;
    projects.retain(|p| p.id != id);
    Ok(())
}

/// Export a session to a file
#[tauri::command]
pub async fn export_session(
    session_id: String,
    messages: Vec<serde_json::Value>,
    options: Option<ExportOptions>,
) -> Result<String, String> {
    let options = options.unwrap_or_default();
    Ok(build_session_export(&session_id, &messages, &options))
}

/// Get system information
#[tauri::command]
pub async fn get_system_info() -> Result<serde_json::Value, String> {
    Ok(serde_json::json!({
        "os": std::env::consts::OS,
        "arch": std::env::consts::ARCH,
        "hostname": hostname::get().map(|h| h.to_string_lossy().to_string()).unwrap_or_default(),
    }))
}

/// Check if a specific port is available
#[tauri::command]
pub async fn check_port_available(port: u16) -> Result<bool, String> {
    Ok(crate::server::port::is_port_available(port).await)
}

/// Find an available port
#[tauri::command]
pub async fn find_available_port(base_port: u16) -> Result<u16, String> {
    crate::server::port::find_available_port(base_port).await
}
