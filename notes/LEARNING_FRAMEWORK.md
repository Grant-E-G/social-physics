# Two-pass learning framework

This repository studies mathematical social models without turning every paper
into an unlimited literature excavation. The provisional
[`mathematical_sociodynamics_study_plan.md`](mathematical_sociodynamics_study_plan.md)
sets the reading direction. This framework specifies what each completed project
should teach us.

Every project ends with two passes:

1. a **social-physics pass** about states, interactions, aggregation, dynamics,
   observables, and evidence; and
2. a **general social-inquiry pass** about constructs, rival explanations,
   reflexivity, institutions, values, and the limits of formalization.

The second pass becomes more important as the modeled social content becomes
less concrete.

## Pass 1: social physics and mathematical sociodynamics

This pass asks whether the micro-to-macro construction is coherent.

### Mechanism

- What are the agents, states, and elementary events or interactions?
- Which term, rate, payoff, or kernel represents each claimed mechanism?
- Does added complexity create a distinct state, constraint, time scale, or
  feedback, or merely absorb residual error?

### Mathematical passage

- What is exact: an ODE, jump process, master equation, game, or interaction
  rule?
- What is derived by mean field, closure, diffusion limit, time-scale
  separation, or numerical approximation?
- Which invariant domain, conservation law, stability condition, bifurcation,
  or finite-size effect controls the result?

### Emergence and scale

- Which macro-pattern follows robustly, and under which protocols?
- Could the same macro-pattern arise from a different micro-rule?
- What changes with population size, noise, network or spatial structure, and
  observation scale?

### Measurement and comparison

- What observation corresponds to the state and each reported statistic?
- Which parameter combinations are identifiable in principle?
- What was calibrated, what was held out, and what simple rival must the model
  beat?
- Does the result transport to a new seed, condition, population, or site?

The output is a bounded account of the model's explanatory reach, not a verdict
on the social phenomenon as a whole.

## Pass 2: general lessons for social inquiry

This pass asks what becomes hidden when social meaning is converted into a
mathematical state.

### Construct validity

A variable such as “opinion,” “panic,” “utility,” “identity,” or “influence” is
not self-defining. Record who supplied the category, what observations place a
person in a state, what variation is erased, and whether the state means the
same thing across groups and contexts.

### Equifinality and underdetermination

Different mechanisms often generate the same aggregate curve, equilibrium, or
phase transition. Treat observational equivalence as a result. State what new
measurement or intervention would distinguish the proposed mechanism from a
rival.

### Reflexivity and interpretation

People can anticipate, contest, learn, coordinate around, or strategically
respond to classifications and predictions. Ask whether the model is merely
observing a system or becoming part of the environment it models.

### Institutions and omitted structure

Pairwise interaction models can hide rules, organizations, media, law,
infrastructure, history, and asymmetric power inside an anonymous interaction
coefficient. Ask which collective structures constrain available actions and
whether representing them as interpersonal influence changes the explanation.

### Heterogeneity and aggregation

An average agent may describe no actual person. Check whether differences in
resources, roles, information, mobility, or exposure alter the qualitative
dynamics. Report when an aggregate regularity is produced by composition rather
than within-person behavior.

### Causal and predictive scope

A model that reconstructs a pattern is not necessarily causal, and a predictive
model is not necessarily explanatory. Name the intended use: conceptual toy,
mechanism demonstration, parameter estimation, forecast, counterfactual, or
decision support. Judge it against that use.

### Normative and distributional stakes

When results could guide policy or classification, ask who bears false
positives, false negatives, interventions, or surveillance. Efficiency and
stability are not neutral objectives. Record which outcomes and groups disappear
inside an aggregate score.

## Evidence ladder

Keep claims at the lowest level not yet passed:

| Level | Question answered |
|---|---|
| 1. Equation | Was the stated model implemented or derived correctly? |
| 2. Numerical | Does the computed result survive resolution and protocol checks? |
| 3. Phenomenological | Does the model robustly produce the target pattern? |
| 4. Measurement | Do the state and statistic correspond to observations? |
| 5. Comparative | Does the mechanism beat simple and plausible rivals? |
| 6. Transport | Does it work outside its calibration condition? |
| 7. Intervention | Do predicted changes survive a real or credible intervention? |

Passing one level is not evidence for every later level. A project may stop
honestly at any level.

## Bounded workflow

Use the study plan's model card, then add only four artifacts:

1. **Reconstruction:** one derivation and the smallest executable case.
2. **Claim table:** each important claim, its evidence level, and its current
   status.
3. **Stress test:** the cheapest perturbation or rival that could overturn the
   interpretation.
4. **Two-pass takeaway:** one page for the field-specific lesson and one page for
   the broader social lesson.

Do not make a full citation history a default deliverable. Follow citations only
when they resolve an ambiguity that changes the implementation, interpretation,
or next experiment.

## Anti-rabbit-hole stopping rules

For an ordinary paper project, begin with the source, one authoritative
synthesis if available, and at most one primary follow-up for each failure mode
actually encountered. Extend the search only when a new source could change one
of these:

- the equation being implemented;
- the boundary of the claim;
- the measurement or baseline;
- the diagnosis of a failed test; or
- the decision to continue the project.

Stop when the source model is reproducible, the claim is bounded, the most
important rival or failure case has been tested, and remaining questions would
constitute a different model or domain. Put those questions in a short
“possible next projects” list instead of treating them as debt.

## Reusable synthesis template

```text
Model and intended use:
Exact micro-level rule:
Approximation or closure:
Robust qualitative regimes:
Observable map:
Strongest evidence level reached:
Most important rival mechanism:
Known boundary condition:

Social-physics takeaway:
General social-inquiry takeaway:
One result worth carrying forward:
One tempting rabbit hole deliberately left closed:
```

The aim is cumulative judgment. Future projects should make it easier to see
which lessons recur across model families and which were artifacts of one paper.
