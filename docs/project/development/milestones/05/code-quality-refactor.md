# Maelstrom code quality refactor

The refactor separates CPU and CUDA responsibilities, documents numerical and
resource contracts and makes the native verification tools buildable with
CMake and Ninja. The 1,728-particle serial workload completed its median step
about 21% faster. Matched timings and state comparisons supported retaining the
CUDA changes. The evidence carries forward the physical limits of the existing
solver and its documented context teardown behaviour.

## Starting point and recovery

The original checkout contained recent CUDA spatial-layout and multiplier work,
application changes and several completed performance investigations that had
yet to be committed together. The recovery checkpoint was published to
`phase/05-03-optimisation` in both repositories before the refactor started.

| Repository | Verified GitHub checkpoint |
| --- | --- |
| Maelstrom | [`ff30d33220ecf2821a07a68cd18cdab195f32dd3`](https://github.com/Mahkrab/Maelstrom/commit/ff30d33220ecf2821a07a68cd18cdab195f32dd3) |
| EPQ | [`7631b3acf4a6a873d3d42d8eae0f50b62266f004`](https://github.com/Mahkrab/EPQ/commit/7631b3acf4a6a873d3d42d8eae0f50b62266f004) |

The EPQ checkpoint pins that exact Maelstrom commit. It records 11,630 previously
untracked evidence, documentation and tooling files. Most of the 11,632 untracked
paths were deliberate benchmark captures, including 4,427 under the render
recovery directory alone. The Maelstrom Cargo target tree held roughly 52 GiB
and was already ignored. The repository contained one Maelstrom submodule.
The checkpoint preserves raw files, manifests, rejected work and the existing
deletion of the tracked `output.mp4`. GitHub accepted the checkpoint and warned
that nine comparative-PBF captures exceed its recommended 50 MiB file size.

The two untracked ELF executables left after checkpointing were loose extractions
in `render-preparation-v1/recovery/failed-cache-reuse/`. Both matched their
committed gzip counterparts after decompression, with SHA-256
`a9929cdb881b98c416a65f75f5c8cefdfd577c420dc7083fd64f53d521918d01`.
Only those loose copies were removed. EPQ now explicitly ignores its Ruff cache
and the comparative project's virtual environment. One recursive Cargo target
rule in Maelstrom covers the three previous equivalents. The local instruction
files and historic archive directory remain in their existing locations.

## Architecture and implementation

```text
Maelstrom/
  build.rs             Cargo entry point
  build_support/       Bundled inputs, source identity and CUDA tool invocation
  native/
    abi/               Shared native record layouts
    host/              Driver table and context resources
    bridge.cpp         Transfers, stage submission, completion and acceptance
    kernels.cu         Single PTX translation unit
    device/            Solver, neighbour indexing, sorting and observation kernels
  src/
    fluid/             Validated parameters and ordered Jacobi passes
    simulation/        Accepted state and timestep orchestration
    cuda/solver/       ABI settings and checked storage/layout calculations
    cli/               Command dispatch and shared cancellation flag setup
  tests/native/        CMake/Ninja driver tests and attribution tools
```

Rust retains the public `fluid` paths and the scalar CPU reference. Moving
parameters and Jacobi code separates configuration validation from pass execution.
The CUDA layout module owns the 160-byte settings mirror and checked storage
arithmetic. Its test-only compact-grid limit stays visible to the existing fixture.
CUDA source moves preserve the single translation unit. Host code still loads the
Driver API dynamically, owns its context resources and submits the same operations.
The fake driver tests still include the production bridge so injected faults
exercise its actual ownership and completion paths.

Cargo still builds the application, including the optional native bridge and PTX.
The identity module hashes sorted relative paths and length-delimited contents.
Directory watches cover additions and per-file watches cover edits, making the
separate fixed list of CUDA headers redundant. CMake finds toolkit headers for the
stand-alone C++ tests and attribution tools. Its Release test target keeps the
assertions active. [Cargo build scripts](https://doc.rust-lang.org/cargo/reference/build-scripts.html)
[CMake 3.28 FindCUDAToolkit](https://cmake.org/cmake/help/v3.28/module/FindCUDAToolkit.html)

The CLI shares Ctrl-C registration while keeping each command's registration
point and error mapping. Cached and live view branches use one source for
presentation overrides. The CPU-only control reproduced an incorrect test
expectation for viewer-only validation. The updated test checks the viewer
usage error, the headless feature error and rejection of an invalid playback
mode in both builds. The stand-alone CUDA collector now requires one JSON
sample per child, so a successful process with no output cannot silently
leave a gap in the measurement set.

The graphics upload comparison uses fixed four-byte groups to express the
existing byte equality check directly. This also clears the Rust 1.100
Clippy diagnostic on that code path.

Production documentation links follow the moved CUDA sources. Historical
instrumentation belongs to its recorded source exports, including the
neighbour attribution and timestep trace tools. The refactor preserves their
inputs and evidence. A rerun of those experiments should use the revisions and
patches named by their own records.

## Commenting and review

The standard was derived from Vayu's live Rust source in the neighbouring NEA
repository, including `src/client.rs` and `src/profile/store.rs`. Module
comments state purpose and ownership. Public documentation gives input and output
contracts and meaningful errors. Inline comments explain a numerical ordering,
resource lifetime or other decision the implementation alone does not make clear.
The edits use British English and describe equations with units where these
help the reader follow actual solver expressions.

The CPU explanations connect Poly6 weights, Spiky directions and the relaxed
constraint multiplier to the checked arithmetic. CUDA explanations cover stable
identity order, packed diagnostics, complete warp participation, context-owned
pinned memory and the exclusive Rust borrow of completed transfers. The
application, viewer, cache, export and playback explanations identify where work
is accepted, stored or presented. Existing comments that already describe
their contracts were kept. The original paper supplies the model vocabulary
while Maelstrom's numerical contracts own its actual policies.<sup><a href="#ref-s004">S004</a></sup>

The host resource review checked the pinned allocation lifetime against the
CUDA API. Context destruction releases the bridge's `cuMemAllocHost`
allocations, and the private stream's default flag maintains the legacy stream
dependency used by the upload path. The completed staging slices are aligned,
initialised ranges bounded by checked lengths. Their lifetime is tied to the
exclusive context borrow. [Rust slice requirements](https://doc.rust-lang.org/std/slice/fn.from_raw_parts.html#safety)
[CUDA 13.3 context management](https://docs.nvidia.com/cuda/archive/13.3.0/cuda-driver-api/group__CUDA__CTX.html)
[CUDA 13.3 stream synchronisation](https://docs.nvidia.com/cuda/archive/13.3.0/cuda-driver-api/stream-sync-behavior.html)

| Agent model | Contributions |
| --- | --- |
| GPT-6.1 Terra, medium | CPU audit, fluid extraction and numerical comments, validation coverage audit, independent CUDA review |
| GPT-6.1 Terra, high | CUDA audit, Rust CUDA layout split and safety comments, independent CPU and CLI review |
| GPT-6 Luna, medium | Hygiene investigation, NEA standard, benchmark and test comments, consistency review |
| GPT-6 Luna, medium | Application audit, CLI cleanup, feature-aware regression and application comments |

The coordinating agent managed the checkpoints, native and build changes,
integration, matched measurements and verification. No model substitutions
were required. Astra was not used.

## Verification and measurements

The acceptance criterion for the same backend, workload and numerical policy
was exact accepted state and diagnostic agreement. The existing independent
CPU/GPU oracle fixtures retain their own component tolerances, including the
asymmetric step's 5 µm position limit and its timestep-scaled velocity limit.
These fixture limits are specific to their independent comparisons. The
[performance assessment](performance-assessment.md) governs the interpretation
of paired timing variability.

The primary WSL2 PC used a Ryzen 9 7900X, NVIDIA RTX 4070, driver 610.88,
CUDA 13.3.73, GCC 13.3.0 and Rust 1.96.0. Both variants use locked release
builds from separate source exports and target directories, with compute_89
PTX, contraction disabled, denormals retained, and precise division and square
root. No build, other simulation or sanitizer ran concurrently with the
ordinary measurements. The collected solver clocks and complete CLI clocks
have different boundaries.

The standalone step comparisons use five alternating pairs per workload after
three repeated baseline processes. Evolved scene probes advance 240 steps,
warm for five further steps and time 30. The lattice probes warm for five steps
and time 20. The complete CLI comparison uses three pairs after separate full
warm-up invocations. CLI runs use 120 steps on the 1,728-particle CPU scene and
720 steps on the 110,592-particle impact scene. These are all new simulations
with fixed inputs. Default CUDA layout is automatic. A separate dense lattice
workload exercises the opt-in neighbour-then-owner multiplier order in both
variants.

### Serial regression and correction

The first structural comparison had exact state and diagnostic outputs but
increased the median serial step from 22.39 to 26.29 ms at 1,728 particles.
Separate stage profiling put most of the increase in Jacobi, where the
median rose from 18.98 to 22.70 ms. Restoring the Jacobi and helper functions
to one module recovered only part of the loss. Restoring both CPU modules
also left a slowdown, so source placement alone was insufficient.

An independent review identified calls to Poly6 in the generated density
and correction paths that had been inlined in the control. A Poly6-only
inlining hint recovered the serial screen (22.45 to 22.30 ms). Hinting both
Poly6 and Spiky reduced the screen from 22.45 to 16.94 ms across three pairs.
The compared state remained exact. The delivered revision retains both
hints because they preserve the split and improve the serial workload. They
guide the compiler without changing the release profile. [Rust code generation attributes](https://doc.rust-lang.org/reference/attributes/codegen.html#the-inline-attribute)

Two hardware fixtures initially exposed differences in the CPU and CUDA
correction vectors after inlining. At a radius of 0.2 m, Rust 1.96 folded the
literal ninth power to binary32 `35097060`. The runtime calculation and CUDA's
explicit multiplication tree yield `35097062`. The sixth power also differed.
The delivered CPU expressions use the existing CUDA multiplication order
for the fixed exponents and keep their original finite-result checks. A
one-million-word deterministic probe matched those expressions against the
control compiler's runtime powers over the sampled finite inputs. The CPU
regression test distinguishes literal and runtime inputs, and both original
hardware fixtures pass with their exact assertions.

### Delivered timings

Each step time and P95 below is the median of the process-level statistics.
Speedup is the median control-to-delivered ratio of the matched step medians,
with the full paired range in parentheses. The spread includes run-order and
system variation.

| Workload | Control ms | Delivered ms | P95 ms, control → delivered | Paired speedup and range |
| --- | ---: | ---: | ---: | ---: |
| CUDA evolved, 8,000 | 1.640 | 1.638 | 1.697 → 1.693 | 1.001× (0.996–1.001) |
| CUDA evolved, 110,592 | 6.972 | 6.969 | 7.159 → 7.185 | 0.999× (0.996–1.003) |
| CUDA dense, 262,144 | 12.304 | 12.331 | 15.851 → 15.855 | 0.998× (0.991–1.004) |
| CUDA sparse, 262,144 | 3.552 | 3.512 | 3.654 → 3.589 | 1.000× (0.992–1.012) |
| CUDA dense, 1,048,576 | 55.416 | 55.493 | 62.816 → 62.973 | 0.998× (0.991–1.005) |
| CUDA alternate multiplier, 262,144 | 11.630 | 11.647 | 15.022 → 14.959 | 1.001× (0.996–1.005) |
| Serial CLI, 1,728 | 22.488 | 17.654 | 23.753 → 18.793 | 1.274× (1.273–1.274) |
| Threaded CLI, 1,728 | 15.785 | 15.625 | 17.698 → 17.242 | 1.010× (1.004–1.026) |
| CUDA impact CLI, 110,592 | 5.194 | 5.203 | 6.719 → 6.707 | 0.998× (0.997–0.998) |

The serial scene's full solver time dropped from 2.694 to 2.119 s, or about
77,000 to 97,900 particle updates per second. Complete CLI wall time fell
from 2.719 to 2.168 s. The threaded scene's solver and complete CLI medians
were 1.916 to 1.879 s and 1.967 to 1.917 s respectively. The CUDA impact
solver medians were 3.836 and 3.840 s. Both complete CLI medians were
4.372 s to three decimal places. The observed CUDA differences were small
across all measured sizes. PTX and the native host bridge object matched
the control byte-for-byte.

Additional three-pair CPU checks found serial median step times of 0.630 to
0.477 ms at 64 particles and 98.986 to 78.734 ms at 8,000 particles. The
8,000-particle threaded case fell from 39.185 to 37.022 ms.

All timed workloads matched their same-backend control state and diagnostic
hashes. CLI comparisons include every accepted step's CFL diagnostic and the
final snapshot. The scene and lattice probes hash the measured diagnostics
and the accepted endpoint. The impact endpoint audit found finite positions
and velocities for all 110,592 particles, non-negative distances to all six
planes and 550 CFL-warning steps in both variants. This checks the endpoint
and the observed warning sequence. It leaves intermediate penetration and
large-scene physical quality outside that audit.

[Machine-readable measurements and receipts](assets/code-quality-v1/README.md)

### Build, correctness and resource checks

- The CPU-only release suite passed 326 tests, with two resource tests
  ignored. The CUDA and viewer release suite passed 400 tests in its default
  selection. Explicit runs then passed all 59 CUDA library tests, both
  ten-test public CUDA runs for automatic and forced sorted operation, and
  the 29-test effects and application-worker selection. The checks overlap.
- Formatting, Cargo check, strict Clippy and Rustdoc checks passed. Software
  Vulkan and CUDA snapshot rendering passed on the primary PC. The local
  five-test viewer cache run also passed with software graphics and FFmpeg.
  CMake/Ninja built the standalone tools and CTest passed the bridge fault
  fixture. Both moved CUDA experiment entry points compiled.
- Native AddressSanitizer and UndefinedBehaviorSanitizer passed. CUDA
  memcheck for invalid accesses, racecheck, synccheck and initcheck reported
  zero errors on the selected fixtures. The separate full leak-report mode
  returned 97 on control and delivery. Both reports listed 2,244,312 bytes
  in 536 allocations at context destruction. CUDA documents context
  ownership of these allocations. The identical result is a retained
  teardown diagnostic. [Compute Sanitizer leak reporting](https://docs.nvidia.com/compute-sanitizer/ComputeSanitizer/#leak-checking)
- The 64-particle CUDA audit matched density data exactly at steps 0, 1 and
  120. At step 120 the mean relative error was 0.0930 and the maximum 0.2387
  in both builds. The first delivery attempt selected a CPU-only executable
  left by the feature tests. The recorded rerun rebuilt the CUDA executable,
  repeated the audit and verified the executable identity.
- Separate native attribution at 262,144 particles recorded 8 bytes of
  device-to-host discovery traffic and zero host-to-device discovery bytes
  in the timed discovery path. Dense grid and forced sort reserved 109.9 MB
  and 124.3 MB of device storage respectively. Their medians for complete
  discovery were 6.055 and 6.915 ms. These are diagnostic component
  observations outside the application timings.

## Limitations

The investigation deferred CPU scratch-storage reuse and numerical loop changes.
They could affect allocations, arithmetic, error precedence or speed and need
their own profile and qualification. Two pre-existing error messages describe
positive values where their validators also admit zero. The current checks
bound regression claims to the specified workloads, supported hardware and
recorded configurations.

## Delivery

The delivered Maelstrom revision is
[`8894358a18282966c25493a225f6854fb9dd3604`](https://github.com/Mahkrab/Maelstrom/commit/8894358a18282966c25493a225f6854fb9dd3604).
EPQ records it as the submodule commit. Both repositories use the dedicated
`phase/05-04-code-quality` branch with annotated phase start and end tags.

## References used

<a name="ref-s004"></a> **S004** — Macklin and Müller (2013), *Position Based Fluids*.
[Source record](/docs/research/sources/004-macklin-muller-position-based-fluids.md).
