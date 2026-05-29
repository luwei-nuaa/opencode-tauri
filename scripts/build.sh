#!/usr/bin/env bash
# Build script for OpenCode Tauri application
# Supports: macOS, Linux, Windows

set -euo pipefail

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
NC='\033[0m'

log_info()  { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn()  { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# Check dependencies
check_deps() {
  log_info "Checking dependencies..."

  # Check Rust
  if ! command -v rustc &> /dev/null; then
    log_error "Rust is not installed. Install from https://rustup.rs/"
    exit 1
  fi

  # Check Node.js
  if ! command -v node &> /dev/null; then
    log_error "Node.js is not installed. Install from https://nodejs.org/"
    exit 1
  fi

  # Check npm
  if ! command -v npm &> /dev/null; then
    log_error "npm is not installed."
    exit 1
  fi

  log_info "All dependencies satisfied."
}

# Install frontend dependencies
install_frontend() {
  log_info "Installing frontend dependencies..."
  npm install
  log_info "Frontend dependencies installed."
}

# Download OpenCode sidecar binary
download_sidecar() {
  local platform="$(uname -s | tr '[:upper:]' '[:lower:]')"
  local arch="$(uname -m)"

  case "$platform" in
    darwin) platform="macos" ;;
    linux)  platform="linux" ;;
    mingw*|msys*|cygwin*) platform="windows" ;;
  esac

  case "$arch" in
    x86_64|amd64) arch="x64" ;;
    arm64|aarch64) arch="arm64" ;;
  esac

  local sidecar_dir="src-tauri/binaries"
  local sidecar_name="opencode-${platform}-${arch}"

  mkdir -p "$sidecar_dir"

  if [ -f "$sidecar_dir/$sidecar_name" ]; then
    log_info "Sidecar binary already exists: $sidecar_name"
    return
  fi

  log_info "Downloading OpenCode sidecar binary for ${platform}-${arch}..."
  local download_url="https://github.com/anomalyco/opencode/releases/latest/download/opencode-${platform}-${arch}"

  if command -v curl &> /dev/null; then
    curl -L -o "$sidecar_dir/$sidecar_name" "$download_url"
  elif command -v wget &> /dev/null; then
    wget -O "$sidecar_dir/$sidecar_name" "$download_url"
  else
    log_error "Neither curl nor wget is available"
    exit 1
  fi

  chmod +x "$sidecar_dir/$sidecar_name"
  log_info "Sidecar binary downloaded: $sidecar_name"
}

# Development mode
dev() {
  log_info "Starting development mode..."
  npm run tauri dev
}

# Build for production
build() {
  local target="${1:-}"
  log_info "Building for production..."

  if [ -n "$target" ]; then
    npm run tauri build -- --target "$target"
  else
    npm run tauri build
  fi

  log_info "Build complete. Output in src-tauri/target/release/bundle/"
}

# Main
case "${1:-dev}" in
  check)
    check_deps
    ;;
  install)
    check_deps
    install_frontend
    download_sidecar
    ;;
  dev)
    check_deps
    install_frontend
    dev
    ;;
  build)
    check_deps
    install_frontend
    download_sidecar
    build "${2:-}"
    ;;
  sidecar)
    download_sidecar
    ;;
  *)
    echo "Usage: $0 {check|install|dev|build|sidecar}"
    echo ""
    echo "  check    - Check dependencies"
    echo "  install  - Install dependencies and download sidecar"
    echo "  dev      - Start development mode"
    echo "  build    - Build for production (optional: target triple)"
    echo "  sidecar  - Download sidecar binary only"
    exit 1
    ;;
esac
