"""Diagnostic viewer time limit; numerical and graphics production code untouched."""
from pathlib import Path
import sys
r=Path(sys.argv[1])
def edit(file,old,new):
 p=r/file;s=p.read_text();assert s.count(old)==1,(file,old);p.write_text(s.replace(old,new))
edit('src/viewer/mod.rs','        let now = Instant::now();','''        if self.profile.as_ref().is_some_and(|p| p.expired()) { self.close(None); return; }
        let now = Instant::now();''')
edit('src/viewer/profile.rs','    pub(super) fn record(','    pub(super) fn expired(&self) -> bool { self.start.elapsed().as_secs() >= 45 }\n    pub(super) fn record(')
