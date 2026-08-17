# Historical source audit

## Sources checked

- Helbing and Molnár, *Social force model for pedestrian dynamics*, Physical
  Review E 51 (1995), DOI
  [`10.1103/PhysRevE.51.4282`](https://doi.org/10.1103/PhysRevE.51.4282), and its
  [1998 arXiv manuscript](https://arxiv.org/abs/cond-mat/9805244).
- Helbing and Molnár, *Self-Organization Phenomena in Pedestrian Crowds*,
  [arXiv:cond-mat/9806152](https://arxiv.org/abs/cond-mat/9806152).
- Helbing, Molnár, and Schweitzer, *Computer Simulations of Pedestrian Dynamics
  and Trail Formation*,
  [arXiv:cond-mat/9805074](https://arxiv.org/abs/cond-mat/9805074).

## What the companion material adds

The self-organization paper says lanes form only above a critical density and
that their number depends on both width and density. It predicts that doorway
oscillation frequency rises with passage width and falls with passage length.
It also defines efficiency and discomfort measures that could support later
facility-design work.

The companion presentation writes the dynamics directly for actual velocity,
whereas the detailed 1995 article distinguishes preferred velocity from capped
realized velocity. That is a model-presentation difference, not authority to
silently replace Eqs. (10)–(12) in this replication.

## What remains unresolved

None of the checked primary manuscripts specifies the numerical integration
method or timestep, random seed, complete arrival process, exact initial states,
the operational lane-count rule, or a complete doorway geometry/population
protocol. No contemporaneous author source code was located. Exact numerical
reproduction of Figures 2–5 therefore remains unsupported.

The later papers are useful sensitivity evidence, but they do not retroactively
turn missing 1995 protocol details into known facts.

For the forward citation chain, model critiques, and recommended successor
experiments, see [`LITERATURE_REVIEW.md`](LITERATURE_REVIEW.md).
