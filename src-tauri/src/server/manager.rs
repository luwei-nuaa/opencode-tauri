use crate::server::port::{find_available_port, is_port_available};
use crate::server::watchdog::Watchdog;
use serde::{Deserialize, Serialize};
use std::path::PathBuf;
use std::process::Stdio;
use std::sync::Arc;
use tokio::io::{AsyncBufReadExt, BufReader};
use tokio::process::{Child, Command};
use tokio::sync::Mutex;

/// Server status enum
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
#[serde(rename_all = "lowercase")]
pub enum ServerStatus {
    Stopped,
    Starting,
    Running,
    Stopping,
    Failed(String),
}

/// Log entry from the server
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct LogEntry {
    pub timestamp: String,
    pub level: String,
    pub message: String,
}

/// Server configuration
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ServerConfig {
    /// Path to the OpenCode binary
    pub binary_path: PathBuf,
    /// Port to run the server on
    pub port: u16,
    /// Working directory (project path)
    pub working_dir: Option<PathBuf>,
    /// Additional environment variables
    pub env_vars: Vec<(String, String)>,
    /// Auto-restart on crash
    pub auto_restart: bool,
    /// Maximum restart attempts before giving up
    pub max_restart_attempts: u32,
}

impl Default for ServerConfig {
    fn default() -> Self {
        Self {
            binary_path: PathBuf::from("opencode"),
            port: 0, // 0 means auto-assign
            working_dir: None,
            env_vars: Vec::new(),
            auto_restart: true,
            max_restart_attempts: 5,
        }
    }
}

/// Core server manager - handles the lifecycle of the OpenCode server process
pub struct ServerManager {
    /// The child process, if running
    process: Option<Child>,
    /// Current status
    status: ServerStatus,
    /// Server configuration
    config: ServerConfig,
    /// Collected log entries
    logs: Vec<LogEntry>,
    /// Maximum log entries to keep
    max_logs: usize,
    /// Watchdog for crash recovery
    watchdog: Option<Watchdog>,
    /// Restart attempt counter
    restart_attempts: u32,
    /// The port the server is actually running on
    actual_port: u16,
}

impl ServerManager {
    pub fn new() -> Self {
        Self {
            process: None,
            status: ServerStatus::Stopped,
            config: ServerConfig::default(),
            logs: Vec::new(),
            max_logs: 1000,
            watchdog: None,
            restart_attempts: 0,
            actual_port: 0,
        }
    }

    /// Start the OpenCode server
    pub async fn start(&mut self, config: ServerConfig) -> Result<u16, String> {
        if self.status == ServerStatus::Running {
            return Err("Server is already running".to_string());
        }

        // Determine the port
        let port = if config.port == 0 {
            find_available_port(3000).await?
        } else {
            if !is_port_available(config.port).await {
                return Err(format!("Port {} is already in use", config.port));
            }
            config.port
        };

        self.config = config.clone();
        self.status = ServerStatus::Starting;
        self.restart_attempts = 0;

        // Build the command
        let mut cmd = Command::new(&config.binary_path);
        cmd.arg("serve")
            .arg("--port")
            .arg(port.to_string())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .kill_on_drop(true);

        // Set working directory
        if let Some(ref dir) = config.working_dir {
            cmd.current_dir(dir);
        }

        // Set environment variables
        for (key, value) in &config.env_vars {
            cmd.env(key, value);
        }

        // Spawn the process
        let mut child = cmd.spawn().map_err(|e| {
            self.status = ServerStatus::Failed(e.to_string());
            format!("Failed to start server: {}", e)
        })?;

        // Capture stdout
        if let Some(stdout) = child.stdout.take() {
            let reader = BufReader::new(stdout);
            tokio::spawn(async move {
                let mut lines = reader.lines();
                while let Ok(Some(line)) = lines.next_line().await {
                    tracing::info!("[opencode:stdout] {}", line);
                }
            });
        }

        // Capture stderr
        if let Some(stderr) = child.stderr.take() {
            let reader = BufReader::new(stderr);
            tokio::spawn(async move {
                let mut lines = reader.lines();
                while let Ok(Some(line)) = lines.next_line().await {
                    tracing::warn!("[opencode:stderr] {}", line);
                }
            });
        }

        self.process = Some(child);
        self.actual_port = port;

        // Wait briefly and check if the process is still running
        tokio::time::sleep(tokio::time::Duration::from_millis(500)).await;

        if let Some(ref mut process) = self.process {
            match process.try_wait() {
                Ok(Some(status)) => {
                    self.status = ServerStatus::Failed(format!(
                        "Server exited immediately with status: {}",
                        status
                    ));
                    self.process = None;
                    return Err(self.get_error_message());
                }
                Ok(None) => {
                    // Process is still running - good sign
                    self.status = ServerStatus::Running;
                }
                Err(e) => {
                    self.status = ServerStatus::Failed(e.to_string());
                    self.process = None;
                    return Err(self.get_error_message());
                }
            }
        }

        // Set up watchdog if auto_restart is enabled
        if config.auto_restart {
            self.watchdog = Some(Watchdog::new(config.max_restart_attempts));
        }

        self.add_log("INFO", &format!("Server started on port {}", port));
        Ok(port)
    }

    /// Stop the server gracefully
    pub async fn stop(&mut self) -> Result<(), String> {
        if self.status != ServerStatus::Running && self.status != ServerStatus::Starting {
            return Err("Server is not running".to_string());
        }

        self.status = ServerStatus::Stopping;
        self.watchdog = None;

        if let Some(ref mut process) = self.process {
            // Send SIGTERM (Unix) or CTRL_BREAK_EVENT (Windows)
            #[cfg(unix)]
            {
                use tokio::signal::unix::{signal, SignalKind};
                if let Ok(mut sigterm) = signal(SignalKind::terminate()) {
                    let _ = process.kill().await;
                } else {
                    let _ = process.kill().await;
                }
            }
            #[cfg(windows)]
            {
                let _ = process.kill().await;
            }

            // Wait for the process to exit with a timeout
            match tokio::time::timeout(
                tokio::time::Duration::from_secs(10),
                process.wait(),
            )
            .await
            {
                Ok(Ok(status)) => {
                    self.add_log("INFO", &format!("Server stopped with status: {}", status));
                }
                Ok(Err(e)) => {
                    self.add_log("ERROR", &format!("Error waiting for server to stop: {}", e));
                }
                Err(_) => {
                    // Timeout - force kill
                    self.add_log("WARN", "Server did not stop gracefully, force killing");
                    let _ = process.kill().await;
                }
            }
        }

        self.process = None;
        self.status = ServerStatus::Stopped;
        self.actual_port = 0;
        Ok(())
    }

    /// Restart the server
    pub async fn restart(&mut self) -> Result<u16, String> {
        let config = self.config.clone();
        self.stop().await?;
        tokio::time::sleep(tokio::time::Duration::from_millis(500)).await;
        self.start(config).await
    }

    /// Check if the server process is still running and handle crash recovery
    pub async fn health_check(&mut self) -> ServerStatus {
        if let Some(ref mut process) = self.process {
            match process.try_wait() {
                Ok(Some(status)) => {
                    // Process has exited
                    let was_running = self.status == ServerStatus::Running;
                    self.process = None;

                    if was_running && self.config.auto_restart {
                        // Attempt crash recovery
                        if let Some(ref mut watchdog) = self.watchdog {
                            if watchdog.can_retry() {
                                watchdog.increment_attempts();
                                self.restart_attempts += 1;
                                self.add_log(
                                    "WARN",
                                    &format!(
                                        "Server crashed (status: {}). Auto-restart attempt {}/{}",
                                        status, self.restart_attempts, self.config.max_restart_attempts
                                    ),
                                );

                                // Attempt restart
                                let config = self.config.clone();
                                match self.start(config).await {
                                    Ok(port) => {
                                        self.add_log("INFO", &format!(
                                            "Server auto-restarted on port {}", port
                                        ));
                                        return self.status.clone();
                                    }
                                    Err(e) => {
                                        self.add_log("ERROR", &format!("Auto-restart failed: {}", e));
                                    }
                                }
                            } else {
                                self.add_log("ERROR", "Max restart attempts reached. Giving up.");
                            }
                        }
                    }

                    self.status = ServerStatus::Failed(format!("Server exited: {}", status));
                }
                Ok(None) => {
                    // Still running
                    if self.status == ServerStatus::Starting {
                        self.status = ServerStatus::Running;
                    }
                }
                Err(_) => {
                    self.status = ServerStatus::Failed("Cannot check process status".to_string());
                }
            }
        }
        self.status.clone()
    }

    /// Get the current server status
    pub fn status(&self) -> &ServerStatus {
        &self.status
    }

    /// Get the port the server is running on
    pub fn port(&self) -> u16 {
        self.actual_port
    }

    /// Get the server logs
    pub fn logs(&self) -> &[LogEntry] {
        &self.logs
    }

    /// Add a log entry
    fn add_log(&mut self, level: &str, message: &str) {
        let entry = LogEntry {
            timestamp: chrono::Utc::now().to_rfc3339(),
            level: level.to_string(),
            message: message.to_string(),
        };
        self.logs.push(entry);
        if self.logs.len() > self.max_logs {
            self.logs.remove(0);
        }
    }

    fn get_error_message(&self) -> String {
        match &self.status {
            ServerStatus::Failed(msg) => msg.clone(),
            _ => "Unknown error".to_string(),
        }
    }
}
