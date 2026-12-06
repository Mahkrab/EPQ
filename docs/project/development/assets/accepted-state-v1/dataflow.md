# Pre-edit acceptance map

Inspected clean Maelstrom b495255e834946aeed18edb70c27e131e82a69be.

Simulation::step_inner validates immutable accepted input, checks counter overflow,
then CudaSolver::step writes private working device vectors. Accepted device slots
0/1 survive; working slots 2/3 contain projected positions/final velocities. Other
persistent slots hold solver scratch, neighbours, index, summaries and diagnostics.
Each checked operation/group drains the private stream and reads the mapped diagnostic
mirror. Velocity reconstruction (24), optional vorticity (16,17,15) and XSPH (14,15)
are included in the broad acceptance stage. They retain Checked and cancellation polls.

Context::download allocates an exact Vec, initializes it, then calls storage action 2.
solver_call HostAccess pushes context, completes pending stream work, calls synchronous
cuMemcpyDtoH_v2, then pops context. Position slot 2 downloads 12*N bytes; velocity slot 3
downloads 12*N+16 bytes for nonempty input (includes containment trailer). No identities
are downloaded. Earlier summary/CSR-total observations are separate from final acceptance.
Successful checked velocity operations already drained the queue before these copies.
The diagnostic-only native timer separates the explicit pre-copy completion from the
copy call; Nsight traces check API/device timing rather than calling that wait copy time.

Rust packs a fresh Vec<Particle> using existing host identities, positions and velocity
bit conversions. Position staging is consumed/dropped during extend; velocity staging
is borrowed and drops on returning. Simulation validates ascending identities and finite
position/velocity in particle order; if the trailer flags containment it runs the original
particle/plane check preserving error order. Final cancellation precedes cuda.accept.
Native promotion swaps device slot 0/2 and 1/3 pointers/capacities without Driver calls.
Simulation assigns a new Snapshot and drops the old particle allocation before marking
Acceptance. There is no fallible work between successful device promotion and host commit.

Errors/predicate panic before promotion leave accepted host and device states intact.
Uncertain Driver execution poisons resources; recoverable allocation failure drains earlier
work and preserves retry. No borrowed host pointer escapes synchronous storage calls.

Snapshot::particles and Simulation::snapshot return immediate infallible immutable borrows;
Snapshot::clone makes an independent host checkpoint. Therefore lazy GPU materialisation
would change public behaviour. application/worker clones accepted snapshots into Arc for
observations. viewer/model and viewer/mod pass accepted host slices to render/gpu FrameInput;
the renderer packs its own GPU instance buffer. Export captures host SnapshotRecord after
steps, offscreen/video and cached viewer convert observations into their own particles.
Headless callers/tests also inspect snapshots directly. Rendering, observation clones,
serialization and hashing are outside complete step timing and remain separate consumers.
No rendering adjustment is required or authorised by this experiment.

Pre-selection observation (instrumented primary PC, 5 warm-up/12 samples, 4,194,304 normal):
position staging initialization 26.59 ms; velocity initialization 26.33 ms;
D2H calls 5.24/5.10 ms; packing plus position destruction 76.93 ms;
validation 5.01 ms; old snapshot destruction 13.49 ms; outer acceptance 165.73 ms.
These are individual medians, not an additive wall attribution. Raw per-step intervals
are retained to reconcile nested/serial intervals. Allocation reservation itself is ~0.03 ms.
The first-touch/initialisation and packing/free costs justify testing reusable host storage;
pinned memory, lazy snapshots and additional GPU validation are not the first target.
