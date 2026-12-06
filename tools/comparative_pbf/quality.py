"""Independent geometric and common poly6-density diagnostics on retained observations."""

import json
import pathlib
import struct
import sys

import numpy as np
from scipy.spatial import cKDTree

R = pathlib.Path(sys.argv[1])
out = []
for nx, ny, nz in [(20, 20, 20), (32, 40, 25), (46, 50, 44)]:
    n = nx * ny * nz
    d = 0.8 / nx
    h = 2 * d
    offsets = (
        np.array(
            [
                [x, y, z]
                for x in range(-2, 3)
                for y in range(-2, 3)
                for z in range(-2, 3)
            ]
        )
        * d
    )
    ideal = np.maximum(0, 1 - (offsets**2).sum(1) / h**2) ** 3
    rho0 = ideal.sum()
    for mode in ["native", "matched"]:
        stem = f"{n}-{mode}"
        base = R / "final"
        cache = base / (stem + ".maelstrom.cache")
        water = base / (stem + ".water.f32")
        splish = base / (stem + ".splish.bin")
        if not all(p.exists() for p in (cache, water, splish)):
            continue
        request = json.loads((cache / "request.json").read_text())
        m_dt = struct.unpack("<f", struct.pack("<I", request["timestep_bits"]))[0]
        w_dt = json.loads((base / (stem + ".water.json")).read_text())["dt"]
        mp = sorted((cache / "frames").glob("*"))
        wp = np.memmap(water, dtype="<f4").reshape(-1, n, 3)
        ss = []
        st = []
        with splish.open("rb") as f:
            while head := f.read(16):
                t, nn = struct.unpack("<dQ", head)
                ss.append(np.frombuffer(f.read(nn * 12), dtype="<f4").reshape(nn, 3))
                st.append(t)
        for i in [30, 60, 90, 119]:
            t = i / 60
            si = max(0, np.searchsorted(st, t, side="right") - 1)
            ps = [
                np.fromfile(
                    mp[min(i, len(mp) - 1)], dtype="<f4", offset=160, count=n * 3
                ).reshape(n, 3),
                ss[si],
                wp[min(i, len(wp) - 1)],
            ]
            for solver, p in zip(["maelstrom", "splish", "water"], ps):
                tree = cKDTree(p)
                nearest = tree.query(p, k=2)[0][:, 1] / d
                rho = np.zeros(len(p))
                unique, inverse, counts = np.unique(
                    p, axis=0, return_inverse=True, return_counts=True
                )
                utree = cKDTree(unique)
                urho = np.zeros(len(unique))
                if n > 32000:
                    # Bound dense-cluster work; sample particles uniformly in stored order.
                    sample = p[np.linspace(0, n - 1, 2048, dtype=np.int64)]
                    rho = np.zeros(len(sample))
                    for start in range(0, len(sample), 16):
                        lists = utree.query_ball_point(sample[start : start + 16], h)
                        for j, ids in enumerate(lists):
                            delta = unique[ids].astype(np.float64) - sample[start + j]
                            r2 = (delta**2).sum(1)
                            rho[start + j] = (
                                np.maximum(0, 1 - r2 / h**2) ** 3 * counts[ids]
                            ).sum() / rho0
                else:
                    distances = utree.sparse_distance_matrix(
                        utree, h, output_type="coo_matrix"
                    )
                    weights = (
                        np.maximum(0, 1 - distances.data**2 / h**2) ** 3
                        * counts[distances.col]
                    )
                    urho = (
                        np.bincount(
                            distances.row, weights=weights, minlength=len(unique)
                        )
                        / rho0
                    )
                    rho = urho[inverse]
                row = {
                    "n": n,
                    "mode": mode,
                    "t": t,
                    "source_t": {
                        "splish": st[si],
                        "maelstrom": i * int(request["stride"]) * m_dt,
                        "water": i * (4 if mode == "matched" else 2) * w_dt,
                    }[solver],
                    "solver": solver,
                    "finite": bool(np.isfinite(p).all()),
                    "centroid": p.mean(0).tolist(),
                    "q01": np.quantile(p, 0.01, axis=0).tolist(),
                    "q99": np.quantile(p, 0.99, axis=0).tolist(),
                    "outside_centres_over_1um": int(
                        ((p < -1e-6) | (p > np.array([2.4, 1.8, 1.0]) + 1e-6))
                        .any(1)
                        .sum()
                    ),
                    "max_boundary_penetration_m": float(
                        max(0.0, (-p).max(), (p - np.array([2.4, 1.8, 1.0])).max())
                    ),
                    "nearest_spacing_quantiles": np.quantile(
                        nearest, [0, 0.01, 0.5]
                    ).tolist(),
                    "density_sample_count": len(rho),
                    "common_poly6_relative_density_quantiles": np.quantile(
                        rho, [0.5, 0.95, 1]
                    ).tolist(),
                    "common_density_over_1_1_fraction": float((rho > 1.1).mean()),
                }
                out.append(row)
                print(n, mode, t, solver, flush=True)
(R / "quality-independent.json").write_text(json.dumps(out, indent=2))
