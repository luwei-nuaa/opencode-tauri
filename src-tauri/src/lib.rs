mod commands;
mod server;
mod native;

use server::ServerManager;
use std::sync::Arc;
use tauri::Manager;
use tokio::sync::Mutex;

pub struct AppState {
    pub server_manager: Arc<Mutex<ServerManager>>,
    pub recent_projects: Arc<Mutex<Vec<RecentProject>>>,
}

#[derive(Debug, Clone, serde::Serialize, serde::Deserialize)]
pub struct RecentProject {
    pub id: String,
    pub name: String,
    pub path: String,
    pub last_opened: String,
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_fs::init())
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_notification::init())
        .plugin(tauri_plugin_global_shortcut::Builder::new().build())
        .plugin(tauri_plugin_deep_link::init())
        .plugin(tauri_plugin_shell::init())
        .plugin(tauri_plugin_process::init())
        .plugin(tauri_plugin_updater::Builder::new().build())
        .manage(AppState {
            server_manager: Arc::new(Mutex::new(ServerManager::new())),
            recent_projects: Arc::new(Mutex::new(Vec::new())),
        })
        .setup(|app| {
            // Initialize deep link handler
            #[cfg(desktop)]
            {
                use tauri_plugin_deep_link::DeepLinkExt;
                let _ = app.deep_link().register("opencode");
            }

            // Register global shortcuts
            #[cfg(desktop)]
            {
                use tauri_plugin_global_shortcut::GlobalShortcutExt;
                let shortcut = app.global_shortcut().unwrap();

                // Cmd/Ctrl + Shift + O: Show/Hide window
                shortcut.on_shortcut("Super+Shift+O", |app, _shortcut, event| {
                    if event.state == tauri_plugin_global_shortcut::ShortcutState::Pressed {
                        if let Some(window) = app.get_webview_window("main") {
                            if window.is_visible().unwrap_or(false) {
                                let _ = window.hide();
                            } else {
                                let _ = window.show();
                                let _ = window.set_focus();
                            }
                        }
                    }
                }).unwrap();

                // Cmd/Ctrl + Shift + N: New session
                shortcut.on_shortcut("Super+Shift+N", |app, _shortcut, event| {
                    if event.state == tauri_plugin_global_shortcut::ShortcutState::Pressed {
                        if let Some(window) = app.get_webview_window("main") {
                            let _ = window.show();
                            let _ = window.set_focus();
                            let _ = window.emit("shortcut:new-session", ());
                        }
                    }
                }).unwrap();
            }

            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            commands::start_server,
            commands::stop_server,
            commands::restart_server,
            commands::get_server_status,
            commands::get_server_logs,
            commands::open_project_directory,
            commands::get_recent_projects,
            commands::add_recent_project,
            commands::remove_recent_project,
            commands::export_session,
            commands::get_system_info,
            commands::check_port_available,
            commands::find_available_port,
        ])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
