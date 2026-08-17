# Blinded lane-count review protocol

Synthetic scenes establish that the two automated estimators can recover clean,
known patterns. They do not establish that either estimator agrees with people
on ambiguous crowd configurations. This protocol makes that remaining step
concrete without presenting it as completed.

## Review packet

Select frames before looking at estimator output:

- 24 simulated frames, balanced across the four corridor widths and sampled
  from distinct seed/time combinations after the first 20 seconds;
- 24 empirical frames, balanced as evenly as possible across runs and corridor
  widths; and
- 12 clean synthetic controls, two for each known count from one through six.

Render every frame with identical marker sizes and axis orientation. Remove
condition names, run names, times, estimator output, and source labels. Assign a
random `frame_id` and keep the identity key separate until ratings are frozen.
Do not mirror frames, because doing so would add an unnecessary transformation.

## Reviewer prompt

> A lane is a visually continuous transverse band whose walkers predominantly
> share one travel direction. Count such bands from one side of the corridor to
> the other. Enter 0 when no stable lane interpretation is defensible, and mark
> `ambiguous` when two counts seem comparably plausible. Do not infer a count
> from the corridor width or total crowd size.

Use at least three reviewers who have not seen the automated counts. Each
reviewer records `lane_count`, `ambiguous`, confidence from 1 to 5, and an
optional short note in a copy of
[`results/manual_lane_review_template.csv`](results/manual_lane_review_template.csv).

## Analysis fixed in advance

1. Report exact agreement and mean absolute error for each estimator against
   the median nonzero human count.
2. Report pairwise exact agreement among humans and the fraction of frames with
   at least one `ambiguous` rating. Do not collapse ambiguity into agreement.
3. Confirm that each reviewer recovers at least 10 of the 12 synthetic controls;
   report failures rather than excluding the reviewer after seeing real-frame
   results.
4. Stratify estimator agreement by simulated versus empirical source only after
   unblinding. Keep the full per-frame table as a compact derived result.
5. Treat disagreement as measurement uncertainty. Do not tune the estimator on
   these 48 evaluation frames; use a new development packet if revision is
   needed.

This requires independent human judgments and therefore cannot be completed by
the simulation code alone.
