# Final status

Decision: Reject. The verified persistent recovery campaign is complete. Read
README.md, decision.md, results.md, tests.md and final-audit.json for the final
record. Production remains unchanged. The notes below are historical handoffs;
their paused status, temporary paths and earlier derived measurements are
superseded and are not final qualification evidence.

---

# Latest recovery state (supersedes earlier pause handoff below)

User restored SSH/WSL. Both local and remote /tmp experiment directories were lost.
User confirmed no manual preservation. Local source archives, baseline CSV, test logs,
693/231 byte/pixel records and derived confirmation-progress records survived in repo.
Do NOT present lost pre-restart raw viewer data as audited final evidence.

Persistent work roots now:
- local /home/mahkrab/.local/share/maelstrom-experiments/render-preparation-v1-recovery
- PC /home/oliver/.local/share/maelstrom-experiments/render-preparation-v1-recovery
- PC evidence is <PC root>/evidence; local mirrored raw files are assets/render-preparation-v1/recovery/.

Exact control/candidate restored from archived delivered files, d9/e3 fingerprints verified.
NO production or Git/history changes. Original candidate strategy unchanged.

Critical recovery cache fault: copying Cargo targets caused candidate to reuse control
executable despite separate directories. Captured identical SHA/control fingerprint.
Affected initial recovery attempt is preserved under recovery/failed-cache-reuse/ (remote
has full archive; local copied too). cargo clean -p removed zero files due copied package
identity; that failed correction is under failed-clean-by-package-id/ remotely. Need copy
it locally at a safe between-campaign point. NO data from those attempts is qualification.

recovery_build.py now explicitly removes only owned Maelstrom package artefacts from
.fingerprint/build/deps/examples/incremental inside each independent target, then rebuilds.
It checks every main executable contains its OWN current source fingerprint, and control/
candidate main SHA differ. This succeeded at16:34 UTC; native/WGSL/PTX match (1451970e...).
Earlier pre-restart derived five-pair loss remains preserved historical evidence, but raw
files/executable bindings were lost. FINAL decision must use fully bound new raw campaign;
do not force Reject merely because the earlier handoff called it established. If new 1M
loss repeats, reject per conditional stop. If it does not, collect remaining five pairs of
each 4M case before any Retain decision. Prior inconsistent/unverified evidence must be
reported honestly, not silently discarded or pooled.

Active pipeline: local functions exec session98777 runs run_mirrored.py recovery_campaign.py.
Remote pipeline waits for builds-complete (now passed) and runs screen30, final normal1M10,
solver guards150+30, diagnostic viewer30, GPU8, resource8, offscreen pair, legacy pixel/motion
checks, summaries, exact check fixtures and vertex unit, final identity capture. It does NOT
collect extra final4M pairs automatically; add those via collect.py final --resume --case
normal:4194304 / dense:4194304 / sparse:4194304 if necessary for a Retain contender.
Other completed build exec session65382 may be polled for final status.

run_mirrored.py drives PC stdout. collect.py/solver collectors emit READY after a process
ends, wait for .mirrored acknowledgement. Local wrapper rsyncs closed files, checks every
SHA and length against remote manifest, saves *.mirror.json, then acknowledges. Thus no
network copy overlaps viewer/solver timing. Ack timeout300s, data on persistent PC disk.
Local tool stdout shows READY/MIRRORED. Poll with write_stdin every <=60s and send concise
updates. Do not start other GPU processes or builds concurrently.

Original delivered docs/readme currently describe pre-restart working rejection and missing
SSH; update final reports to include loss, cache fault, and verified recovery data. Old
WORKING-STATE below has many still-useful commands but paths/decision assumptions are stale.

Final report/audit needs adapt to data root recovery/, source identity file there, ordinary
modes screen/final. There should be no screen-repair in new campaign because external close
now starts after actual X11 window. Existing incomplete old dense4M row was lost; preserve
its recorded failure in prose. Final five normal1M recovery raw values must be reported
separately from confirmation-progress (pre-restart derived, unbound after loss).
Use rsync -a --update when pulling whole PC evidence so older remote scripts/docs cannot
replace newer local files; upload selected code files only, never stale local raw/logs.

# Working handoff (investigation still active)

User requested one measured CPU render-preparation candidate, independent source/targets,
no production changes unless retained, no Git/history operations. All work is authorised;
no confirmation is needed to finish. User has just said they will restore SSH/WSL after
port 22 became unreachable. Keep working when connectivity returns.

## Established decision and preservation

- Candidate is **Reject**: five complete ordinary normal-1M pairs show median C/T
  redraw ratio 2.09879515893808, but candidate/control accepted-step-advancement
  ratio 0.944166040760322 (5.583395923967805% loss), all five losses 5.38–6.14%.
  Controls 15.75477–15.82015 steps/s; candidates 14.84848–14.94269. Within-variant
  variation is much smaller. Do not implement a second strategy or install this one.
- `confirmation-progress.json` contains exact progress-tool values recovered locally;
  these are derived progress observations, not substitutes for remote raw frame CSVs.
- Production remains clean a8bba43415de4016be35df526fa8ba96427f9085, fingerprint
  d9fcfcd08e0f9ab122ef664963ae751a2174e58bc9aa8b2ee980c44705e76662.
  `preservation-audit.json` verifies both HEADs/branches/refs/index/staged/old tracked
  diffs and parent gitlink unchanged. Parent HEAD 97ac1849ff4934ca30265371f3a686fb666c854d;
  indexed gitlink 0fb28ca0548198f826965ada39b9ce4019390d05. Preserve existing parent edits.
- Candidate fingerprint e3b039f34f0f3caec9bd01f306b71bb88e3bce87028ae5c947ca3b3b2d230dac.
  Only candidate src/render/gpu.rs and new tests/render_preparation.rs differ.
  `implementation.patch`, candidate-source.tar.gz and control-source.tar.gz are local.
- Strategy: borrow &[f32] as exact native &[u8] in draw's make_buffer, removing encoded
  Vec and traversal for centres/boundary/overlay. No transform/colour/fallback changes,
  no persistent scratch. Private unsafe helper with padding/lifetime proof. No CUDA edits.

## Workspaces and completed measurements

Local work copies: /tmp/maelstrom-render-preparation-v1/{control,candidate,attribution,
attribution-viewer,control-diagnostic,candidate-diagnostic,control-resource,candidate-resource,
control-check,candidate-check,control-guard,candidate-guard}.
Remote PC same root, evidence in /tmp/maelstrom-render-preparation-v1/evidence.
Remote targets are sibling <variant>-target; ordinary control/candidate are untouched
by profiling. Independent target directories were copied with cp -a --reflink=auto.

- Fresh diagnostic baseline normal4M: centre median 70.719988ms, encoding37.6418245ms,
  buffer API6.265262ms, redraw136.796891ms. Centre reserve0.031813ms / byte reserve0.014111ms.
  baseline/ is local. Separate staged replay log is local; extra arrays alter traffic,
  so do not add its substage times or claim production arithmetic attribution from them.
- Remote ordinary screen/: all 30 processes (15 cases × 2) completed. Normal/dense/sparse
  each 65K/262K/1M/2M/4M. Windows [10,40) small, [15,80) >=2M. External normal X11 close.
- Remote final/: exactly 10 processes, five alternating normal1M pairs, completed.
  Conditional rejection stop was recorded in qualification-plan.md BEFORE these pairs.
  Remaining 30 retention-only final 4M processes are intentionally unexecuted after failure.
- IMPORTANT: raw-window audit found ONLY screen/dense-4194304-0-candidate incomplete:
  its profile ended at56.029767022s, before80s, due counting process setup in external
  90s close. All final normal1M windows complete. Old dense4M partial pair must remain
  preserved/unqualified. Need one corrected fresh dense4M pair in screen-repair/.
- Local collect.py and close_window.py are corrected: --probe waits for actual X11
  window, then closes after45/90 active seconds. Mode screen-repair plus --case dense:4194304.
  Viewer/protocol/candidate unchanged; only termination after measurement is corrected.
  Correction upload and launch DID NOT OCCUR because SSH failed. No repaired runs yet.
- Local viewer_report.py now retains incomplete raw records with qualified_window=false,
  supports screen-repair separately, never pools it with original partial pair. It must
  be uploaded. Old remote report still asserts on incomplete run.
- Local qualification-coverage.json was NOT created (report/transfer attempts failed).
  Create after retrieving raw summary: expected_final_processes=10, final_cases normal1M,
  expected_repair_processes=2, omitted_final_processes=30 with rejection reason.

## Verification already completed

Logs are local (some latest PC native logs may need update). Strict fmt/Clippy cuda,viewer
passed. Local CPU/viewer 393passed/26ignored, no failures. PC cuda,viewer full398passed/83ignored.
CUDA library50 per grid/sort policy; public boundary/execution10 per policy. Selected graphics4,
analytic2, export4, cache+video5 all passed. Native Driver tests and ASan/UBSan passed.
Control/candidate check copies passed one fixture test each: 693 exact vertex payload records,
231 exact same-device RGBA records. Candidate check also asserts every actual payload against
old encoder. No cross-GPU/padding tolerance. Existing two larger legacy opt-in image/motion tests
are scheduled but not yet executed. No Compute Sanitizer campaign needed for this host change.

## Remote state at disconnect and recovery

A premature finish_diagnostics.py launch began builds before report failure was noticed.
Root PID75307 and child cargo/rustc were stopped; final check showed no cargo/rustc remaining.
It never reached solver guards or graphics measurement. Preserve interrupted *-final-build.log
files before rerunning, do not overwrite failed logs. Corrected repair launch failed to connect.
No intentional benchmark should still be running; check owned processes on reconnection.

Tailscale Windows host pings via DERP, SSH22 times out from Linux / denied before auth in
Windows. Local eth0 MTU1180 and wsl-tailscale-mtu.service are healthy. No network config changed.
User is restoring SSH/WSL. Use ssh -o BatchMode=yes -o ConnectTimeout=8; avoid long defaults.
Windows Tailscale CLI /mnt/c/Program Files/Tailscale/tailscale.exe. No Linux tailscale command.

## Remaining execution (serial; no build/profile/sanitizer overlap with ordinary timing)

1. Restore bounded SSH, verify remote evidence survived. Retrieve completed raw data safely.
   Use rsync -a --update PC:evidence/ local package to avoid overwriting newer local scripts/docs
   with old remote versions. Upload selected latest code files only, not stale local logs/raw.
2. Upload current collect.py, close_window.py, viewer_report.py and run corrected pair:
   python3 evidence/collect.py screen-repair --case dense:4194304
   Preserve any failed attempt folder instead of overwriting. Check first profile row <=15 and
   last >=80, actual drawable960x540 in window probe, both successful exits. Existing valid
   screening pairs stay separate. Do not rerun normal1M to chase a different result.
3. Regenerate viewer_report.py from raw; compare final five pair values against recovery JSON.
   Create qualification-coverage.json describing rejection stop and technical dense repair.
4. Upload latest finish_diagnostics.py, capture_identities.py, allocation_probe.rs,
   memory_report.py, diagnostic_report.py, solver_guards.py, solver_pairs.py, offscreen.py,
   legacy_pixels.py, inputs/legacy-inputs as needed. Source diagnostic/resource model.rs copies
   have a one-time PROFILE fitted_camera hook (local files are authoritative); sync those.
5. Run finish_diagnostics.py serially. It builds control/candidate diagnostic and resource
   sources, records identities, runs 150 ordinary solver guards, 30 evolved guards, then
   full diagnostic viewer matrix (45/90s same windows), GPU probes8×30s, resource8×30s,
   ordinary offscreen pair and existing legacy image/motion tests, then summaries. About1h.
   Resource final module delegates System.realloc, records allocation/free/realloc separately,
   copies bounded TLS record to stack BEFORE logging to avoid allocator reentry aliasing.
6. capture_identities.py distinguishes attribution-viewer (pre-appended staged module, matching
   baseline executable source fingerprint) from attribution (later staged library-test source).
   The pre-append source is reconstructed ONLY by removing our known appended test module,
   never from old production/rejected CUDA source. Verify embedded fingerprint for baseline
   and ordinary executables; all PTX/native/shaders must match. Old initial PTX hash already
   proved identical:1451970eb82876fba1f93500d391f44ee97e698f826e3c127b8c3bcbf19d7c4f.
7. Guard wrapper manifests/locks live sibling control-guard/candidate-guard; retain them under
   evidence/harnesses at end. They use delivered Cargo.lock plus wrapper package and --locked.
   Initial unpinned attempt is preserved failed-attempts/ and never ran. Check shared versions.
8. Finish raw/derived report, memory/test/clock/source audits. final_audit.py needs small
   adaptation for screen-repair2 and preserved invalid original row. It already supports
   conditional expected_final_processes from coverage; root=r.parents[4] is correct locally.
   Archive final profiling sources/instrument patches and environment/build flags if needed.
9. Write README.md/results.md/decision.md and new performance-render-preparation.md assessment.
   No production maintenance doc is needed because rejected. Seal retained files/checksums.
10. Run preservation.py/final_audit.py; production d9 clean, all original files/refs/index/user
    edits/gitlink unchanged. No commit/push/branch/tag/reset/history operation ever authorised.
11. Final answer starts exactly Decision: Reject. Explain 2.099x redraw benefit vs5.583% step
    loss, byte/pixel exactness, resources, guards/tests, skipped final4M repetitions and any
    unexecuted scopes. No visible-FPS/GPU-upload/photon-latency claims or summed overlapping times.

Memory was used for prior process guidance and network diagnosis. Final memory citation must
include MEMORY.md:17-26 (thread01a1d5aa-557f-7d23-94fc-faa045385d02), MEMORY.md:894-910 and
rollout_summaries/2026-10-15T17-47-41-Ua6b-fix_ssh_pc_wsl_tailscale_mtu_black_hole.md:1-19
(thread01a140ad-4ddd-7541-b07f-06af80813ef7). These are historical guidance; current source/MTU
facts were verified live. Do not update memory unless user explicitly asks.
