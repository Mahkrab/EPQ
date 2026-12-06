# Comparative PBF campaign

These adapters execute upstream solver steps and retain observations for a common point renderer.
Maelstrom source is copied without edits into an isolated build directory. `water_headless.cu`
includes water-sim2's CUDA translation unit to expose its existing buffers to an external driver;
`prepare_splish.py` inserts timing and observation hooks around `timeStepNoGUI`. Neither adapter
reimplements the PBF equations. Patches, source hashes, commands, failed experiments and outputs
are retained with the campaign evidence.

The completed campaign report lives in `docs/project/development/comparative-pbf.md`.
The primary data directory on `ssh pc` is `~/benchmark-results/comparative-pbf-20261111`.
Do not run these scripts against an existing output directory: some measurement files are replaced.

To reproduce in a fresh directory on the same class of PC:

1. Copy these scripts into `scripts/`, clone the revisions recorded in the report into `vendor/`,
   including SPlisHSPlasH submodules, and copy the recorded Maelstrom source into `maelstrom-source/`.
2. Use `uv sync --project scripts --python 3.11`; the dependency lock is included. The original
   campaign used a `venv/` containing the same numpy and Pillow versions; SciPy and Matplotlib are only used
   for independent analysis and standalone charts.
3. Build Maelstrom with `CARGO_TARGET_DIR=../maelstrom-target cargo build --release --features cuda`
   from `maelstrom-source/`.
4. Build the GPU adapter from the root with
   `/usr/local/cuda/bin/nvcc -O3 -std=c++17 -arch=sm_89 -I vendor/water-sim2/src scripts/water_headless.cu vendor/water-sim2/src/scenes.cpp -o water-headless`.
5. Run `prepare_splish.py` **once**, then configure SPlisHSPlasH with
   `cmake -S vendor/SPlisHSPlasH -B splish-build -DCMAKE_BUILD_TYPE=Release -DUSE_PYTHON_BINDINGS=OFF`
   and build `cmake --build splish-build --target SPHSimulator -j12`.
6. Copy the retained `scene-*.toml` and `config-*.toml` files into the root. Run `final_campaign.py`
   with the managed Python. It creates SPlisHSPlasH JSON scenes, performs one discarded process
   warm-up and three measured trials per solver/configuration, reverses solver order each round,
   and separately exports observations. Keep builds, rendering and encoding stopped during trials.
7. Run `summarise.py ROOT`, `quality.py ROOT`, then `render_final.py ROOT`, followed by `validate.py ROOT`. The renderer currently expects FFmpeg at
   `~/bin/ffmpeg`; change that executable path if needed. It encodes saved observations without
   constructing a solver. Comparison videos are 1920x1080; individual panels are 640x1080.

The exploratory scripts and rejected data remain in the PC evidence directory.
Use `final_campaign.py` with the corrected adapter for a fresh reproduction; no repair is needed.
The optional SPlisHSPlasH Python wheels were rejected after import-time segmentation faults and
are not a dependency of the final campaign.
