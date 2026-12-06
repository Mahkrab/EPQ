"""Collect independent accepted-state control/candidate pairs on the measurement PC."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('control', type=Path)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    binaries = {k: v.resolve() for k, v in [('control', args.control), ('candidate', args.candidate)]}
    metadata = {'sha256': {k: hashlib.sha256(v.read_bytes()).hexdigest() for k, v in binaries.items()},
                'warmup': 5, 'measured': 12, 'pairs': 5, 'policy': 'automatic compact grid for both independent binaries'}
    (args.output/'metadata.json').write_text(json.dumps(metadata, indent=2)+'\n')
    environment = os.environ.copy()
    environment.pop('MAELSTROM_GRID_BENCH_PROFILE', None)
    environment.pop('MAELSTROM_CUDA_SPATIAL_INDEX', None)
    rows = []
    with (args.output/'samples.jsonl').open('w') as samples:
        for distribution in ['normal', 'dense', 'sparse']:
            for size in [65536, 262144, 1048576, 2097152, 4194304]:
                pairs = []
                expected = None
                all_times = {'control': [], 'candidate': []}
                for pair in range(5):
                    medians = {}
                    for variant in (['control', 'candidate'] if pair % 2 == 0 else ['candidate', 'control']):
                        result = subprocess.run([str(binaries[variant]), str(size), distribution, '12', '5'],
                                                capture_output=True, text=True, env=environment, timeout=300)
                        stem = args.output/f'{distribution}-{size}-{pair}-{variant}'
                        stem.with_suffix('.stdout').write_text(result.stdout)
                        stem.with_suffix('.stderr').write_text(result.stderr)
                        stem.with_suffix('.command.json').write_text(json.dumps({'command':[str(binaries[variant]),str(size),distribution,'12','5'],'exit':result.returncode,'binary_sha256':metadata['sha256'][variant]}))
                        if result.returncode:
                            raise RuntimeError(f'{stem}: exit {result.returncode}: {result.stderr}')
                        record = json.loads(result.stdout)
                        identity = (record['accepted_state_sha256'], record.get('diagnostics_sha256'))
                        if expected is None:
                            expected = identity
                        if identity != expected:
                            raise RuntimeError(f'exact state/diagnostic mismatch: {stem}')
                        if len(record['steps_s']) != 12 or record['warmup_steps'] != 5:
                            raise RuntimeError(f'wrong protocol: {stem}')
                        record.update(variant=variant, pair=pair)
                        samples.write(json.dumps(record)+'\n'); samples.flush()
                        medians[variant] = statistics.median(record['steps_s'])
                        all_times[variant].append(medians[variant])
                        if os.environ.get('MAELSTROM_MIRROR_ACK')=='1':
                            print('READY',args.output.name,stem.name,flush=True);deadline=time.monotonic()+300
                            while not stem.with_suffix('.mirrored').exists():
                                if time.monotonic()>deadline:raise RuntimeError(('mirror not acknowledged',stem))
                                time.sleep(.2)
                    pairs.append(medians['control']/medians['candidate'])
                row = {'distribution': distribution, 'particles': size,
                       'control_ms': statistics.median(all_times['control'])*1000,
                       'candidate_ms': statistics.median(all_times['candidate'])*1000,
                       'pair_speedups': pairs, 'median_speedup': statistics.median(pairs),
                       'range': [min(pairs), max(pairs)], 'state_and_diagnostics': expected}
                rows.append(row)
                (args.output/'summary.json').write_text(json.dumps(rows, indent=2)+'\n')
                print(json.dumps(row), flush=True)


if __name__ == '__main__':
    main()
