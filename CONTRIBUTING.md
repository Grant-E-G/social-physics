# Contributing

Contributions that make a result easier to understand, reproduce, or challenge
are welcome.

## Adding a replication

1. Create `projects/<short_project_name>/README.md` with the citation, question,
   scope, and honest claim level.
2. Preserve the research plan and record every assumption not fixed by the
   source.
3. Put executable code in `src/social_physics/<short_project_name>/`; do not
   copy shared helpers until the projects actually need different behavior.
4. Add deterministic equation checks before crowd-scale demonstrations.
5. Save raw inputs and outputs. A figure should be regenerable without rerunning
   its simulation.
6. Keep generated bulk outputs out of Git. Commit only small reference data when
   it materially helps learning or regression testing.

## Code style

- Prefer Python with type checking for educational and visualization work;
  prefer Rust when a project has demonstrated performance needs.
- Prefer pure functions and NumPy arrays to mutable object graphs.
- Keep equation numbers beside their implementation.
- Use a fixed random seed for every experiment.
- Do not hide a source parameter or an added assumption behind a default.
- Use Black-compatible formatting through Ruff, lint aggressively, and run the
  test suite before opening a change.

## Scientific communication

Separate equation correctness, numerical convergence, qualitative reproduction,
and empirical validation. A successful simulation at one level is not evidence
for the next one. Document surprising or negative results rather than tuning
them away silently.

Check links in a public Markdown document with:

```bash
python scripts/check_links.py path/to/document.md
```
