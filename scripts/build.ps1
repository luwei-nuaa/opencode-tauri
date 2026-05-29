# PowerShell build script for Windows
param(
    [Parameter(Position=0)]
    [ValidateSet("check", "install", "dev", "build", "sidecar")]
    [string]$Action = "dev"
)

function Write-Info($msg) { Write-Host "[INFO] $msg" -ForegroundColor Green }
function Write-Warn($msg) { Write-Host "[WARN] $msg" -ForegroundColor Yellow }
function Write-Err($msg)  { Write-Host "[ERROR] $msg" -ForegroundColor Red }

function Check-Dependencies {
    Write-Info "Checking dependencies..."

    if (-not (Get-Command rustc -ErrorAction SilentlyContinue)) {
        Write-Err "Rust is not installed. Install from https://rustup.rs/"
        exit 1
    }

    if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
        Write-Err "Node.js is not installed. Install from https://nodejs.org/"
        exit 1
    }

    if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
        Write-Err "npm is not installed."
        exit 1
    }

    Write-Info "All dependencies satisfied."
}

function Install-Frontend {
    Write-Info "Installing frontend dependencies..."
    npm install
    Write-Info "Frontend dependencies installed."
}

function Download-Sidecar {
    $arch = if ([Environment]::Is64BitOperatingSystem) { "x64" } else { "x86" }
    $sidecarDir = "src-tauri\binaries"
    $sidecarName = "opencode-windows-$arch.exe"

    New-Item -ItemType Directory -Force -Path $sidecarDir | Out-Null

    if (Test-Path "$sidecarDir\$sidecarName") {
        Write-Info "Sidecar binary already exists: $sidecarName"
        return
    }

    Write-Info "Downloading OpenCode sidecar binary for windows-$arch..."
    $downloadUrl = "https://github.com/anomalyco/opencode/releases/latest/download/opencode-windows-$arch.exe"
    Invoke-WebRequest -Uri $downloadUrl -OutFile "$sidecarDir\$sidecarName"
    Write-Info "Sidecar binary downloaded: $sidecarName"
}

switch ($Action) {
    "check"   { Check-Dependencies }
    "install" { Check-Dependencies; Install-Frontend; Download-Sidecar }
    "dev"     { Check-Dependencies; Install-Frontend; npm run tauri dev }
    "build"   { Check-Dependencies; Install-Frontend; Download-Sidecar; npm run tauri build }
    "sidecar" { Download-Sidecar }
}
