# Figure captions and accessible descriptions

These descriptions can be reused as captions or alt text in a public article.
Every generated figure also has a `.figure.json` provenance sidecar.

## Equation explainers

- **Interaction curve:** Two exponentially decreasing curves share horizontal
  separation in meters. Potential is read on the left axis and force magnitude
  on the right; both are largest at close range and approach zero quickly.
- **Elliptical geometry:** Nested elongated contours extend ahead of a pedestrian
  moving to the right. Orange arrows point away from the moving pedestrian and
  show that anticipation makes the interaction depend on angle as well as
  distance.
- **Perception weight:** A polar step function has weight one through the
  200-degree forward field and weight 0.5 behind the pedestrian.
- **Relaxation:** Actual speed rises exponentially from zero toward the dashed
  desired-speed line, with most of the gap closed within a few relaxation times.

## Numerical and simulation figures

- **Timestep convergence:** Log-log lines for final velocity and position error
  fall as the Euler timestep is halved. This validates a toy integration case,
  not crowd behavior.
- **Lane snapshot:** Filled blue and open orange circles mark opposite desired
  directions in a rectangular corridor. A mixed snapshot must not be described
  as lanes merely because a count estimator returns a plausible number.
- **Lane metrics:** The noisy bin estimator and smoother kernel estimator are
  shown over time for both count and order. Count and order must be interpreted
  together.
- **Lane-width sweep:** Seed means and standard-deviation bars are compared with
  the paper's dashed linear relation. Agreement in count is qualified by weak
  kernel order and frequent close approaches.
- **Doorway snapshot:** Opposing groups approach a central gap between two black
  wall segments. Points on the far side indicate crossings; diagnostics must be
  checked for apparent wall tunneling.
- **Doorway flux:** Signed spikes show individual sample-to-sample crossings;
  cumulative curves show totals in each direction. Alternating isolated spikes
  are not necessarily sustained flow bursts.
- **Doorway sensitivity:** Three panels show throughput, direction switches, and
  the fraction of seeds with barrier-crossing artifacts versus door width for
  two group sizes.

## Validation figures

- **Estimator validation:** The kernel method is exact in the controlled
  synthetic benchmark; the bin estimator makes occasional one-lane errors. This
  does not validate either method against human judgments of ambiguous scenes.
- **Empirical check:** Observed kernel order is plotted against the mean crowd in
  each Jülich run. A second panel shows that constant velocity has much lower
  held-out one-frame prediction error than either social-force parameter set.
