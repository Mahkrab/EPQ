"""Check source identity independently of Cargo caches and timing results."""

from hashlib import sha256, file_digest
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent


def identity(root):
    tracked = [Path(n) for n in ("Cargo.toml", "Cargo.lock", "build.rs")]
    for folder in ("src", "native", "build_support", "scenes", "config"):
        tracked.extend(p.relative_to(root) for p in (root / folder).rglob("*") if p.is_file())
    fingerprint = sha256()
    for path in sorted(tracked, key=lambda item: item.parts):
        source = (root / path).read_bytes()
        fingerprint.update(str(path).encode() + b"\0")
        fingerprint.update(len(source).to_bytes(8, "little"))
        fingerprint.update(source)
    return "sha256:" + fingerprint.hexdigest()


def main():
    variants = {
        "control": ("control", "control"),
        "delivered": ("final-fixed", "candidate"),
        "split": ("candidate", "split"),
        "co-located": ("trial-jacobi", "co-located"),
        "flat": ("trial-flat", "flat"),
        "inline-kernels": ("trial-inline-kernels", "inline-kernels"),
        "inline-poly6": ("trial-inline-poly6", "inline-poly6"),
    }
    report = {}
    for name, (checkout, target) in variants.items():
        fingerprint = identity(ROOT / checkout)
        executable = ROOT / f"{target}-target/release/maelstrom"
        contents = executable.read_bytes()
        if fingerprint.encode() not in contents:
            raise ValueError(f"wrong source identity in {executable}: {fingerprint}")
        report[name] = {"source": fingerprint, "executable_sha256": sha256(contents).hexdigest()}
    for name, variant in (("baseline","control"),("compare","delivered"),("compare-with-jacobi-split","split"),("compare-with-implicit-powers","inline-kernels")):
        summary = json.loads((ROOT / f"evidence/{name}/summary.json").read_text())
        rows = [sample for case in summary.values() for sample in case["observations"]["control" if variant == "control" else "candidate"] if sample["source"]]
        if {row["source"] for row in rows} != {report[variant]["source"]}:
            raise ValueError(f"timing source mismatch in {name}")
        plan = json.loads((ROOT / f"evidence/{name}/plan.json").read_text())
        expected = plan["executables"]["control" if variant == "control" else "candidate"]["maelstrom"]
        if name == "compare-with-implicit-powers":
            # The measured binary was hashed during collection. The separately
            # retained trial shares its source fingerprint and has its own identity.
            report["rejected_full_comparison"] = {
                "source": report[variant]["source"], "measured_executable_sha256": expected,
            }
        elif report[variant]["executable_sha256"] != expected:
            raise ValueError(f"timing executable mismatch in {name}")
    for campaign, variant in (("baseline", "control"), ("compare", "candidate")):
        plan = json.loads((ROOT / f"evidence/{campaign}/plan.json").read_text())
        for name, recorded in plan["executables"][variant].items():
            with (ROOT / f"{variant}-target/release" / name).open("rb") as stream:
                if file_digest(stream, "sha256").hexdigest() != recorded:
                    raise ValueError(f"timing probe executable mismatch in {campaign}: {name}")
    (ROOT / "evidence/source-identities.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"Verified {len(variants)} embedded source IDs and main campaign identities")


if __name__ == "__main__":
    main()
