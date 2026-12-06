# Preserved diagnostic/development attempts

- Initial capture script walked/hashes every tracked EPQ artefact; it was interrupted
  before producing a source archive. The corrected capture records all Git/index
  content and hashes the existing changed tracked files. Untouched Maelstrom is
  archived from delivered tracked files. Both setup scripts are retained.
- The first remote rsync attempted to create a nested destination before its parent
  existed. No remote source or measurement was created; the directory was then made.
- `baseline-build-not-ready-attempt/` and its progress log retain an attempted viewer
  launch before the initial executable existed. It never ran the viewer and is not
  timing evidence. The actual complete baseline ran after build completion.
- The initial fixture harness used an unsupported digest LowerHex formatter and the
  older wgpu pop_error_scope method. Initial source/build log are retained; the
  corrected harness uses explicit hex bytes and ErrorScopeGuard::pop.
- The first standalone evolved-state harness build lacked a copied lockfile and
  resolved newer cached transitive versions. It was stopped before executing any
  solver run. Its lockfile/build log are retained under failed-attempts/. Final
  harnesses use the delivered lockfile plus their local wrapper package entry and
  build with --locked. Ordinary delivered executables were never rebuilt from that
  harness lock. Shared dependency identities are checked independently.
- Initial resource-probe sources counted allocations in Graphics::draw only. Before
  running any resource campaign, scope was corrected to the entire viewer redraw,
  with per-thread events and process-wide requested-byte high-water. The initial
  identities/build logs are preserved separately; ordinary timing never links this
  allocator. No resource samples from the earlier scope are pooled.

None of these attempts is evidence for a viewer speedup. No rejected CUDA fill
scheduling source or experiment was used as an implementation starting point.
- Resource-probe review before its first execution added direct System::realloc
  delegation and separate reallocation sizes/counts. It also ended the mutable
  TLS event-buffer borrow before formatting any log, because formatting can
  re-enter the allocator. The final probe copies its bounded event record to the
  stack after disabling capture, then formats it. The superseded source is retained
  in superseded-instrumentation/; no resource observations came from it.
- The original attribution viewer executable was built before a staged-replay
  test module was appended to that profiling source. attribution-viewer/ preserves
  the exact pre-append viewer source by removing that known appended test block;
  its source fingerprint is checked against the executable's embedded fingerprint.
  attribution/ retains the subsequent staged-replay source. These are profiling
  versions, not reconstructions of production or the rejected CUDA experiment.

## Interruption and recovery

- The first ordinary campaign's dense4M candidate profile ended at56.029767022s,
  before its80s qualification endpoint. External close had counted process setup.
  The final repeat waits for the actual X11 window before the45/90s lifetime.
  Scene, scheduler and measurement windows are unchanged. The original incomplete
  raw file was subsequently lost; its observed failure remains recorded here.
- SSH became unavailable; the user restarted WSL and both `/tmp` experiment roots
  disappeared. The user confirmed no manual backup. Source archives, baseline raw
  data and test/byte/pixel logs already copied into this package survived; original
  ordinary raw windows and executables did not. `confirmation-progress*.json` are
  surviving derived observations, not reconstructed raw evidence. Their original
  5.583396% loss is excluded from the final repeat. Persistent work roots and
  hash-verified closed-process mirrors replaced temporary storage.
- Copied Cargo targets reused the control executable in the first recovery attempt.
  Same executable SHA and embedded control fingerprint exposed the error. Full
  affected evidence is preserved under `recovery/failed-cache-reuse/`. A subsequent
  `cargo clean -p maelstrom` removed zero files because copied package metadata used
  another source identity; `failed-clean-by-package-id/` preserves this attempt.
  Explicit removal of owned Maelstrom package artefacts followed by rebuild fixed
  the issue. All six final main binaries embed their own source fingerprint, and
  control/candidate ordinary SHAs differ. No invalid attempt supplies final timings.
- The late check-target copy similarly reused an ordinary library: both fixture
  runs passed231 image comparisons but emitted zero VERTEX records. These logs and
  executables are retained in `recovery/failed-check-library-cache/`. The explicit
  serial package purge/rebuild in `repeat_exact_checks.py` restores instrumentation.
  Final byte evidence requires693 actual records per variant, in exact order;
  matching images alone are not accepted as vertex-byte proof.

These are instrumentation/build/storage corrections to one unchanged candidate,
not additional optimisation strategies or resampling to obtain a favourable result.
