# Comparative PBF evidence

The report is [comparative-pbf.md](../../comparative-pbf.md). The benchmark adapters and reproduction
instructions are in [tools/comparative_pbf](../../../../../tools/comparative_pbf/README.md).

- `raw/` retains per-trial stdout, GNU time stderr, step CSVs, device telemetry and the command ledger.
  Repetition zero is a discarded warm-up; repetitions one through three supply the summaries.
- `scenes/` retains all Maelstrom TOML and generated SPlisHSPlasH JSON inputs. The latter reference
  the original PC checkout's basin mesh; the driver regenerates that absolute path when reproducing.
- `measured-adapters/` retains the exact driver/helper source used for the campaign. The maintained
  tools received formatting and file-handle/error-handling cleanup after measurement; the solver
  equations and successful-run parameters are the same.
- `videos/` contains individual H.264 MP4s, synchronised three-panel MP4s, representative PNGs and
  timestamp mappings. Comparisons are 1920x1080/60 FPS; individual panels are 640x1080/60 FPS.
- `processed.json`, tables and SVG charts derive from the raw trials. Quality JSON retains independent
  density, separation, extent, centroid and boundary diagnostics at four physical timestamps.

Original particle observations are retained on both machines:

- PC: `~/benchmark-results/comparative-pbf-20261111/final/`
- Local: `/home/mahkrab/benchmark-results/comparative-pbf-20261111/final/`

For each `<particle-count>-<mode>` prefix, `.maelstrom.cache/` is the documented Maelstrom cache
format, including original positions, velocities, identities, diagnostics and receipts. `.water.f32`
is a frame-major stream of little-endian binary32 xyz positions with no header; its accompanying
`.water.json` records particle count, timestep and iterations. It samples every second native step or
every fourth matched step, including the initial and terminal states. `.splish.bin` contains repeated
little-endian records: binary64 simulation time, uint64 particle count, then N xyz binary32 vectors.
The SPlisHSPlasH exporter starts after the first accepted step; exact times accompany every record.

No competitor states are labelled as native Maelstrom simulations. All three use an external common
CPU point renderer. Output resampling selects existing states and does not interpolate particles.

The PC workspace also retains isolated builds, source exports, compiler logs, failed wheel-import
traces, the SPlisHSPlasH timing/export patch and rejected campaigns. Rejected water calibration and
kernel-matching experiments are excluded from the reported statistics. Existing application installations, drivers, system settings, Maelstrom implementation files and
Git histories were preserved. Third-party patches apply only to the isolated vendor workspace.
