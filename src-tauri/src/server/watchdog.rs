/// Watchdog - monitors the server process and handles crash recovery
pub struct Watchdog {
    max_attempts: u32,
    current_attempts: u32,
    backoff_base_ms: u64,
}

impl Watchdog {
    pub fn new(max_attempts: u32) -> Self {
        Self {
            max_attempts,
            current_attempts: 0,
            backoff_base_ms: 1000,
        }
    }

    /// Check if we can still retry
    pub fn can_retry(&self) -> bool {
        self.current_attempts < self.max_attempts
    }

    /// Increment the attempt counter
    pub fn increment_attempts(&mut self) {
        self.current_attempts += 1;
    }

    /// Get the current backoff duration in milliseconds
    /// Uses exponential backoff: base * 2^attempt
    pub fn backoff_duration_ms(&self) -> u64 {
        self.backoff_base_ms * 2u64.pow(self.current_attempts)
    }

    /// Reset the attempt counter (called after successful health check)
    pub fn reset(&mut self) {
        self.current_attempts = 0;
    }

    /// Get current attempt count
    pub fn attempts(&self) -> u32 {
        self.current_attempts
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_watchdog_can_retry() {
        let mut watchdog = Watchdog::new(3);
        assert!(watchdog.can_retry());
        watchdog.increment_attempts();
        assert!(watchdog.can_retry());
        watchdog.increment_attempts();
        assert!(watchdog.can_retry());
        watchdog.increment_attempts();
        assert!(!watchdog.can_retry());
    }

    #[test]
    fn test_watchdog_backoff() {
        let watchdog = Watchdog::new(5);
        assert_eq!(watchdog.backoff_duration_ms(), 1000);
    }

    #[test]
    fn test_watchdog_reset() {
        let mut watchdog = Watchdog::new(3);
        watchdog.increment_attempts();
        watchdog.increment_attempts();
        assert_eq!(watchdog.attempts(), 2);
        watchdog.reset();
        assert_eq!(watchdog.attempts(), 0);
    }
}
