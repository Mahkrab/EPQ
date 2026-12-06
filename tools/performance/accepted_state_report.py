"""Independently audit all final accepted-state timing samples and reproduce summaries."""
import argparse
from collections import defaultdict
import gzip
import hashlib
import io
import tarfile
import json
from pathlib import Path
import re
import statistics

SIZES = [65536, 262144, 1048576, 2097152, 4194304]
DISTRIBUTIONS = ['normal', 'dense', 'sparse']


def audit(root):
    archive = gzip.decompress((root/'control-source.tar.gz').read_bytes())
    if hashlib.sha256(archive).hexdigest() != (root/'control-archive.sha256').read_text().split()[0]:
        raise ValueError('control source archive changed')
    control_files = json.loads((root/'control-identity.json').read_text())['files']
    with tarfile.open(fileobj=io.BytesIO(archive)) as source:
        for name, digest in control_files.items():
            member = source.extractfile(name)
            if member is None or hashlib.sha256(member.read()).hexdigest() != digest:
                raise ValueError('archived control differs from production manifest')
    metadata = json.loads((root/'final-steps/metadata.json').read_text())
    samples = [json.loads(line) for line in (root/'final-steps/samples.jsonl').read_text().splitlines()]
    if len(samples) != 150:
        raise ValueError('expected exactly 150 observations')
    grouped = defaultdict(list)
    sources = {}
    for record in samples:
        key = record['distribution'], record['particles']
        variant = record['variant']
        if variant not in ['control', 'candidate']:
            raise ValueError('unknown variant')
        if record['warmup_steps'] != 5 or len(record['steps_s']) != 12:
            raise ValueError('incorrect warm-up/sample protocol')
        if record['source_sha256'] != sources.setdefault(variant, record['source_sha256']):
            raise ValueError('source changed within campaign')
        stem = root/'final-steps'/f'{key[0]}-{key[1]}-{record["pair"]}-{variant}'
        original = json.loads(stem.with_suffix('.stdout').read_text())
        if {k: v for k, v in record.items() if k not in ['pair', 'variant']} != original:
            raise ValueError('raw stdout differs from sample')
        grouped[key].append(record)
    rows = []
    for distribution in DISTRIBUTIONS:
        for size in SIZES:
            records = grouped[distribution, size]
            by_pair = {(r['pair'], r['variant']): r for r in records}
            if len(records) != 10 or set(by_pair) != {(i, v) for i in range(5) for v in ['control', 'candidate']}:
                raise ValueError('missing/duplicate pair')
            hashes = {(r['accepted_state_sha256'], r['diagnostics_sha256']) for r in records}
            if len(hashes) != 1:
                raise ValueError('state/diagnostic mismatch')
            for field in ['solver_iterations', 'timestep_s', 'support_radius_m']:
                if len({r[field] for r in records}) != 1:
                    raise ValueError('physical settings differ')
            medians = {v: statistics.median(statistics.median(r['steps_s']) for r in records if r['variant'] == v)*1000
                       for v in ['control', 'candidate']}
            ratios = [statistics.median(by_pair[i, 'control']['steps_s']) / statistics.median(by_pair[i, 'candidate']['steps_s']) for i in range(5)]
            rows.append({'distribution': distribution, 'particles': size, 'control_ms': medians['control'],
                         'candidate_ms': medians['candidate'], 'pair_speedups': ratios,
                         'median_speedup': statistics.median(ratios), 'range': [min(ratios), max(ratios)],
                         'state_and_diagnostics': list(next(iter(hashes)))})
    recorded = json.loads((root/'final-steps/summary.json').read_text())
    if rows != recorded:
        raise ValueError('recorded summary disagrees with raw samples')
    for variant in ['control', 'candidate']:
        identity = json.loads((root/f'{variant}-identity.json').read_text())
        if identity['source_sha256'] != sources[variant].removeprefix('sha256:'):
            raise ValueError('source fingerprint differs from executable observation')
        binary = identity['tools_and_binaries']['target/release/examples/compact_grid_step_bench']
        if binary != metadata['sha256'][variant]:
            raise ValueError('executable identity mismatch')
    ptx_hashes = []
    for variant in ['control', 'candidate']:
        identity = json.loads((root/f'{variant}-identity.json').read_text())
        ptx_hashes.append({v for k, v in identity['tools_and_binaries'].items() if k.endswith('/roundtrip.ptx')})
    if len(ptx_hashes[0]) != 1 or ptx_hashes[0] != ptx_hashes[1]:
        raise ValueError('kernel PTX changed')
    control = json.loads((root/'control-identity.json').read_text())['files']
    candidate = json.loads((root/'candidate-identity.json').read_text())['files']
    changed = {k for k in control.keys() | candidate.keys() if control.get(k) != candidate.get(k)}
    if changed != {'src/cuda/native.rs', 'src/cuda/solver.rs', 'src/simulation/mod.rs'}:
        raise ValueError(f'unexpected production source changes: {changed}')
    return rows


def attribution(root):
    result = []
    for variant in ['control', 'candidate']:
        for distribution in DISTRIBUTIONS:
            for size in SIZES:
                stem = root/f'attribution-{variant}'/f'{distribution}-{size}'
                data = json.loads(stem.with_suffix('.stdout').read_text())
                text = stem.with_suffix('.stderr').read_text()
                series = {}
                for label in ['position_total', 'velocity_total', 'pack_and_position_drop', 'pack',
                              'host_validation', 'checks_and_device_promote', 'snapshot_swap',
                              'old_snapshot_drop', 'swap_and_recycle', 'velocity_staging_drop', 'velocity_effects']:
                    values = [int(x)/1e6 for x in re.findall(r'ACCEPT '+label+r'(?: [a-z_]+=\d+)* ns=(\d+)', text)]
                    if values:
                        if len(values) != 17:
                            raise ValueError(f'{stem}: {label} has {len(values)} observations')
                        series[label] = values[5:]
                outer = [s['acceptance_s']*1000 for s in data['stage_times']]
                accounted = [sum(values[i] for values in series.values()) for i in range(12)]
                serial = {k: statistics.median(v) for k, v in series.items()}
                serial['acceptance_ms'] = statistics.median(outer)
                serial['residual_ms'] = statistics.median(a-b for a, b in zip(outer, accounted))
                serial['preceding_step_ms'] = statistics.median(t*1000-a for t, a in zip(data['steps_s'], outer))
                for slot in [2, 3]:
                    copies = re.findall(r'ACCEPT native_wait ns=(\d+)\nACCEPT d2h slot='+str(slot)+r' bytes=(\d+) ns=(\d+)', text)
                    if len(copies) != 17:
                        raise ValueError(f'{stem}: missing final transfers')
                    serial[f'slot{slot}_wait_ms'] = statistics.median(int(x[0])/1e6 for x in copies[5:])
                    serial[f'slot{slot}_d2h_call_ms'] = statistics.median(int(x[2])/1e6 for x in copies[5:])
                    serial[f'slot{slot}_bytes'] = int(copies[-1][1])
                for slot in [2, 3]:
                    for label in ['reserve', 'initialize', 'prepare']:
                        values = [int(x)/1e6 for x in re.findall(r'ACCEPT '+label+r' slot='+str(slot)+r'(?: [a-z_]+=\d+)* ns=(\d+)', text)]
                        if values:
                            serial[f'slot{slot}_{label}_ms'] = statistics.median(values[-12:])
                for label, output in [('reserve', 'staging_reserve_ms'), ('initialize', 'staging_initialize_ms'), ('prepare', 'staging_prepare_ms')]:
                    parts = [[int(x)/1e6 for x in re.findall(r'ACCEPT '+label+r' slot='+str(slot)+r'(?: [a-z_]+=\d+)* ns=(\d+)', text)][-12:] for slot in [2, 3]]
                    serial[output] = statistics.median(sum(v) for v in zip(*parts)) if all(parts) else 0.0
                copies_by_slot = [[int(x)/1e6 for x in re.findall(r'ACCEPT d2h slot='+str(slot)+r' bytes=\d+ ns=(\d+)', text)][-12:] for slot in [2, 3]]
                serial['d2h_calls_ms'] = statistics.median(sum(v) for v in zip(*copies_by_slot))
                device = [tuple(map(int, values)) for values in re.findall(r'DEVICE_ALLOC slot=(\d+) requested=(\d+) previous=(\d+) live_before=(\d+) transient_requested=(\d+)', text)]
                serial['device_allocation_calls'] = len(device)
                serial['device_reservation_highwater_bytes'] = max((prior-old+new for _,new,old,prior,_ in device), default=0)
                serial['device_transient_requested_highwater_bytes'] = max((transient for *_,transient in device), default=0)
                result.append({'variant': variant, 'distribution': distribution, 'particles': size, **serial})
    return result


def allocations(root):
    rows = []
    for variant in ['control', 'candidate']:
        for distribution in ['normal', 'dense']:
            text = (root/'allocations'/f'{variant}-{distribution}.stderr').read_text()
            records = [json.loads(line[6:]) for line in text.splitlines() if line.startswith('ALLOC ')]
            if len(records) != 12:
                raise ValueError('missing allocator observations')
            for record in records:
                if record['events'] != len(record['encoded_sizes']):
                    raise ValueError('allocator event trace overflow')
                record['particle_sized_allocations'] = sum(x % 2 == 0 and x//2 >= 12*4194304 for x in record['encoded_sizes'])
                record['particle_sized_frees'] = sum(x % 2 == 1 and x//2 >= 12*4194304 for x in record['encoded_sizes'])
            if variant == 'candidate' and any(r['particle_sized_allocations'] or r['particle_sized_frees'] for r in records):
                raise ValueError('candidate churns particle-sized host storage after warm-up')
            rows.append({'variant': variant, 'distribution': distribution, 'samples': records})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('evidence', type=Path)
    args = parser.parse_args()
    rows = audit(args.evidence)
    stages = attribution(args.evidence)
    allocation_rows = allocations(args.evidence)
    expected = {(r['distribution'], r['particles']): r['state_and_diagnostics'][0] for r in rows}
    for stage in stages:
        stem = args.evidence/f'attribution-{stage["variant"]}'/f'{stage["distribution"]}-{stage["particles"]}.stdout'
        if json.loads(stem.read_text())['accepted_state_sha256'] != expected[stage['distribution'], stage['particles']]:
            raise ValueError('profile state differs from ordinary final state')
    for distribution in DISTRIBUTIONS:
        for size in SIZES:
            a, b = [next(r for r in stages if r['variant'] == v and r['distribution'] == distribution and r['particles'] == size)
                    for v in ['control', 'candidate']]
            for field in ['device_allocation_calls', 'device_reservation_highwater_bytes', 'device_transient_requested_highwater_bytes']:
                if a[field] != b[field]:
                    raise ValueError('device reservation changed')
    memory = json.loads((args.evidence/'memory/summary.json').read_text())
    if len(memory) != 6 or any(r['sample_interval_ms'] != 20 or r['accepted_state_sha256'] != expected[r['distribution'], r['particles']] for r in memory):
        raise ValueError('memory protocol/state mismatch')
    (args.evidence/'allocation-summary.json').write_text(json.dumps(allocation_rows, indent=2)+'\n')
    (args.evidence/'attribution-summary.json').write_text(json.dumps(stages, indent=2)+'\n')
    (args.evidence/'audit.json').write_text(json.dumps({'observations': 150, 'measured_steps': 1800,
                                                     'matched_cases': 15, 'exact_state_and_diagnostics': True}, indent=2)+'\n')
    print('| Distribution | N | Control ms | Candidate ms | Median pair speedup | Pair range |')
    print('| --- | ---: | ---: | ---: | ---: | ---: |')
    for r in rows:
        print(f'| {r["distribution"]} | {r["particles"]:,} | {r["control_ms"]:.3f} | {r["candidate_ms"]:.3f} | {r["median_speedup"]:.3f}x | {r["range"][0]:.3f}-{r["range"][1]:.3f}x |')


if __name__ == '__main__':
    main()
