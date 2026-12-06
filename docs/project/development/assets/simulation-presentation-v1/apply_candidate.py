"""Reproduce the single fill-scheduling trial from the untouched source export."""
from pathlib import Path
import argparse
p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('--unrestricted',action='store_true');args=p.parse_args()
path=args.source/'native/solver.cu';s=path.read_text()
old='auto i=(operation==4 || operation==12) ? (s.grid_cells ? grid_indices(b,s)[lane] : b.cells[lane].index)'
if s.count(old)!=1:raise ValueError('expected delivered-source owner expression exactly once')
if args.unrestricted:
 new='auto i=operation==4 ? (s.grid_cells ? grid_indices(b,s)[lane] : b.cells[lane].index)'
else:
 new='auto i=(operation==4 || (operation==12 && (!s.grid_cells || s.count<262144))) ? (s.grid_cells ? grid_indices(b,s)[lane] : b.cells[lane].index)'
 s=s.replace('    // Adjacent lanes traverse nearby cells, while offsets and diagnostics stay\n    // indexed by particle identity. Every particle still owns exactly one row.','    // Count keeps spatial locality. Large compact-grid fills use adjacent\n    // identities for tiled stores; small inputs and sorted fallback retain the\n    // measured spatial schedule. Every lane still owns one complete row.')
path.write_text(s.replace(old,new))
