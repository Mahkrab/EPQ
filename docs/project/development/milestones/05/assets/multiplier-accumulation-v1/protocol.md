# Neighbour-then-owner multiplier policy: prospective protocol

The next recommendation in the CUDA architecture review changes the squared-gradient
reduction order. Implement `neighbours_then_owner_v1` as an opt-in, recorded numerical
policy on CPU and CUDA; preserve `ordered` and historical record identities by default.
Density, owner-direction and correction reductions retain ascending stable identity.
Neighbour norms accumulate in that same order, followed by the owner norm. Retain
global geometry-error precedence, finite checks, immutable Jacobi inputs and acceptance.
No timestep, iteration, neighbour, pressure or correction-scale setting changes.

Freeze the delivered spatial-layout working tree as an independent control before
editing. Use separate exports/targets on primary `ssh pc`; verify source and executable
identities. Qualification includes independent scalar/norm examples, CPU/CUDA stage
comparison for the new order, all supported block sizes, both spatial indices/layouts,
empty/coincident/tail rows, cancellation/retry and geometry-error priority. Existing
default-policy regression checks remain unchanged. Use sanitizers on affected paths.

Before final timing, screen complete evolved steps at 8K, 110592, 1M and 4M particles.
Use the preceding layout experiment's inputs and evolution prefixes (600 steps for
small/110592, 123 for large), five warm-ups and twelve measured complete steps. If
useful, collect five alternating process pairs per size, with identical inputs except
the new policy. Include an initial-lattice case and a sparse fallback. Separately
compare three pairs of the full three-second/720-step large-impact CLI run. Preserve
every requested observation, failure and warning; do not require state identity
between different policies. Verify unchanged-policy identity against the frozen control.

Profile separately to attribute multiplier work. Audit sampled current geometry in
binary64 independently: compression distribution, separation/coincidences, occupied
volume, collisions and energy, alongside trajectory differences. Rounding may diverge
over time; do not mistake that for exact regression or certify quality from density
alone. Measure ordinary complete steps and complete CLI separately from audits,
profiling and presentation. No live-viewer/FPS claim is planned. Retain only on a
written performance/numerical/maintenance assessment; do not promote the policy to a
default without separate qualification and an explicit decision.

Final timing plan: five alternating pairs at 8K/110592/1M/4M evolved particles and
262144 normal/sparse initial-lattice particles. One separate pair per case checks
the final executable's ordered policy against the frozen control, including exact
state/diagnostics. A preliminary one-pair screen uses source `94e3fa74...`; final
source `c58abce0...` additionally fixes configuration comparison identity and asserts
the private ABI field offset. These identities remain separate. Audit the four
existing holdouts (slope-slide, shallow-tank, two-blocks, large-impact) for five
simulated seconds, saving actual production accepted observations every half second.
Use the existing binary64 current-position auditor and separately inspect every
plane. Full 617-step Nsight Systems captures of the 110592 scene verify the launch
sequence, with the final twelve steps used for device attribution. They follow
ordinary timing, never run concurrently with it and do not replace its clocks.
