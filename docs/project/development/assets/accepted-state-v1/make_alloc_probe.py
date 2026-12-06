from pathlib import Path
import sys
p=Path(sys.argv[1])/'examples/compact_grid_step_bench.rs'
s=p.read_text();start=s.index('fn main()');s=s[:start]+Path(__file__).with_name('acceptance_allocator.rs').read_text()+'\n'+s[start:]
s=s.replace('        let (outcome, measurement) =','''        EVENTS.store(0, Relaxed);
        PEAK.store(LIVE.load(Relaxed),Relaxed);
        ACTIVE.store(1,Relaxed);
        let (outcome, measurement) =''').replace('        outcomes.push(outcome);','''        ACTIVE.store(0,Relaxed);
        let events=EVENTS.load(Relaxed);
        let peak=PEAK.load(Relaxed);
        let live=LIVE.load(Relaxed);
        let sizes:Vec<_> = SIZES.iter().take(events.min(SIZES.len())).map(|v| v.load(Relaxed)).collect();
        eprintln!("ALLOC {}",serde_json::json!({"events":events,"encoded_sizes":sizes,"peak_rust_bytes":peak,"live_rust_bytes":live}));
        outcomes.push(outcome);''')
p.write_text(s)
