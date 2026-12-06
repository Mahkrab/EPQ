# Maelstrom Phase 11 coupled fluid pressure and wall contact

**Reject the tested formulations for trajectory testing.** Solving pressure with the wall inequalities improved the large-impact density correction, but both captured particles still landed on the same corner. Adding an explicit half-spacing pair constraint kept that pair apart. It also increased compression in other regions and gave a resting coincident pair a finite velocity under Maelstrom's existing reconstruction rule. The experiment stopped at frozen-state admission.

## Failure reconstruction

This phase follows the fixed-iteration, source and contract audit in Phase 8, the physical rejection of the four-pass substitution in Phase 9, and the separate fluid and wall movements captured in Phase 10. The saved scenes use eight weak corrections at 480 Hz with scale 0.0625 and relaxation εh² = 20. Earlier experiments improved hydrostatics with wall density support, but still needed a separate distance constraint for close pairs. That C2 prototype used an antisymmetric, identity-derived direction at zero distance and then clipped to the box again. It did not establish pressure-loaded shear correctness. Those results motivate separating wall feasibility, particle separation and pressure accuracy here. [Phase 8 algorithm audit](pbf-algorithm-audit.md), [Phase 9 physical gates](pbf-cross-validation.md), [Phase 10 diagnosis](pbf-convergence-diagnosis.md), [Historical wall-density and contact tests](../project/development/milestones/05/physical-convergence.md), [Historical separation code](../../tools/performance/convergence_solver.cpp#L154), [Pressure-shear diagnosis](../project/development/milestones/05/pressure-projection-diagnosis.md)

The CPU path first adds the correction to each predicted position, then calls the ordered plane projector. CUDA operation 7 accumulates the multiplier and quartic force on fixed prediction rows with strict current support. Operation 9 forms the candidate and operation 10 applies the planes in order. Both implementations snap axis-aligned contacts to their exact stored offsets. Arbitrarily inclined planes use checked projection and representable rounding repair. Axis order is immaterial to the position at the box corner in this case. Velocity reconstruction later divides the complete accepted displacement by Δt. [CPU step](../../Maelstrom/src/simulation/mod.rs#L388), [CPU plane projection](../../Maelstrom/src/boundary.rs#L97), [CUDA operations 7–11](../../Maelstrom/native/solver.cu#L276)

The Phase 10 native observer was rerun from the saved initial scene. It observed every Jacobi projection in steps 249–253 and matched the archived positions at step 252 bit for bit in identity order from prediction through projection eight. The decoded prediction graph contains **2399 → 2543 and 2543 → 2399**. Both particles were already at the corner on the preceding accepted state. Prediction separated them temporarily. The table uses millimetres relative to corner (0, 0, 1.5) m and native binary32 coordinates.

| Identity | Predicted offset (mm) | First fluid displacement (mm) | Candidate offset (mm) | Wall reaction displacement (mm) | Projected offset (mm) |
| --- | --- | --- | --- | --- | --- |
| 2399 | (−1.337634, −0.042578, 0) | (−1.812165, −0.004595, +0.517849) | (−3.149798, −0.047173, +0.517845) | (+3.149798, +0.047173, −0.517845) | (0, 0, 0) |
| 2543 | (0, −0.042578, 0) | (−0.539516, −0.006736, +0.586563) | (−0.539516, −0.049314, +0.586510) | (+0.539516, +0.049314, −0.586510) | (0, 0, 0) |

The candidates violate the planes with inward normals (+1,0,0), (0,+1,0) and (0,0,−1). The columns show **0.06688169 → 0.13055930 → 0 spacings**. In round two the distinct candidates differ by only 8.91×10⁻⁷ spacings and hit the same three planes. By round eight both fluid displacements are equal in the captured float words and both immediately project back to the corner. In the independent Phase 10 reconstruction the first ordinary force and quartic force added about 0.0036 and 0.0600 spacings of relative movement along the pair, before clipping removed that separation. The adjacent-step replay locates the onset in this window. This pair's accepted separation was 0.13663 and 0.06688 spacings at steps 249 and 250. At step 251, prediction gave 0.00286, the first fluid correction raised it to 0.08104, and the first wall projection set it to zero. Step 252 temporarily separated it again in prediction. At step 253 it was already coincident in prediction and stayed that way through all eight rounds.

At exact coincidence the existing Spiky vector is set to zero. Its finite quartic scalar therefore supplies zero **direct** separating displacement, as does either pair multiplier. If the two identical positions see the same environment and support, all equations are invariant under exchanging them. The split projection is single-valued and applies the same planes to both, so it preserves coincidence. A difference in neighbours, prior state, numerical ordering or external force can break that symmetry in a more general configuration. The small differences in the actual second round were insufficient to escape the corner. More iterations alone have no general recovery guarantee.

## Mathematical formulation

A frictionless wall imposes $g_a(q_i)=n_a\cdot q_i-b_a\ge0$ and a reaction $\eta_a n_a$ with $\eta_a\ge0$, $\eta_a g_a=0$. At this corner the first-order feasible displacements are $\delta_x\ge0,\ \delta_y\ge0,\ \delta_z\le0$. Enforcing these as equalities would give only zero. The inequalities permit release **into** the container at zero gap. For predicted points already outside, the final-position constraint also includes the initial signed gap. A wall has no direct tangential reaction in this model. Particle coupling can still move a particle tangentially through pressure or a separate pair constraint.

Published methods distinguish these mechanisms. Box2D 2.4.1's velocity solver clamps accumulated normal impulses in the single-contact path and enumerates the active sets of a two-point linear complementarity problem in its block path. A zero normal reaction leaves separation velocity free. The current PositionBasedDynamics XPBD distance code at the pinned revision returns zero corrections when distance is too small to normalise. Its particle–tetrahedron contact routine is a different path that consumes an externally supplied normal and has a separate velocity-stage friction calculation. XPBD derives a time-scaled compliance and accumulates multipliers. The experiment below uses Maelstrom's existing numerical relaxation as a regularisation weight. It makes no claim of a calibrated XPBD material stiffness or a velocity-level impulse law. [Box2D v2.4.1 contact solver](https://github.com/erincatto/box2d/blob/v2.4.1/src/dynamics/b2_contact_solver.cpp#L324), [PositionBasedDynamics XPBD distance](https://github.com/InteractiveComputerGraphics/PositionBasedDynamics/blob/10a70bc146a97873dc3c8fef372f5217e010542e/PositionBasedDynamics/XPBD.cpp#L13), [PositionBasedDynamics particle contact](https://github.com/InteractiveComputerGraphics/PositionBasedDynamics/blob/10a70bc146a97873dc3c8fef372f5217e010542e/PositionBasedDynamics/PositionBasedDynamics.cpp#L1135), [XPBD derivation, §§3–4](https://mmacklin.com/xpbd.pdf)

### Pressure with an active wall response

Let $x$ be the current outer iterate, $a$ the unchanged, scaled quartic displacement, $z=x+a$, $C$ the signed Poly6 residual and $J$ the row matrix of substituted, normalised Spiky directions. The box $H$ is the intersection of the saved planes acting independently on each particle. With identical masses the common factor cancels. One coupled outer round solves the convex quadratic

```math
\min_{q\in H}
\frac12\lVert q-z\rVert^2+
\frac{1}{2\varepsilon}\lVert\alpha C+J(q-z)\rVert^2.
```

The unconstrained pressure equation is $(JJ^T+\varepsilon I)\lambda=-\alpha C$, while the reference uses only the diagonal of $JJ^T$ and then clips. In the coupled solve $q=P_H(z+J^T\lambda)$ enters the pressure equation itself. At a fixed clipping branch, the pressure block is $J\,P_H'\,J^T+\varepsilon I$. A blocked coordinate drops out of that local mobility until released. The wall reaction is the difference of the clipped point and its unconstrained argument. Its nonzero components act only along active wall normals. This formulation lets particles leave a corner if other forces favour release. The force model still has no pair direction at coincidence. The surrogate J comes from the production Spiky direction, and the objective is a linearised numerical model. Solving it exactly does not minimise the original nonlinear Poly6 residual. It also changes the free-fluid solve where the off-diagonal terms matter, which is why the wall-free control is informative.

### Separate geometric inequality

The second arm adds $Bq\ge s$, with one row $n_{ij}\cdot(q_i-q_j)\ge s$ and $s=0.5$ spacings, the existing physical separation target. For each original graph pair, the rule activates a row if the nominal split wall response shortens it below $s$, or its proposed centres coincide at a wall within 10⁻⁷ spacings. It uses the direction of the distinct pre-clipping candidates. At a tie it uses the old accepted relative vector if available. At a remaining tie it selects the coordinate with the greatest two-sided clearance, then greatest one-sided clearance, then canonical axis order. A stable identity order assigns the sign of the separating motion. At the resting three-plane corner the smaller identity moves along +x. That is a geometrically admissible policy choice. It is not selected by the pressure equation or by wall complementarity.

With this row the solution satisfies

```math
\begin{aligned}
q &= P_H(z+J^T\lambda+B^T\mu),\\
0 &= \alpha C+J(q-z)+\varepsilon\lambda,\\
0 &\le Bq-s\ \perp\ \mu\ge0.
\end{aligned}
```

A fixed unit row is sufficient for Euclidean separation when satisfied. It chooses a halfspace of possible separation directions and can be infeasible even when another direction would work. The narrow opposing-wall control shows this explicitly. Individual row feasibility in a box also provides no general simultaneous feasibility proof when several rows share particles. At an exact tie a label-invariant unique minimum cannot distinguish two equal particles under the wall and pressure equations alone. A nonzero gap requires a geometric constraint and a direction/branch policy, or separately supplied physical information such as distinct history or contact geometry.

### Prototype and admission

The isolated Python/NumPy/SciPy replay reproduces signed pressure and artificial pressure from the original settings, using binary64 positions and canonical input identities. It builds the surrogate Jacobian only on active members of the captured prediction graph. A separate spatial-tree query recomputes fresh physical density and the nearest-pair metrics. The split arm uses ordered-support equations independently of the GPU solver and is checked against the raw CUDA captures. The coupled arms minimise the smooth, piecewise-quadratic convex dual with diagonal variable scaling and bound-constrained L-BFGS. The pressure and gap multipliers solve interdependent conditions within each outer round. Each arm takes eight outer relinearisations from the same prediction. The coupled arms additionally iterate their inner dual. No fitted mass, time, smoothing or artificial-pressure changes were applied.

For each round the replay records the true sampled density error, geometry, wall displacement, quartic, pressure and gap displacement, KKT residual, pair complementarity and constraint feasibility. It also compares the direction transmitted with the same gap multiplier held fixed while subtracting the wall-projected result without pressure. This gives a measure of how much of $J^T\lambda$ is blocked. The wall numbers are displacement reactions. They are not forces or transfer rates. The energy numbers are a kinematic estimate using $(q-x_{\rm old})/\Delta t$ plus unchanged gravitational potential in the evolved scenes. They are not a sustained energy budget. Unresolved dual iterates are retained as diagnostic trials and flagged explicitly.

The frozen admission protocol was hashed before the experiments. It requires finite positions, ≤1 µm wall penetration, no exact overlaps after eight or new wall-induced exact overlaps within the observed projections, and a half-spacing gap for the captured pair. It also checks whether close counts and identities worsen, the Phase 9 +2 percentage point p95 and +5 point maximum density regression limits, constraint feasibility, order dependence and unphysical velocity from repairing a static overlap. The unchanged Phase 9 absolute 10% peak density, 0.5-spacing separation, zero-coincidence, energy, volume and containment gates would govern subsequent full trajectories. Hydrostatic, shear and contact-transition checks would still apply. [Phase 9 protocol](pbf-cross-validation.md#five-second-four-pass-versus-eight-pass-protocol)

## Controlled and frozen results

### Controlled configurations

Rows give final tracked separation in spacings after eight rounds. The two-particle analytic fixtures use spacing units. Their two samples alone cannot produce a positive particle-site density residual at the saved support and rest-density normalisation. The free head-on test instead uses two closely spaced blocks and remains deliberately compressed.

| Control | Prediction | Split | Coupled | Coupled + gap | Pressure/contact finding |
| --- | ---: | ---: | ---: | ---: | --- |
| Same wall, two distinct incoming particles | 0.070 | 0 | 0 | 0.5180 | One particle releases off the wall with the gap row |
| Opposing walls | 0.910 | 0.7058 | 0.7093 | 0.7093 | Both wall contacts enforce feasibility, with no gap row needed |
| Two-wall edge | 0.0640 | 0 | 0 | 0.5180 | Gap direction has inward components for both active planes |
| Three-wall corner | 0.0755 | 0 | 0 | 0.5180 | Gap allows one particle to move into the box from the corner |
| Wall-free compressed head-on blocks | 0.340 | 0.5281 | 0.5133 | 0.5133 | No wall reaction or gap row. The changed pressure equation leaves more peak compression |
| Resting exactly coincident corner | 0 | 0 | 0 | 0.5180 | The fallback selects +x and creates reconstructed velocity |

All projected toy states were finite with zero penetration. The gap arm's first-round toy separation was about half a spacing where active. In the free head-on control, peak compression was 253.12% at prediction, then 118.55% for split and 163.87% for coupled after eight. The pressure-coupled variant therefore changes even a case with no wall reactions. In a box of width 0.4 spacings on the selected pair axis, a 0.5-spacing **directed** row was rejected as infeasible. Transverse separation was possible in this box. The failure is specific to the chosen linear branch.

**Recovery from exact coincidence has a velocity cost.** The resting pair has identical prior positions, zero incoming velocity and zero gravity. Ordinary pressure and the quartic each contribute zero on the first round. The selected rule moves only one centre by 0.5 spacings. Using the large-impact spacing 0.02 m and Δt = 1/480 s, this is a **4.8 m/s** reconstructed speed and **5.76 J/kg** mean kinetic energy across the pair, versus zero for split and pressure-only coupling. Even the minimum unconstrained equal-mass two-body displacement with relative gap s would cost at least $s^2/(8\Delta t^2)$ = 2.88 J/kg under this reconstruction rule. The wall reaction is normal to the walls, but the chosen release direction and zero-incoming-energy kick come from the pair policy. A separate velocity-level law or a model with stored physical energy would need its own justification and tests. Identity-based determinism by itself provides neither.

### Evolved matrix

Each entry below gives **split / coupled / coupled + gap** at the eighth projection. Density uses independently reconstructed current support. The near-spacing count uses a 10⁻⁵-spacing tolerance around 0.5 to distinguish a tiny solve error from a physical gap failure. Exact coincidences count affected particles. All 21 runs were finite and had zero penetration after every projection. The independent binary64 split replay matched the native positions within 2.4×10⁻⁵ spacings across the measured rounds and reproduced the corner event exactly.

| Frozen input | Peak positive error at round 8 | Minimum separation / spacing | Particles in exact coincidence | Number below half spacing |
| --- | ---: | ---: | ---: | ---: |
| Large impact, 240 | 136.29 / 130.65 / 153.78% | 0.2403 / 0.2910 / 0.0579 | 0 / 0 / 0 | 450 / 428 / 156 |
| Large impact, 252 | 154.65 / 149.66 / 151.48% | 0 / 0 / 0.0051 | 4 / 4 / 0 | 614 / 608 / 238 |
| Large impact, 256 | 152.40 / 148.28 / 157.45% | 0 / 0 / 0.0040 | 4 / 4 / 0 | 664 / 671 / 373 |
| Large impact, 288 | 162.87 / 156.60 / 175.12% | 0 / 0 / 0.0264 | 10 / 10 / 0 | 999 / 982 / 643 |
| Head-on blocks, 192 | 51.38 / 51.17 / 51.14% | 0.4535 / 0.4542 / 0.5001 | 0 / 0 / 0 | 10 / 6 / 0 |
| Falling block, 200 | 42.05 / 40.52 / 40.65% | 0.4547 / 0.4629 / 0.5048 | 0 / 0 / 0 | 2 / 2 / 0 |
| Shallow tank, 80 | 24.60 / 24.27 / 24.27% | 0.7124 / 0.7133 / 0.7133 | 0 / 0 / 0 | 0 / 0 / 0 |

Coupled pressure alone solved all 56 recorded inner subproblems to the independent tolerance. It reduced the large-case maximum at the eighth pass by 4–6 percentage points, while retaining every counted exact overlap at all three affected states. At step 252 the gap arm kept the captured pair distinct and removed all four coincident particles. It also left an unrelated 0.0051-spacing pair and made 36 particles close that were not close in the corresponding split result. There were 36, 92 and 63 newly close identities at steps 240, 256 and 288 respectively, despite a decrease in total counts. This is a genuine redistribution of compression and proximity. In the head-on and falling-block states the gap arm cleared the sub-half-spacing counts without increasing round-eight compression. These are improvements of specific frozen states.

At steps 240 and 288 the gap arm worsened the round-eight maximum by 17.49 and 12.25 percentage points. Earlier rounds reached **162.48% and 209.29%** respectively. The four large gap cases reached higher within-step peaks than split by more than the five-point regression margin. Changes in p95 were much smaller because the largest errors occur in a tail. Some early gap subproblems were unresolved (seven rounds across the 56 total) and those outputs are trial iterates. A same-objective rerun with a 600-iteration inner cap independently passed every KKT check at step 240. Its final maximum was still **153.78%**, and the tracked/global separations still **0.5273/0.0579**. Thus the largest confirmed regression does not depend on accepting an unconverged dual. The step-252 rerun fixed its first round, but its second-round complementarity remained slightly above the declared tolerance. No configuration, force weights or admission criteria were retuned.

The final reconstructed mechanical energy per unit mass at step 256 was **5.662 / 5.662 / 6.207 J/kg**, and the tracked initially coincident pair's mean kinetic term changed from **0 / 0 / 40.98 J/kg**. At step 252 the corresponding pair term was **0 / 0 / 7.38 J/kg**. The gap constraint supplies these displacements. The values describe motion implied by a single frozen reconstruction. They do not establish a net five-second energy budget or distinguish physical wall impact work from all numerical work in a complete solver.

### Per-round account of the corner

At step 252, these values follow the original and coupled pressure paths and the tighter-budget gap replay. Tracks use the same two identities in every column. Wall RMS covers all particles and is in units of spacing.

| Round | Tracked separation, split / coupled / gap | Maximum positive error, split / coupled / gap | Wall displacement RMS, split / coupled / gap |
| --- | ---: | ---: | ---: |
| Prediction | 0.06688 / 0.06688 / 0.06688 | 157.28 / 157.28 / 157.28% | — |
| 1 | 0 / 0 / 0.50993 | 157.21 / 156.47 / 159.59% | 0.01184 / 0.01542 / 0.10907 |
| 2 | 0 / 0 / 0.55874 | 156.80 / 155.37 / 162.64% | 0.00554 / 0.00718 / 0.01252 |
| 3 | 0 / 0 / 0.54547 | 156.41 / 154.31 / 160.02% | 0.00552 / 0.00712 / 0.00925 |
| 4 | 0 / 0 / 0.53572 | 156.04 / 153.30 / 157.87% | 0.00550 / 0.00707 / 0.00769 |
| 5 | 0 / 0 / 0.52958 | 155.67 / 152.33 / 155.94% | 0.00547 / 0.00701 / 0.00725 |
| 6 | 0 / 0 / 0.52542 | 155.32 / 151.40 / 154.29% | 0.00545 / 0.00696 / 0.00714 |
| 7 | 0 / 0 / 0.52133 | 154.98 / 150.51 / 152.74% | 0.00543 / 0.00691 / 0.00699 |
| 8 | 0 / 0 / 0.51930 | 154.65 / 149.66 / 151.48% | 0.00541 / 0.00686 / 0.00693 |

The gap first round selected 685 rows, with the tracked pair's signed gap of 0.50000 spacings and Euclidean gap of 0.50993. The tracked row's unit direction was approximately (−0.99965,+0.00082,−0.02632), from that pair's distinct pre-contact candidates. This case uses no zero-direction fallback for the tracked pair. The measured maximum blocked pressure displacement across particles in that round was **0.03268 / 0.31575 / 2.03121 spacings**. The last value is the difference between the raw pressure term and the pressure movement transmitted with the same pair dual held fixed. Large reactions and cancellations within the linear model are not evidence of large actual particle movements. The gap opened on round one, overshot slightly on round two and decreased towards half a spacing thereafter. The coupled pressure path stayed on the corner through all eight, with lower density residual but no separation.

### Ordering and identity

Reversing the box planes produced identical bounds. Reversing pair rows in a three-particle exact-corner test changed positions by at most 2.22×10⁻¹⁶ spacings. Repeated solves with the same ordering and build reproduced the toy results exactly. Relabelling a distinct toy pair and restoring physical identity order changed its result by at most 2.22×10⁻¹⁶ spacings. At exact coincidence the same relabelling changed which identity moved, by 0.5 spacings on the first round. The geometry was admissible in either labelling. That deliberate tie-break also chooses a canonical axis when the geometry is symmetric.

Reversing the 685 gap rows in the first evolved step-252 subproblem changed positions by up to 1.27×10⁻⁶ spacings, with p95 below 2×10⁻¹⁰. At the same numerical budget the reordered solve missed the independent complementarity threshold (2.32×10⁻⁵ versus 5.05×10⁻⁶ spacing²). The true convex primal solution is unique when feasible. This tolerance-level result matters for a future deterministic solver because sorting, summation and stopping criteria affect whether the step could be admitted.

## Scope, contract and decision

**Pressure and contact can be solved together.** The wall-aware subproblem was well-posed and converged for the captured inputs. It improved some density residuals. Wall feasibility alone gives no lower bound on separation, and the tested coupled solve recreated the exact corner collapse.

**Exact coincidence requires separate information or a geometric policy.** On the resting symmetric input the pressure and physical wall equations contain no separating direction. The gap arm demonstrates geometric recovery using a deterministic directed inequality. The test also demonstrates the kinetic energy necessarily introduced by a position-only repair under the current velocity reconstruction. A direction from resolved pre-impact relative motion has a different physical basis from a canonical axis used as a tie-break.

**There is no demonstrated overall physical improvement.** The head-on and falling-block frozen gaps improved, and the captured pair stayed apart. New close pairs, large-impact peak compression regressions and the resting energy failure rule out full trajectories for this prototype. The five-second scenes, hydrostatic test and loaded/unloaded shear campaigns therefore did not run. No complete-step figures, CUDA overhead estimates or iteration-reduction claims follow. The retained Phase 9 four-pass result remains the relevant negative control.

The offline solver checks finiteness, a strict radius predicate, fixed input IDs, relational constraints and complementarity. It explicitly flags unresolved subproblems. The disabled production path retains the existing checked binary32 arithmetic, error precedence, support, cancellation, retry and atomic publication unchanged, verified separately below. A future integration would need a defined ordering for contact and gap errors, an infeasibility outcome, deterministic tie-breaking and complete transaction boundaries. Those semantics were outside the isolated Python numerical solve. Reproducibility here applies to the pinned CPU run and fixed ordering. It establishes neither CUDA equivalence nor cross-platform bitwise results for the experiment.

A bounded next investigation would separate **geometric correction from physical velocity response** on the captured pair and the static corner. Use resolved pre-impact history when it supplies a contact direction. Test unilateral normal velocity, inelastic wall work, pair impulse balance and energy explicitly before advocating a fallback when history contains no separating direction. Recovering an overlap at rest without a kinetic kick requires changing the velocity law or introducing a physical energy source. Retain the two measurements from this phase as independent gates rather than using a larger gap or a lower pressure residual as the sole objective.

## Reproduction and verification

The archived experiment is under `~/.local/share/maelstrom-experiments/phase11-pbf-contact-20261123.s0E7crqh/` on `ssh pc`. It includes the hashed protocol, `pbf_contact.py`, the Phase 10 capture reader, `audit_contact.py`, the controlled and evolved per-round JSON, the tighter-budget reruns and ordering checks, and the fresh native impact window. The standalone scripts require Python, NumPy 2.3.5 and SciPy 1.16.3. They read the retained Phase 10 raw inputs and write experiment output to a fresh directory. `README.md` in the archive gives the commands and output schema. `evidence.sha256` inventories the verified inputs, scripts, report and evidence.

The disabled baseline was built separately on the RTX 4070 from the exact Phase 7 source reconstructed in Phase 9. It used the retained trajectory harness, device 0, 128 threads and precise compute_89 CUDA arithmetic. Each of falling-block-20, falling-block-30, large impact and large impact with velocity effects matched the retained file byte for byte, including **all 1,920 accepted-step particle hashes and CFL records**. The reference build used unchanged simulation source and no replay hooks. The native window used Phase 10's original observation-only executable. The live production-source fingerprint matched `1834feba35c144fdbf4a6591e686edcd059181162fe1e38162ce567c519f828f`. Only this report was added to the workspace.

## References used

- <a id="ref-s004"></a> **S004** Macklin and Müller, *Position Based Fluids*. [Source record](../research/sources/004-macklin-muller-position-based-fluids.md)
