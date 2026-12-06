# Maelstrom Phase 12 energy-consistent overlap repair

**Reject the tested repair for trajectory qualification.** A narrow, history-directed repair separated the captured corner pair with far less disturbance to density than the Phase 11 half-spacing solve. Subtracting the repair from velocity reconstruction increased the pair's kinetic energy in the captured case. An inelastic velocity projection removed that energy, but did not explain how the centres arrived at their repaired positions. Over consecutive steps the original wall loading repeatedly erased separation. The perfectly symmetric resting overlap has no physical recovery direction in the saved model.

## Evidence and the integration rule

Phase 8 established the fixed prediction graph, eight Jacobi rounds and the accepted-state contract. Phase 9 showed that matching correction response or lowering a density statistic cannot qualify pressure or contact. Phase 10 located the corner collapse and distinguished fluid displacements from the subsequent wall projections. Phase 11 showed that a coupled pressure solve still collapsed pair 2399/2543, while broad geometric constraints moved other particles, raised peak compression and gave a resting duplicate a velocity. Historically, the energy-calibration investigation closed the stage momentum and kinetic-energy ledgers and found that purely numerical density corrections could still generate velocity and spurious work through reconstruction. The historical C2 minimum-distance control used a deterministic direction at coincidence, but it did not establish physically correct energy, hydrostatics and pressure-loaded shear together. [Phase 8](pbf-algorithm-audit.md), [Phase 9](pbf-cross-validation.md), [Phase 10](pbf-convergence-diagnosis.md), [Phase 11](pbf-contact-coupling.md), [Energy and impulse calibration](../project/development/milestones/05/calibration-motion.md#accounting-for-motion-through-the-solver), [Historical separation and boundary tests](../project/development/milestones/05/physical-convergence.md)

Rust first forms the accelerated velocity $u=v^-+\Delta t\,g$ and predicts $x^0=x^-+\Delta t\,u$. In each of eight rounds, the pressure group supplies $p_k$, including the artificial-pressure term. Projection uses the candidate $c_k=x^{k-1}+p_k$ and installs $y_k=P_H(c_k)$. The wall displacement is $w_k=y_k-c_k$. For this experiment only, a geometric repair $r_k$ can then install $x^k=y_k+r_k$. With $R=\sum_k r_k$, the positional ledger is

```math
x^+-x^-=\Delta t\,u+\sum_{k=1}^8(p_k+w_k)+R .
```

The CPU reconstructs velocity after all projections. The CUDA coordinator runs operation 24 after the Jacobi groups and after restoring stable identity order if necessary. The kernel divides the final displacement from the previous accepted position by the step length, using a checked reciprocal. Optional vorticity and XSPH then act on that velocity. Neither effect was active in the captured states used here. The positions and velocities are published together only after host validation and cancellation checks. In the reference, $R=0$. The ordinary formula has no separate concept of overlap repair, pressure work or collision impulse. [Rust integration](../../Maelstrom/src/integration.rs#L10), [CPU candidate, projection and reconstruction](../../Maelstrom/src/simulation/mod.rs#L389), [CUDA round and effect ordering](../../Maelstrom/src/cuda/solver.rs#L568), [CUDA reconstruction](../../Maelstrom/native/solver.cu#L332), [Acceptance](../../Maelstrom/src/simulation/mod.rs#L311)

Prediction includes physical advection and external acceleration. Pressure attempts to represent fluid constraint response, but a numerical pressure displacement is insufficient evidence of physical work. A wall correction enforces a position inequality. Its induced velocity change under the saved reconstruction is distinct from a resolved impact impulse. A repair adds a new numerical displacement. Whether it is physically permissible depends on the corresponding path, impulse and energy account.

## Candidate laws and mathematical checks

The **narrow position arm** preserves the Phase 11 scratch split pressure and wall equations. It looks for exact coincidences after wall projection, using stable identities and fresh position comparisons. For a two-particle overlap on a shared wall, it uses the preceding accepted separation vector if distinct, otherwise the present incoming prediction vector. The direction must be resolved above 10⁻⁶ spacings. The target is that recorded separation capped at half a spacing. A scalar, monotone projected solve finds the minimum Euclidean displacement of the two already-clipped points satisfying the directed gap and the box. It uses no prescribed axis in the candidate. Ambiguous history, multiple partners, interior duplicates and infeasible directed gaps are reported. The candidate uses the original eight outer rounds. Subsequent pressure can partially or wholly erase the repair.

Positions on a frozen input are identical across the three candidate velocity choices. In the **full-displacement control**, $v_F=(x^+-x^-)/\Delta t$. In **velocity-neutral repair** (A), $v_A=v_F-R/\Delta t$. In the **inelastic response** (B), $v_B$ is the minimum-change projection of $v_A$ on the velocity cone of the repaired pair and its active walls. **History** (C) supplies the geometric gap and direction separately. A bounded follow-up passes the explicitly saved step-250 pair vector to the step-253 attempt. The fixed reference remains selectable with repair disabled, which is the scratch default.

The energy and momentum differences between A and the full formula, for equal mass $m$, are

```math
\begin{aligned}
P(v_F)-P(v_A)&=\frac{m}{\Delta t}\sum_i R_i,\\
K(v_F)-K(v_A)&=\frac{m}{\Delta t}\sum_i v_{A,i}\cdot R_i+
 \frac{m}{2\Delta t^2}\sum_i\lVert R_i\rVert^2 .
\end{aligned}
```

The cross term can have either sign. Excluding $R$ removes its direct velocity increment, while displacement during later pressure and wall rounds still depends on where the repair put the particles. Even an equal-and-opposite geometric displacement can change kinetic energy. With clipping, the geometric displacements can have a nonzero sum and also change reconstructed momentum. The experiment separately records the change in gravitational potential due to $R$. For A, the difference $x^+-x^--\Delta t\,v_A$ is exactly $R$. For B, it is $R-\Delta t(v_B-v_A)$. These are discrepancies against the saved constant-step displacement formula. A genuinely time-resolved impulse could account for a discrepancy by a piecewise path.

For B, a wall of inward unit normal $n$ at zero gap requires $n\cdot v^+\ge0$. An active repaired gap with oriented normal $e$ similarly requires $e\cdot(v_i^+-v_j^+)\ge0$. The box inequalities allow release into the fluid. Pair impulse terms are equal and opposite; the walls can change net momentum. The stationary, frictionless constraints form a cone. Orthogonal projection onto it removes kinetic energy (up to solver tolerance). The readouts report work of each velocity impulse from the average of the before and after velocities, which makes the kinetic ledger close algebraically. The wall-displacement entries in the position ledger are kinematic contributions, separate from velocity-impulse work. For an actual impact at time $\tau$ with incoming $u$ and post-impact $v^+$, the integrated displacement is $\tau u+(\Delta t-\tau)v^+$. Applying the same velocity projection after a geometric jump does not establish such a path.

## Controlled experiments

### Known paths and unresolved geometry

Three independent one-dimensional events supplied the collision time from their prescribed initial gap and constant approach velocity, with no pressure or gravity. The solver's projected velocities matched the analytical values within 2×10⁻¹¹ m/s. Numbers for momentum below are per unit total mass. The reported discrepancy is the largest per-particle difference between the integrated position and the position inferred using terminal velocity for the entire step. Each discrepancy in this table is accounted for by the known event time.

| Prescribed event | Time within the step | Velocity before → after (m/s) | Mean momentum before → after (m/s) | Kinetic energy before → after (J/kg) | Explained discrepancy |
| --- | ---: | --- | --- | ---: | ---: |
| Equal masses, free head-on | 1.20 ms | (1.5, −1) → (0.25, 0.25) | +0.25 → +0.25 | 0.8125 → 0.03125 | 1.50 mm |
| Inelastic single wall | 1.25 ms | (−1.2, +0.1) → (0, +0.1) | −0.55 → +0.05 | 0.3625 → 0.0025 | 1.50 mm |
| Incoming pair against a wall | 0.50 ms | (0, −2) → (0, 0) | −1 → 0 | 1 → 0 | 1.00 mm |

The free pair's energy change belongs to its pair impulse. The single-wall loss of 0.36 J/kg belongs to the wall impulse. In the last control, the stationary wall particle transmits a reaction with zero associated work, while the pair impulse accounts for the 1 J/kg decrease. An additional frictionless control left specified nonzero transverse velocities bitwise unchanged. A departure from constant-step reconstruction can be valid when the path and source of the impulse are represented.

In the **resting exact overlap**, zero gravity, zero incoming velocity and identical history leave the centres and velocity unchanged. The algorithm reports **no distinct history** on every round. The force direction vanishes and the exact box does not supply a relative direction. A separate attribution-only control forced a 10 mm move along +x. Using full reconstruction gave one particle **4.8 m/s**, pair-mean momentum **+2.4 m/s** in x and **5.76 J/kg** mean kinetic energy. Setting velocity to zero removed the direct kick at the cost of an unexplained **10 mm position jump**. From the displaced sites, ordinary PBF alone drove the initially neutral pair apart to 0.582 spacings over the following five steps and raised kinetic energy to a peak **0.01234 J/kg**. With full initial reconstruction the gap instead grew to 2.580 spacings. These events came from an imposed displacement, not a physical impact. Strict energy conservation and a resolved position integral leave the symmetric static case infeasible without more state, prior distinct geometry or a change of model.

A fixed x-direction gap of 10 mm in an 8 mm wide box was rejected. The y or z direction could fit a gap, but no orientation is inferred from that fact. The prototype also rejects multi-partner groups and unbracketed solves. It does not rotate the direction or apply random jitter to claim recovery.

### PBF toy trajectories

These isolated cases use 0.02 m spacing, the saved relative fluid parameters and five consecutive steps. The single wall and two-plane edge each used a distinct accepted history for the first repair. The fluid, wall and repair vectors and the signed momentum/energy changes are archived for each round. Each projected toy state stays within its box.

| Case | Separation after step one, split / narrow (spacings) | Separation after step five, split / full / neutral / impulse | Kinetic energy after step one, split / full / neutral / impulse (J/kg) |
| --- | ---: | ---: | ---: |
| Moving pair, single wall | 0 / 0.1970 | 0 / 0.6906 / 0.6647 / 0.6678 | 0.9976 / 0.3485 / 0.3440 / 0.0122 |
| Compressed pair, two-plane edge | 0 / 0.2125 | 0 / 0.7421 / 0.6915 / 0.6951 | 0.6359 / 0.3728 / 0.2288 / 0.0721 |
| Wall-free PBF head-on blocks | 0.5281 / 0.5281 | 0.6011 in all arms | 2.0139 in all arms |
| Resting exact corner | 0 / unresolved | 0 in the reference, recovery rejected | 0 in all diagnostic attempts |

The moving-pair position repair reduced kinetic energy relative to the split outcome in these toys. Neutral reconstruction still left unexplained position differences of 1.00 and 1.44 mm at the first wall and edge steps. The additional velocity impulse gave larger differences of 2.40 and 1.65 mm in those same first steps. Each operated from the inferred post-position state. The independent time-of-impact controls above are needed to assess when a mismatch is a valid endpoint velocity. The wall-free PBF test retained its original numerical pressure behaviour, including kinetic changes under that force model.

## Captured results

### Why Phase 11 moved compression elsewhere

The Phase 11 tighter-budget broad solve at large-impact step 240 was re-evaluated at its first round with the same objective and independent stationarity, gap and complementarity checks. It reproduces **161.13%** maximum compression after that round. Split gave 138.44% and pressure-only coupling 137.87%. The retained, fully resolved eight-round broad result gives **153.78%** versus **136.29%** split, a **17.49-point regression**, and a 0.0579-spacing global minimum despite the tracked gap of 0.5273. This repeat adds attribution of the rows and particle motion. It does not retest broad half-spacing enforcement as a proposed fix.

All **555** first-round gap rows at step 240 acted on ordinary close pairs after wall clipping, with **zero** exact-collapse rows and 514 positive multipliers. At step 252 only **two of 685** rows were exact collapses. In the head-on state all ten were ordinary close pairs. At step 240 the largest dual was on pair 146/2400, whose split gap was 0.371 spacings. Its dual displacement multiplier was 36.59 spacings, while those owners actually moved 0.289 and 0.333 spacings relative to the coupled-pressure-only result. Coupled pressure and wall reactions cancel much of that multiplier. The largest realised movement was **3.169 spacings** for owner 149, which had one gap row. Its direct pair term, wall reaction and changed pressure term had norms 3.524, 1.018 and 1.087 spacings respectively.

The worst compressed owner, **150**, was in no gap row. Its residual rose from **114.36% to 161.13%** in the first round when the gap rows were added. Six neighbours entered support. For example, shifted owner 52 moved from 2.999 to 0.659 spacings from 150, adding **13.74 percentage points** to 150's density ratio. The entire change is accounted for by fresh Poly6 contributions. Across the scene 208 close pairs were new relative to pressure-only coupling at that round. This shows how suppressing selected short distances can increase point density around other identities. The narrow repair made no changes at step 240, so it retains the original 136.29% and 0.2403-spacing final values. It avoids that particular broad-policy regression and leaves the original pressure failure.

### Frozen matrix and the step-252 ledger

The split and narrow arms replayed the same captured predictions and original stored graph on all seven Phase 11 states, plus each native capture in the five-step window. Independent fresh neighbours measured the maximum and p95 density and checked exact and close pairs after every projection. Counts in the table are **unique pairs**. The narrow geometrical output is shared by full, neutral and impulse choices on a fixed input.

| Same frozen input | Round-eight tracked gap, split → narrow (spacings) | Round-eight max positive error, split → narrow | Round-eight exact pairs, split → narrow | Narrow repair events / unresolved observations |
| --- | ---: | ---: | ---: | ---: |
| Large impact 240 | 0.2403 → 0.2403 | 136.29 → 136.29% | 0 → 0 | 0 / 0 |
| Large impact 252 | 0 → 0.03572 | 154.65 → 154.65% | 2 → 0 | 9 / 0 |
| Large impact 256 | 0 → 0 | 152.40 → 152.40% | 2 → 2 | 0 / 16 |
| Large impact 288 | 0 → 0 | 162.87 → 162.87% | 5 → 5 | 0 / 40 |
| Head-on 192 | 0.4535 → 0.4535 | 51.38 → 51.38% | 0 → 0 | 0 / 0 |
| Falling block 200 | 0.4547 → 0.4547 | 42.05 → 42.05% | 0 → 0 | 0 / 0 |
| Shallow tank 80 | 0.7124 → 0.7124 | 24.60 → 24.60% | 0 → 0 | 0 / 0 |

The narrow policy never increased the maximum positive density over these frozen cases and introduced no new exact overlap. The step-251 window snapshot made one other pair newly close during an intermediate projection. Step 253 with no extra history left two exact pairs unresolved, just as the later 256 and 288 captures had unresolved pairs. The repair leaves ordinary sub-half-spacing pairs alone, including the head-on test at 0.4535 spacing. Those limits explain why reproducing the pressure baseline at several states is weak evidence for a general physical improvement.

In the retained native step 252, the tested pair goes **0.06688 → 0.13056 → 0** spacings from prediction through pressure to wall clipping. In the narrow replay those same axes and coordinates cause the same initial collapse. A recorded pre-clipping prediction direction then moves owner 2543 inward by **1.338 mm**. Pressure and contact drive it back to the corner and the same repair recurs in rounds 4 and 7. The gaps after rounds 1–8 are **0.06688, 0.03088, 0.00311, 0.06688, 0.03361, 0.00774, 0.06688, 0.03572** spacings. Thus a geometric gap achieved at one iteration is not maintained by the pressure/contact trajectory. The other initially coincident pair also participates, giving nine total repair events in this step.

At the end of this frozen replay the moved owner is **0.714 mm** from its old position. It accumulated **4.013 mm** of geometric repair. Full displacement yields +0.343 m/s and 0.0294 J/kg pair-mean kinetic energy. Neutral yields **−1.583 m/s** and **0.6267 J/kg**, compared to zero in the split solution. The stage displacements between repairs are predominantly toward the wall. Subtracting the three geometric increments keeps those repeated excursions in the inferred velocity and removes the countervailing displacement. The endpoint impulse makes the pair almost stationary, with equal-and-opposite pair impulse and an explicit compensating wall impulse. The reported state still has a **0.714 mm** motion deficit for that owner. The solver has no recorded event-time path supplying that relocation to a stationary pair.

### Consecutive step restart and stored history

A separate CPU binary64 restart begins with the native prediction at 249 and propagates both velocity and position through 253. It rebuilds strict prediction membership at each next step and holds those rows during its eight rounds. Its split control reproduces the native collapse in the same temporal sequence to the displayed precision. These are independent short simulations, distinct from resetting to the native capture each step.

| Step | Split gap (spacings) | Full gap | Neutral gap | Impulse gap | Pair kinetic energy, split / full / neutral / impulse (J/kg) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 249 | 0.13663 | 0.13663 | 0.13663 | 0.13663 | 0.01111 in all arms |
| 250 | 0.06688 | 0.06688 | 0.06688 | 0.06688 | 0.11208 in all arms |
| 251 | 0 | 0.04846 | 0.04846 | 0.04846 | 0.10306 / 0.00782 / 0.53363 / ≈0 |
| 252 | 0 | 0.04846 | 0.02171 | 0.000217 | 0 / ≈0 / 1.12112 / ≈0 |
| 253 | 0 | 0.04846 | 0.02171 | 0.000217 | 0 / ≈0 / 0.69478 / ≈0 |

All modes ended contained. The impulse policy has almost no kinetic energy in the tracked pair after it intervenes, yet shrinks the gap to about **4.33 µm** and makes a new close pair in at least one projection of each repaired timestep. It needs 9, 9 and 16 scene-wide repair events at 251–253. Neutral needs 9, 10 and 16 and reaches **−2.118 m/s** on the repaired owner at step 252, with a **3.877 mm** largest position-velocity discrepancy in the scene. The full-displacement arm avoids a kinematic discrepancy but has one more close pair than split at the step-253 endpoint (526 vs 525). The velocity choices alter the next prediction and hence which wall and pressure cycles recur. None of the three short paths passed all frozen and consecutive gates.

The preceding distinct **accepted** vector at native step 250 was 1.338 mm along +x for 2399 relative to 2543. The inferred incoming relative rate on that axis at 251 was −0.670 m/s. That is useful history. A separate conditional, pressure-free calculation treating that already-attained gap as the contact threshold at the start of 251 can handle that closing velocity with an inelastic pair-and-wall impulse. The threshold is a chosen numerical target, whereas the sign and speed of approach come from the observed motion. It would be a different integrator to act before prediction and then keep the resulting contact resolved as pressure is applied. This control does not establish such a coupled trajectory.

For isolated step 253, supplying that retained vector recovers the tracked pair to **0.02901** spacings, with impulse-projected energy effectively zero. It does so via a position repair from the coincident incoming state. Neutral kinetic energy alone is **1.311 J/kg** in that diagnostic, and the other pair still logs eight unresolved observations for missing history. The older vector improves directional evidence. It cannot establish a current impulse, represented trajectory or valid direction for other duplicates.

## Qualification, contract and recommendation

The hashed admission protocol retained the Phase 9 +5-point maximum and +2-point p95 relative density limits, 1 µm containment, exact and close-pair checks, and a consistency check for repair momentum, energy and time history. Although narrow activation avoided the broad maximum-density regression, unresolved histories, newly close pairs, repeated repairs and unexplained position–velocity mismatches caused a no-go. The five-second four-scene, hydrostatic, loaded/unloaded shear and occupied-volume runs were gated off. Performance was not benchmarked.

This experiment uses binary64 observation and deterministic ordering of captured identities, exact-overlap groups and disjoint pair solves. It declares failed attempts and records any continued private diagnostic sequence as such. It leaves captured files and the production acceptance and cancellation machinery untouched. The separate disabled native reference reproduced **all 1,920 Phase 7 accepted-step particle hashes and CFL records**. Across the scratch controls and replays, the displacement ledger closed within 7.55×10⁻¹⁶ m, staged kinetic increments within 3.13×10⁻¹⁵ J/kg and the velocity momentum account within 1.17×10⁻¹³ m/s per unit total mass. These checks establish accounting closure, while the trajectory inconsistency remains. The experimental results apply to the pinned binary64 replay. Cross-platform and binary32 behaviour remain unqualified. Any future implementation would have to stage history, repaired positions, impulses and velocities together, require finite checked values and explicit feasibility, report failures in a documented stable order and publish only after cancellation and acceptance checks. A retry must use the same previous accepted state and history.

The scratch work adds an exact spatial equality sort at each projection, an independent spatial query for diagnostics, bounded scalar solves for disjoint repair pairs and optional velocity-cone solves on those endpoints. Persisting reliable history and handling simultaneous non-disjoint contacts would add storage and solver coupling. A time-resolved model would also need contact event ordering and integration under pressure. These are algorithmic costs. There is no qualified production candidate from which to infer fewer pressure passes or a performance gain.

**Can overlap be separated from kinetic energy?** Yes algebraically, and a known contact event gives a defensible inelastic velocity update. The tested post-projection subtraction does not reliably remove artificial energy. It can retain repeated excursions and amplify reconstructed closing speed.

**Can it avoid positional inconsistency or compression transfer?** Narrow activation avoids the worst Phase 11 density transfer in these samples. Its repeated relocations, unresolved histories and newly close pairs prevent that local gain from qualifying. A velocity projection alone leaves the unresolved motion history.

**Is the mechanism physical?** The velocity impulses are defensible in the analytical controls with a resolved time, normal and incoming motion. In the evolved corner the same impulse formula accounts for a velocity change but not the position repair that preceded it. The static symmetric case supplies neither a separating direction nor energy. Reject the current repair policies. A future experiment should resolve actual incoming wall and pair contacts during the timestep and account for subsequent pressure and wall work. It should treat unavailable history and symmetric duplicates as explicit unresolved cases.

## Reproduction and verification

The runnable experiment and verified evidence are under `~/.local/share/maelstrom-experiments/phase12-pbf-overlap-20261123.lvPbhsgt/` on `ssh pc`. The binary64 replay used the primary PC's Ryzen 9 7900X with NumPy 2.3.5, SciPy 1.16.3 and one BLAS thread. The exact reference replay used the retained RTX 4070 executable from Phase 11, compiled from the retained Phase 7 source. Its production-source fingerprint matches the live checkout at `1834feba35c144fdbf4a6591e686edcd059181162fe1e38162ce567c519f828f`.

Copy the root scripts, `protocol.md` and its digest to a fresh sibling directory. `README.md` gives the commands and output format. `run.sh` selects the toy, frozen, broad attribution or consecutive study, and `history.py` runs the held-vector control. `native.sh` launches the unchanged accepted-step reference qualification. The independently reduced `summary.json`, `broad.json`, per-round JSON, `history.json` and `verification.json` preserve precise results. `evidence.sha256` also covers the retained inputs and verifies the work without trusting rounded report numbers.

All four consecutive outputs matched byte for byte on repetition. The restart's neighbour query was tightened to exclude exact-radius candidates before inserting the rows. The rerun matched the first outputs, so the provisional support-boundary discrepancy did not affect these cases. The native step-252 plane trace matches Phase 11's saved data. No production code or defaults changed.
