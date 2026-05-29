use std::net::TcpListener;

/// Check if a port is available for binding
pub async fn is_port_available(port: u16) -> bool {
    TcpListener::bind(("127.0.0.1", port)).is_ok()
}

/// Find an available port starting from the given base port
pub async fn find_available_port(base_port: u16) -> Result<u16, String> {
    for port in base_port..base_port + 100 {
        if is_port_available(port).await {
            return Ok(port);
        }
    }
    // Fallback to OS-assigned port
    if let Ok(listener) = TcpListener::bind(("127.0.0.1", 0)) {
        if let Ok(addr) = listener.local_addr() {
            return Ok(addr.port());
        }
    }
    Err("No available port found".to_string())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[tokio::test]
    async fn test_find_available_port() {
        let port = find_available_port(3000).await.unwrap();
        assert!(port >= 3000);
    }

    #[tokio::test]
    async fn test_is_port_available() {
        // Port 0 is never directly available, but high ports usually are
        let result = is_port_available(59999).await;
        assert!(result);
    }
}
