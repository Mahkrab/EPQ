from pathlib import Path
import sys
p=Path(sys.argv[1])/'src/cuda/solver.rs';s=p.read_text()
s=s.replace('        self.operation(s, 24)?;','        let effects_start=std::time::Instant::now();\n        self.operation(s, 24)?;',1)
s=s.replace('        let read_start','        eprintln!("ACCEPT velocity_effects ns={}",effects_start.elapsed().as_nanos());\n        let read_start',1)
if 'let velocities: Vec<u32>' in s:
 s=s.replace('let velocities: Vec<u32>','let velocity_words: Vec<u32>').replace('velocities[index]', 'velocity_words[index]').replace('velocities[index + 1]', 'velocity_words[index + 1]').replace('let velocities = velocities.chunks_exact','let velocities = velocity_words.chunks_exact')
 s=s.replace('        Ok(CudaStepOutput {','''        let staging_drop_start=std::time::Instant::now();
        drop(velocity_words);
        eprintln!("ACCEPT velocity_staging_drop ns={}",staging_drop_start.elapsed().as_nanos());
        Ok(CudaStepOutput {''',1)
p.write_text(s)
