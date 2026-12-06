// Correctness-only final accepted snapshot hash, disabled in all timing runs.
pub(crate) fn hash_current(observation: Option<&crate::application::Observation>) {
    static PATH: OnceLock<Option<std::ffi::OsString>> = OnceLock::new();
    static DONE: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
    if let Some(path) = PATH.get_or_init(|| std::env::var_os("MAELSTROM_DIAG_STATE_HASH")) {
        if let Some(s) = observation.and_then(|o| o.snapshot.as_ref()) {
            if s.completed_steps() == 650 && !DONE.swap(true, std::sync::atomic::Ordering::Relaxed)
            {
                use sha2::{Digest, Sha256};
                use std::io::Write;
                let mut h = Sha256::new();
                for p in s.particles() {
                    h.update(p.identity.to_le_bytes());
                    for v in [
                        p.position_m.x,
                        p.position_m.y,
                        p.position_m.z,
                        p.velocity_m_s.x,
                        p.velocity_m_s.y,
                        p.velocity_m_s.z,
                    ] {
                        h.update(v.to_bits().to_le_bytes());
                    }
                }
                let digest: String = h.finalize().iter().map(|b| format!("{b:02x}")).collect();
                let mut f = std::fs::File::create_new(path).unwrap();
                writeln!(f, "650,{digest}").unwrap();
            }
        }
    }
}
