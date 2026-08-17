# Literature review: what followed the 1995 social-force model

Last link check: **2026-08-17**.

## Scope and method

This is a selective forward citation chain, not a bibliometric census. The root
is [Helbing and Molnár's 1995 model](https://doi.org/10.1103/PhysRevE.51.4282).
Follow-up works were selected when they did
at least one of four things: changed the model's equations, tested a stated
mechanism with trajectories or controlled experiments, established a numerical
or conceptual failure, or synthesized the model family. Citation paths were
followed through the major reviews and then checked against the primary paper.

Every cited work below links to a DOI landing page or another durable first-party
record. Publisher access may require a subscription; open versions are linked
where they materially improve reproducibility.

## Short synthesis

The 1995 paper is best understood as the start of a **model family**, not a
single parameterization that later work steadily confirmed. It introduced a
compact second-order mechanism capable of producing collective patterns. Later
work split into several branches:

1. **Dense-crowd extensions** added pedestrian radii, body compression, sliding
   friction, and herding to study evacuation and crushing.
2. **Normal-walking repairs** added self-stopping, velocity dependence,
   collision prediction, limited vision, and group interaction.
3. **Empirical work** calibrated forces from trajectories and tested both
   microscopic paths and macroscopic flow-density relations.
4. **Mathematical critiques** showed that overlap, backward motion,
   oscillation, discontinuities, and parameter coupling are structural or
   numerical risks, not merely implementation mistakes.
5. **Alternative formulations** replaced acceleration-based repulsion with
   cognitive direction/speed rules, time-to-collision interactions, or
   collision-free first-order velocity models.

The consistent lesson is not “add one better force.” It is to declare the
behavioral regime, choose a model variant for that regime, test simple failure
cases before collective phenomena, calibrate on one dataset, and validate on a
different condition with multiple microscopic and macroscopic metrics.

## Citation-chain map

```text
Helbing & Molnár 1995: preferred velocity + social potentials
|
+-- Helbing, Farkas & Vicsek 2000: radii + contact + friction + panic
|   +-- Lakoba et al. 2005: repair counterintuitive small-system behavior
|   +-- Parisi et al. 2009: self-stopping for normal flow
|   +-- Sticco et al. 2020: re-examine friction and dense fundamental diagrams
|
+-- empirical specification
|   +-- Johansson et al. 2007: evolutionary calibration from video
|   +-- Moussaïd et al. 2009: controlled binary-avoidance experiments
|   +-- Corbetta et al. 2015: probabilistic parameters and model comparison
|   +-- García et al. 2023: joint micro/macro sensitivity and validation
|
+-- anticipation and cognition
|   +-- Chraibi et al. 2010: generalized centrifugal-force model
|   +-- Zanlungo et al. 2011: explicit collision prediction
|   +-- Moussaïd et al. 2011: visual direction/speed heuristics
|   +-- Karamouzas et al. 2014: empirical time-to-collision power law
|   +-- Tordeux et al. 2016: collision-free speed model
|
+-- critique and synthesis
    +-- Chraibi et al. 2011: force-model pathologies
    +-- Köster et al. 2013: discontinuities and numerical mollification
    +-- Kretz 2015: parameter conditions for oscillation
    +-- Chen et al. 2018: model-family review
    +-- Cordes et al. 2023: second-order stability in single-file motion
    +-- Jain et al. 2025: common-scenario experimental benchmark
```

Arrows denote an intellectual/model lineage, not a claim that every descendant
uses the exact 1995 equations.

## 1. From point-like social repulsion to dense-crowd contact

[Helbing, Farkas, and Vicsek (2000)](https://doi.org/10.1038/35035023)
is the most influential descendant, but it is not the untouched 1995 model. It
adds finite radii, normal body forces, tangential sliding friction, and a herding
rule. These additions make physical contact and high-density evacuation
representable and produce the faster-is-slower and clogging results usually
associated with the “social-force model.” They also introduce new coefficients
whose values and interpretation must be calibrated.

[Lakoba, Kaup, and Finkelstein (2005)](https://doi.org/10.1177/0037549705052772)
showed that parameter values used in the evacuation model can give
counterintuitive behavior for isolated pedestrians and small groups. Their
repairs improved those base cases at the price of more mechanisms and
parameters. This established a recurring tradeoff: fixing a visible pathology
can make the model harder to identify and audit.

For ordinary rather than competitive flow,
[Parisi, Gilman, and Moldovan (2009)](https://doi.org/10.1016/j.physa.2009.05.027)
found that the model missed doorway-specific flows and the fundamental diagram.
They added a self-stopping mechanism so pedestrians reduce propulsion instead
of continuously pushing into people ahead. The behavioral distinction matters:
body compression may be plausible in a crush, while anticipatory stopping is
needed in cooperative walking.

Later, [Sticco et al. (2020)](https://doi.org/10.1016/j.ssci.2019.08.041)
reported that the dense-flow model can generate an incorrect fundamental
diagram and showed that changing friction could recover qualitative empirical
behavior. This is evidence that friction is not a harmless implementation
detail; it can determine the macroscopic regime.

**Recommendation:** implement contact as an explicitly named 2000-style variant
with radii, body compression, and friction. Do not use it to silently “repair” a
1995 replication, and do not transfer its parameters between normal and panic
conditions without validation.

## 2. Calibration and individual-level evidence

[Johansson, Helbing, and Shukla (2007)](https://doi.org/10.1142/S0219525907001355)
used video trajectories and evolutionary optimization to estimate interaction
parameters and angular dependence. This was an important shift from selecting
parameters because a collective picture looked plausible to fitting the
individual paths that generate the picture.

[Moussaïd et al. (2009)](https://doi.org/10.1098/rspb.2009.0405)
argued that individual-level experimental verification was missing. Controlled
avoidance experiments produced a behavioral map of direction and speed changes,
revealed a side-selection bias amplified by reciprocal interaction, and
supported a binary-interaction model that reproduced asymmetric bidirectional
lanes. Lane formation therefore depends on a symmetry-breaking behavioral
choice that a perfectly symmetric deterministic implementation may omit.

Pedestrians are not always independent agents.
[Moussaïd et al. (2010)](https://doi.org/10.1371/journal.pone.0010047)
measured roughly 1,500 social groups and found density-dependent group shapes
and a flow cost from maintaining communication. A model intended for natural
crowds needs group membership and social attraction; fitting isolated-person
repulsion alone is not sufficient.

[Corbetta, Muntean, and Vafayi (2015)](https://doi.org/10.3934/mbe.2015.12.337)
treated parameters probabilistically, estimating uncertainty rather than only a
best point and comparing alternative force structures by data fit. This is a
better template when several parameter combinations explain the same observable.

[Kretz, Lohmiller, and Sukennik (2018)](https://doi.org/10.1177/0361198118786641)
made the identifiability problem explicit: many parameters are not directly
measurable, one parameter changes several behaviors, and one behavior can depend
on several parameters. They recommend relating parameters to interpretable
outputs such as maximum density, capacity, queue extent, and clearance time.

**Recommendation:** use multi-condition calibration, retain parameter
uncertainty, and reserve entire runs or geometries for validation. Score
trajectory displacement, collision/overlap, speed, clearance, flow-density, and
collective organization together; no single fitted metric identifies the model.

## 3. Anticipation instead of distance-only reaction

The 1995 elliptical potential contains a form of anticipation, but much later
work makes collision prediction explicit and velocity-dependent.

[Chraibi, Seyfried, and Schadschneider (2010)](https://doi.org/10.1103/PhysRevE.82.046111)
introduced the generalized centrifugal-force model with velocity dependence and
elliptical volume exclusion, targeting overlap and oscillation while fitting
fundamental diagrams in narrow and wide corridors.

[Zanlungo, Ikeda, and Kanda (2011)](https://doi.org/10.1209/0295-5075/93/68005)
had agents predict the place and time of their next collision. After calibration
against laser-tracked controlled trajectories, this formulation described the
trajectory set better than the compared social-force specifications.

[Moussaïd, Helbing, and Theraulaz (2011)](https://doi.org/10.1073/pnas.1016507108)
went further from a force interpretation. Their model separates a visual choice
of walking direction from speed adaptation based on the distance to obstruction.
It reproduced both individual trajectories and several collective patterns,
suggesting that explicit perception and decision rules can be simpler and more
behaviorally legible than adding pair potentials.

[Karamouzas, Skinner, and Guy (2014)](https://doi.org/10.1103/PhysRevLett.113.238701)
inferred an interaction law across several trajectory datasets. Interaction
energy collapsed as a power law of projected time to collision, not physical
separation. The result directly challenges distance-only repulsion and supports
anticipatory state variables.

[Tordeux, Chraibi, and Seyfried (2016)](https://doi.org/10.1007/978-3-319-33482-0_29)
proposed a first-order collision-free speed model. Body exclusion is built into
the admissible speed rather than recovered from stiff acceleration forces. It
can reproduce standard self-organization patterns at low computational cost,
but changes the ontology of the model and should be compared as an alternative,
not called the same equations.

**Recommendation:** the strongest next comparison for this repository is not a
larger 1995 parameter grid. Compare three declared mechanisms on the same held-
out scenes: the 1995 elliptical force, explicit time-to-collision interaction,
and a collision-free speed model. Include a constant-velocity baseline.

## 4. Mathematical and numerical critiques

[Chraibi et al. (2011)](https://doi.org/10.3934/nhm.2011.6.425)
synthesized intrinsic problems of force-based pedestrian models: interpenetration,
unrealistic oscillations and velocities, conceptual confusion about Newton's
laws, and difficulty choosing the driving direction at exits. Their generalized
centrifugal model addresses some but not all of these problems.

[Köster, Treml, and Gödel (2013)](https://doi.org/10.1103/PhysRevE.87.063305)
showed that collisions and instabilities can persist even with small timesteps
because the right-hand side can be nondifferentiable or discontinuous. They
proposed mollifying the problematic terms. Timestep refinement alone therefore
cannot validate a discontinuous model; smoothness and event geometry must also
be inspected.

[Kretz (2015)](https://doi.org/10.1016/j.physa.2015.07.002)
derived conditions under which oscillations appear or can be excluded and found
that elliptical specification II is less prone to oscillation than the circular
form. He also proposed oscillatory cases as software-verification tests. A model
can be implemented correctly and still have an undesirable exact solution.

The [single-file review by Cordes et al. (2023)](https://doi.org/10.1007/978-3-031-46359-4_6)
places these problems in a wider stability framework. Second-order force models
inherit overlap and oscillation difficulties familiar from optimal-velocity
traffic models; reaction and anticipation times govern local and string
stability. First-order speed or time-gap models are credible comparators rather
than merely simplified approximations.

**Recommendation:** add analytic stability and collision-free invariants to the
test suite. Report negative velocity, overlap duration, maximum acceleration,
path curvature, and sensitivity to both integration step and force smoothing.

## 5. Macroscopic claims need independent experiments

The literature also revises some widely repeated collective claims.
[Seyfried et al. (2009)](https://doi.org/10.1287/trsc.1090.0263)
used controlled bottleneck experiments and found width effects that challenge a
single context-free specific-flow capacity. Geometry and experimental protocol
cannot be reduced to doorway width alone.

The faster-is-slower effect is likewise conditional.
[Haghani and Sarvi (2019)](https://doi.org/10.1016/j.tra.2019.02.007)
found faster-is-faster in their experiments until behavior escalated from
competitive motion to forceful shoving. Desired speed is not a sufficient proxy
for panic, competitiveness, or contact behavior.

[García et al. (2023)](https://doi.org/10.1016/j.physa.2023.128461)
combined parameter sensitivity with microscopic collision avoidance and
macroscopic bottleneck/fundamental-diagram targets. They found that asymmetric
limited visual range was required for quantitative agreement. This supports a
multi-scale validation design rather than fitting only flow or only trajectories.

Finally, [Jain et al. (2025)](https://doi.org/10.17815/CD.2025.191)
benchmarked five force-based models against controlled low-to-moderate-density
tasks: obstacle avoidance, head-on passing, overtaking, and obstacle-maze
navigation. Even the best model scored only 57.14% under their scheme. Common
failures included overlap, getting stuck on a collinear obstacle, abrupt turns,
speed deviations, and inability to overtake. Reproducing a crowded lane or
bottleneck does not establish competence in ordinary walking.

## 6. Review-level conclusions

[Chen et al. (2018)](https://doi.org/10.1080/01441647.2017.1396265)
classified improvements by pedestrian attributes, individual and crowd motion,
self-organization, special cases, and calibration. Their central warning is that
most improvements solve a specific problem. They called for quantitative rather
than qualitative assessment, comparison among competing improvements,
sensitivity analysis, and validation in more motion base cases.

Across the chain, six critiques recur:

| Critique | Why it matters | Recommended response |
|---|---|---|
| Distance-only reaction | People anticipate collision and choose a side | Add relative velocity/time-to-collision or explicit visual choice |
| No body exclusion | Agents overlap and can tunnel through thin walls | Declare radii/contact or use a collision-free velocity constraint |
| Second-order oscillation | Plausible parameters can create backward or ringing motion | Derive stability bounds, include velocity dependence, or test first-order models |
| Coupled parameters | A good aggregate fit can hide non-identifiability | Fit multiple outputs and report uncertainty/sensitivity |
| Qualitative validation | Lane-like images do not establish trajectory accuracy | Use held-out micro and macro benchmarks plus baselines |
| Missing behavioral layers | Route choice, stopping, groups, and panic are conflated with forces | Separate operational motion from tactical goals and scenario-specific behavior |

## 7. Implications for this repository

The current replication already confirms several literature concerns: weak lane
order despite a plausible count, close approaches and wall artifacts, protocol
sensitivity, and poor one-frame prediction relative to constant velocity. The
next work should proceed in this order:

1. **Add failure-case benchmarks first.** Reproduce head-on passing, stationary
   obstacle avoidance, overtaking, single-file following, and stopping at a
   blocked exit. Record failures before changing the equations.
2. **Create separately named variants.** Implement `social_force_2000_contact`,
   `time_to_collision`, and `collision_free_speed`; never select among them via
   a hidden flag on the 1995 model.
3. **Use physical body geometry.** Report overlap area and duration, not only
   center distance. Give walls thickness or enforce continuous collision
   constraints.
4. **Separate desired state from measured velocity.** Infer destination and
   desired speed using only information available at prediction time. Evaluate
   several horizons, not only one frame.
5. **Calibrate hierarchically.** Estimate free speed and relaxation from
   isolated motion, avoidance from binary interactions, and dense contact from
   bottleneck/fundamental-diagram data. Do not fit all terms to one crowd movie.
6. **Validate out of condition.** Hold out entire participants, runs, densities,
   geometries, and ideally experimental sites. Always retain constant-velocity
   and simple collision-free baselines.
7. **Quantify uncertainty and stability.** Use seed distributions, parameter
   sensitivity, posterior or profile uncertainty, timestep refinement, and
   analytic stability tests.
8. **Limit claims by regime.** Normal corridor walking, cooperative bottleneck
   motion, and high-density competitive evacuation require different evidence
   and may require different models.

## Verified reference list

- Helbing, D., and P. Molnár. “Social Force Model for Pedestrian Dynamics.”
  *Physical Review E* 51 (1995): 4282–4286.
  [doi:10.1103/PhysRevE.51.4282](https://doi.org/10.1103/PhysRevE.51.4282).
- Helbing, D., I. Farkas, and T. Vicsek. “Simulating Dynamical Features of Escape
  Panic.” *Nature* 407 (2000): 487–490.
  [doi:10.1038/35035023](https://doi.org/10.1038/35035023).
- Lakoba, T. I., D. J. Kaup, and N. M. Finkelstein. “Modifications of the
  Helbing–Molnár–Farkas–Vicsek Social Force Model for Pedestrian Evolution.”
  *Simulation* 81 (2005): 339–352.
  [doi:10.1177/0037549705052772](https://doi.org/10.1177/0037549705052772).
- Johansson, A., D. Helbing, and P. K. Shukla. “Specification of the Social
  Force Pedestrian Model by Evolutionary Adjustment to Video Tracking Data.”
  *Advances in Complex Systems* 10 (2007): 271–288.
  [doi:10.1142/S0219525907001355](https://doi.org/10.1142/S0219525907001355).
- Parisi, D. R., M. Gilman, and H. Moldovan. “A Modification of the Social Force
  Model Can Reproduce Experimental Data of Pedestrian Flows in Normal
  Conditions.” *Physica A* 388 (2009): 3600–3608.
  [doi:10.1016/j.physa.2009.05.027](https://doi.org/10.1016/j.physa.2009.05.027).
- Moussaïd, M., D. Helbing, S. Garnier, A. Johansson, M. Combe, and G. Theraulaz.
  “Experimental Study of the Behavioural Mechanisms Underlying Self-Organization
  in Human Crowds.” *Proceedings of the Royal Society B* 276 (2009): 2755–2762.
  [doi:10.1098/rspb.2009.0405](https://doi.org/10.1098/rspb.2009.0405).
- Seyfried, A., O. Passon, B. Steffen, M. Boltes, T. Rupprecht, and W. Klingsch.
  “New Insights into Pedestrian Flow Through Bottlenecks.” *Transportation
  Science* 43 (2009): 395–406.
  [doi:10.1287/trsc.1090.0263](https://doi.org/10.1287/trsc.1090.0263).
- Moussaïd, M., N. Perozo, S. Garnier, D. Helbing, and G. Theraulaz. “The Walking
  Behaviour of Pedestrian Social Groups and Its Impact on Crowd Dynamics.”
  *PLOS ONE* 5 (2010): e10047.
  [doi:10.1371/journal.pone.0010047](https://doi.org/10.1371/journal.pone.0010047).
- Chraibi, M., A. Seyfried, and A. Schadschneider. “Generalized Centrifugal-Force
  Model for Pedestrian Dynamics.” *Physical Review E* 82 (2010): 046111.
  [doi:10.1103/PhysRevE.82.046111](https://doi.org/10.1103/PhysRevE.82.046111).
- Zanlungo, F., T. Ikeda, and T. Kanda. “Social Force Model with Explicit
  Collision Prediction.” *EPL* 93 (2011): 68005.
  [doi:10.1209/0295-5075/93/68005](https://doi.org/10.1209/0295-5075/93/68005).
- Chraibi, M., U. Kemloh, A. Schadschneider, and A. Seyfried. “Force-Based Models
  of Pedestrian Dynamics.” *Networks and Heterogeneous Media* 6 (2011): 425–442.
  [doi:10.3934/nhm.2011.6.425](https://doi.org/10.3934/nhm.2011.6.425).
- Moussaïd, M., D. Helbing, and G. Theraulaz. “How Simple Rules Determine
  Pedestrian Behavior and Crowd Disasters.” *PNAS* 108 (2011): 6884–6888.
  [doi:10.1073/pnas.1016507108](https://doi.org/10.1073/pnas.1016507108).
- Köster, G., F. Treml, and M. Gödel. “Avoiding Numerical Pitfalls in Social
  Force Models.” *Physical Review E* 87 (2013): 063305.
  [doi:10.1103/PhysRevE.87.063305](https://doi.org/10.1103/PhysRevE.87.063305).
- Karamouzas, I., B. Skinner, and S. J. Guy. “Universal Power Law Governing
  Pedestrian Interactions.” *Physical Review Letters* 113 (2014): 238701.
  [doi:10.1103/PhysRevLett.113.238701](https://doi.org/10.1103/PhysRevLett.113.238701).
- Corbetta, A., A. Muntean, and K. Vafayi. “Parameter Estimation of Social Forces
  in Pedestrian Dynamics Models via a Probabilistic Method.” *Mathematical
  Biosciences and Engineering* 12 (2015): 337–356.
  [doi:10.3934/mbe.2015.12.337](https://doi.org/10.3934/mbe.2015.12.337).
- Kretz, T. “On Oscillations in the Social Force Model.” *Physica A* 438 (2015):
  272–285.
  [doi:10.1016/j.physa.2015.07.002](https://doi.org/10.1016/j.physa.2015.07.002).
- Tordeux, A., M. Chraibi, and A. Seyfried. “Collision-Free Speed Model for
  Pedestrian Dynamics.” In *Traffic and Granular Flow ’15* (2016): 225–232.
  [doi:10.1007/978-3-319-33482-0_29](https://doi.org/10.1007/978-3-319-33482-0_29).
- Chen, X., M. Treiber, V. Kanagaraj, and H. Li. “Social Force Models for
  Pedestrian Traffic—State of the Art.” *Transport Reviews* 38 (2018): 625–653.
  [doi:10.1080/01441647.2017.1396265](https://doi.org/10.1080/01441647.2017.1396265).
- Kretz, T., J. Lohmiller, and P. Sukennik. “Some Indications on How to Calibrate
  the Social Force Model of Pedestrian Dynamics.” *Transportation Research
  Record* 2672 (2018): 228–238.
  [doi:10.1177/0361198118786641](https://doi.org/10.1177/0361198118786641).
- Haghani, M., and M. Sarvi. “When ‘Push’ Does Not Come to ‘Shove’: Revisiting
  ‘Faster Is Slower’ in Collective Egress of Human Crowds.” *Transportation
  Research Part A* 122 (2019): 51–69.
  [doi:10.1016/j.tra.2019.02.007](https://doi.org/10.1016/j.tra.2019.02.007).
- Sticco, I. M., G. A. Frank, F. E. Cornes, and C. O. Dorso. “A Re-Examination of
  the Role of Friction in the Original Social Force Model.” *Safety Science* 121
  (2020): 42–53.
  [doi:10.1016/j.ssci.2019.08.041](https://doi.org/10.1016/j.ssci.2019.08.041).
- García, A., D. Hernández-Delfin, D.-J. Lee, and M. Ellero. “Limited Visual Range
  in the Social Force Model: Effects on Macroscopic and Microscopic Dynamics.”
  *Physica A* 612 (2023): 128461.
  [doi:10.1016/j.physa.2023.128461](https://doi.org/10.1016/j.physa.2023.128461).
- Cordes, J., M. Chraibi, A. Tordeux, and A. Schadschneider. “Single-File
  Pedestrian Dynamics: A Review of Agent-Following Models.” In *Crowd Dynamics,
  Volume 4* (2023): 143–178.
  [doi:10.1007/978-3-031-46359-4_6](https://doi.org/10.1007/978-3-031-46359-4_6).
- Jain, K., I. S. Dalal, S. Prawesh, and A. Tripathi. “Benchmarking Pedestrian
  Dynamics Models for Common Scenarios: An Evaluation of Force-Based Models.”
  *Collective Dynamics* (2025): A191.
  [doi:10.17815/CD.2025.191](https://doi.org/10.17815/CD.2025.191).

## Link audit and open versions

The canonical links above were resolved during the 2026-08-17 review. Open
versions useful for reading or reproduction include:

- [1995 manuscript on arXiv](https://arxiv.org/abs/cond-mat/9805244)
- [Johansson et al. calibration manuscript](https://arxiv.org/abs/0810.4587)
- [Moussaïd et al. controlled-experiment article](https://pmc.ncbi.nlm.nih.gov/articles/PMC2839952/)
- [Generalized centrifugal-force manuscript](https://arxiv.org/abs/1008.4297)
- [Moussaïd et al. cognitive-model manuscript](https://arxiv.org/abs/1105.2152)
- [Karamouzas et al. time-to-collision manuscript](https://arxiv.org/abs/1412.1082)
- [Kretz oscillation manuscript](https://arxiv.org/abs/1507.02566)
- [Collision-free speed manuscript](https://arxiv.org/abs/1512.05597)
- [Cordes et al. single-file review manuscript](https://arxiv.org/abs/2308.07451)
- [Jain et al. benchmark manuscript and data description](https://arxiv.org/abs/2501.05106)

“Link checked” means the identifier resolved to the named work; it does not mean
that the publisher grants free full-text access.
