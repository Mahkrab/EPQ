"""Render three retained solvers, holding the latest observed state at each physical timestamp."""

import json
import pathlib
import shutil
import struct
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

R = pathlib.Path(sys.argv[1])
O = R / "final"
V = R / "videos"
V.mkdir(exist_ok=True)
ff = shutil.which("ffmpeg") or str(pathlib.Path.home() / "bin/ffmpeg")


def draw(p, label, t, width=640, height=1080):
    im = Image.new("RGB", (width, height), (15, 22, 32))
    d = ImageDraw.Draw(im)

    def project(p):
        return np.column_stack(
            (45 + 200 * p[:, 0] + 78 * p[:, 2], 880 - 370 * p[:, 1] - 105 * p[:, 2])
        )

    c = np.array([[x, y, z] for x in (0, 2.4) for y in (0, 1.8) for z in (0, 1.0)])
    q = project(c)
    for i in range(8):
        for j in range(i):
            if (i ^ j).bit_count() == 1:
                d.line([tuple(q[i]), tuple(q[j])], fill=(65, 78, 94), width=2)
    xy = np.rint(project(p)).astype(np.int64)
    pixels = np.array(im)
    for dx, dy in [(x, y) for x in range(-1, 2) for y in range(-1, 2)]:
        xs = xy[:, 0] + dx
        ys = xy[:, 1] + dy
        valid = (xs >= 0) & (xs < width) & (ys >= 0) & (ys < height)
        pixels[ys[valid], xs[valid]] = (52, 161, 224)
    im = Image.fromarray(pixels)
    d = ImageDraw.Draw(im)
    d.text((20, 30), label, fill="white", font_size=25)
    d.text(
        (20, 72), f"t = {t:.3f} s | {len(p):,} particles", fill="white", font_size=22
    )
    return im


quality = []
for shape in [(20, 20, 20), (32, 40, 25), (46, 50, 44)]:
    n = int(np.prod(shape))
    for mode in ["native", "matched"]:
        stem = f"{n}-{mode}"
        if (V / f"{stem}-sampling.json").exists():
            continue
        cache = O / (stem + ".maelstrom.cache")
        water = O / (stem + ".water.f32")
        splish = O / (stem + ".splish.bin")
        if not all(p.exists() for p in (cache, water, splish)):
            continue
        request = json.loads((cache / "request.json").read_text())
        m_dt = struct.unpack("<f", struct.pack("<I", request["timestep_bits"]))[0]
        w_dt = json.loads((O / (stem + ".water.json")).read_text())["dt"]
        mp = sorted((cache / "frames").glob("*"))
        wp = np.memmap(water, dtype="<f4").reshape(-1, n, 3)
        ss = []
        st = []
        with splish.open("rb") as f:
            while h := f.read(16):
                t, nn = struct.unpack("<dQ", h)
                assert nn == n, (nn, n)
                ss.append(np.frombuffer(f.read(nn * 12), dtype="<f4").reshape(n, 3))
                st.append(t)
        procs = []
        for label, width in [
            ("maelstrom", 640),
            ("splish", 640),
            ("water", 640),
            ("comparison", 1920),
        ]:
            procs.append(
                subprocess.Popen(
                    [
                        ff,
                        "-v",
                        "error",
                        "-y",
                        "-f",
                        "rawvideo",
                        "-pix_fmt",
                        "rgb24",
                        "-s",
                        f"{width}x1080",
                        "-r",
                        "60",
                        "-i",
                        "-",
                        "-an",
                        "-c:v",
                        "libx264",
                        "-preset",
                        "fast",
                        "-threads",
                        "2",
                        "-crf",
                        "18",
                        "-pix_fmt",
                        "yuv420p",
                        str(V / f"{stem}-{label}.mp4"),
                    ],
                    stdin=subprocess.PIPE,
                )
            )
        mappings = []
        for i in range(120):
            t = i / 60
            mi = min(i, len(mp) - 1)
            wi = min(i, len(wp) - 1)
            si = max(0, np.searchsorted(st, t, side="right") - 1)
            ps = [
                np.fromfile(mp[mi], dtype="<f4", offset=160, count=n * 3).reshape(n, 3),
                ss[si],
                wp[wi],
            ]
            ims = [
                draw(p, label, t)
                for p, label in zip(
                    ps,
                    [
                        "Maelstrom CUDA PBF",
                        "SPlisHSPlasH CPU PBF",
                        "water-sim2 CUDA PBF",
                    ],
                )
            ]
            comparison = Image.new("RGB", (1920, 1080))
            for j, im in enumerate(ims):
                comparison.paste(im, (j * 640, 0))
            for proc, im in zip(procs, ims + [comparison]):
                proc.stdin.write(im.tobytes())
            mappings.append(
                {
                    "video_t": t,
                    "maelstrom_t": mi * int(request["stride"]) * m_dt,
                    "water_t": wi * (4 if mode == "matched" else 2) * w_dt,
                    "splish_t": st[si],
                    "splish_missing_initial": t < st[0],
                }
            )
            if i in (0, 30, 60, 90, 119):
                for label, p in zip(["maelstrom", "splish", "water"], ps):
                    quality.append(
                        {
                            "n": n,
                            "mode": mode,
                            "t": t,
                            "solver": label,
                            "finite": bool(np.isfinite(p).all()),
                            "centroid": p.mean(0).tolist(),
                            "q01": np.quantile(p, 0.01, axis=0).tolist(),
                            "q99": np.quantile(p, 0.99, axis=0).tolist(),
                            "outside_centres": int(
                                ((p < 0) | (p > np.array([2.4, 1.8, 1.0]))).any(1).sum()
                            ),
                        }
                    )
            if i in (0, 60, 119):
                comparison.save(V / f"{stem}-{i}.png")
        for proc in procs:
            proc.stdin.close()
            assert proc.wait() == 0
        (V / f"{stem}-sampling.json").write_text(json.dumps(mappings, indent=2))
        print(stem, flush=True)
if quality:
    (V / "quality.json").write_text(json.dumps(quality, indent=2))
