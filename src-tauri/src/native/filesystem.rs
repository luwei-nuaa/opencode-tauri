use serde::{Deserialize, Serialize};
use std::path::PathBuf;

/// File entry in the project tree
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FileEntry {
    pub name: String,
    pub path: String,
    pub is_dir: bool,
    pub children: Option<Vec<FileEntry>>,
    pub size: Option<u64>,
    pub modified: Option<String>,
}

/// Read a directory and return its entries
pub fn read_directory(path: &str) -> Result<Vec<FileEntry>, String> {
    let dir = PathBuf::from(path);
    if !dir.exists() {
        return Err(format!("Directory does not exist: {}", path));
    }
    if !dir.is_dir() {
        return Err(format!("Path is not a directory: {}", path));
    }

    let mut entries = Vec::new();
    let read_dir = std::fs::read_dir(&dir).map_err(|e| format!("Failed to read directory: {}", e))?;

    for entry in read_dir {
        let entry = entry.map_err(|e| format!("Failed to read entry: {}", e))?;
        let metadata = entry.metadata().map_err(|e| format!("Failed to read metadata: {}", e))?;
        let name = entry.file_name().to_string_lossy().to_string();

        // Skip hidden files and directories
        if name.starts_with('.') {
            continue;
        }

        let path_str = entry.path().to_string_lossy().to_string();
        let modified = metadata.modified().ok().map(|t| {
            let datetime: chrono::DateTime<chrono::Local> = t.into();
            datetime.to_rfc3339()
        });

        entries.push(FileEntry {
            name,
            path: path_str,
            is_dir: metadata.is_dir(),
            children: None,
            size: if metadata.is_file() { Some(metadata.len()) } else { None },
            modified,
        });
    }

    // Sort: directories first, then files, alphabetically
    entries.sort_by(|a, b| {
        match (a.is_dir, b.is_dir) {
            (true, false) => std::cmp::Ordering::Less,
            (false, true) => std::cmp::Ordering::Greater,
            _ => a.name.to_lowercase().cmp(&b.name.to_lowercase()),
        }
    });

    Ok(entries)
}

/// Build a recursive file tree
pub fn build_file_tree(path: &str, max_depth: usize) -> Result<Vec<FileEntry>, String> {
    let mut entries = read_directory(path)?;

    if max_depth > 0 {
        for entry in &mut entries {
            if entry.is_dir {
                entry.children = Some(build_file_tree(&entry.path, max_depth - 1)?);
            }
        }
    }

    Ok(entries)
}

/// Validate that a path is a valid project directory
pub fn validate_project_path(path: &str) -> Result<ProjectInfo, String> {
    let dir = PathBuf::from(path);
    if !dir.exists() || !dir.is_dir() {
        return Err("Invalid project path".to_string());
    }

    let name = dir.file_name()
        .map(|n| n.to_string_lossy().to_string())
        .unwrap_or_else(|| "Unknown".to_string());

    // Check for common project indicators
    let has_git = dir.join(".git").exists();
    let has_package_json = dir.join("package.json").exists();
    let has_cargo_toml = dir.join("Cargo.toml").exists();
    let has_pyproject = dir.join("pyproject.toml").exists() || dir.join("requirements.txt").exists();

    Ok(ProjectInfo {
        name,
        path: path.to_string(),
        has_git,
        project_type: detect_project_type(has_package_json, has_cargo_toml, has_pyproject),
    })
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ProjectInfo {
    pub name: String,
    pub path: String,
    pub has_git: bool,
    pub project_type: String,
}

fn detect_project_type(has_package_json: bool, has_cargo_toml: bool, has_pyproject: bool) -> String {
    if has_package_json {
        "Node.js/TypeScript".to_string()
    } else if has_cargo_toml {
        "Rust".to_string()
    } else if has_pyproject {
        "Python".to_string()
    } else {
        "Unknown".to_string()
    }
}
