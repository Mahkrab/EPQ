"""Check encoded frame counts, full decode, and observation timeline mappings."""

import json
import pathlib
import subprocess
import sys

R = pathlib.Path(sys.argv[1])
receipts = []
for p in sorted((R / "videos").glob("*.mp4")):
    d = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-count_frames",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=width,height,r_frame_rate,nb_read_frames,duration",
                "-of",
                "json",
                str(p),
            ]
        )
    )["streams"][0]
    assert (
        d["nb_read_frames"] == "120"
        and d["r_frame_rate"] == "60/1"
        and float(d["duration"]) == 2.0
    ), (p, d)
    assert d["height"] == 1080 and d["width"] == (
        1920 if "comparison" in p.name else 640
    )
    subprocess.run(
        ["ffmpeg", "-v", "error", "-threads", "2", "-i", str(p), "-f", "null", "-"],
        check=True,
    )
    receipts.append(dict(file=p.name, **d))
    print(p.name, flush=True)
for p in sorted((R / "videos").glob("*-sampling.json")):
    mapping = json.loads(p.read_text())
    assert len(mapping) == 120
    for i, r in enumerate(mapping):
        assert abs(r["video_t"] - i / 60) < 1e-12
        assert (
            r["maelstrom_t"] <= r["video_t"] + 1e-6
            and r["water_t"] <= r["video_t"] + 1e-6
        )
        assert r["splish_t"] <= r["video_t"] + 1e-6 or (
            i == 0 and r["splish_missing_initial"]
        )
    assert all(
        mapping[i]["splish_t"] >= mapping[i - 1]["splish_t"] for i in range(1, 120)
    )
(R / "video-validation.json").write_text(json.dumps(receipts, indent=2))
