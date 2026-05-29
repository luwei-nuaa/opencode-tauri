/// Global shortcut definitions and utilities
/// Shortcuts are registered in lib.rs setup, this module provides helpers

/// Default shortcut definitions
pub struct ShortcutDefinitions;

impl ShortcutDefinitions {
    /// Show/Hide the main window
    pub const TOGGLE_WINDOW: &'static str = "Super+Shift+O";
    /// Create a new session
    pub const NEW_SESSION: &'static str = "Super+Shift+N";
    /// Focus the input box
    pub const FOCUS_INPUT: &'static str = "Super+Shift+I";
    /// Toggle sidebar
    pub const TOGGLE_SIDEBAR: &'static str = "Super+B";
}

/// Shortcut event types emitted to the frontend
#[derive(Debug, Clone, serde::Serialize)]
#[serde(tag = "type", content = "data")]
pub enum ShortcutEvent {
    ToggleWindow,
    NewSession,
    FocusInput,
    ToggleSidebar,
}

impl ShortcutEvent {
    pub fn event_name(&self) -> &'static str {
        match self {
            ShortcutEvent::ToggleWindow => "shortcut:toggle-window",
            ShortcutEvent::NewSession => "shortcut:new-session",
            ShortcutEvent::FocusInput => "shortcut:focus-input",
            ShortcutEvent::ToggleSidebar => "shortcut:toggle-sidebar",
        }
    }
}
