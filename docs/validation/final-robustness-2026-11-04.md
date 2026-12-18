# Final robustness implementation validation — 4 November 2026

Baseline main: `b17a03fefe5e88e79a0b73f81fc77381849cc837`.
See the [technical audit](../final-robustness-technical-audit.md) and
[frozen design and launch guide](../final-fuzzy-robustness.md).
This record describes implementation validation, not new Covertype findings.

## Automated verification

- Java: `gradlew.bat test bootJar --no-daemon` completed successfully;
  JUnit XML reports **96 tests, zero failures/errors**.
- Python: `python -m pytest ml-python/tests scripts/test_fairness_matched.py scripts/test_fuzzy_uncertainty.py scripts/test_frozen_e3_resume.py scripts/test_controlled_ablation.py scripts/test_final_robustness.py -q`
  completed with **61 passed**, one upstream Starlette/httpx deprecation warning.
- Production fuzzy selectors, worker, coordinator round execution, scenario
  generator, policy definitions, Python transport client and experiment repository
  were compared against the published ablation source SHA ledger and are unchanged.
- `git diff --exit-code -- results` and `git diff --check` passed.

## Actual process integration

Final-source smoke artifact: `artifacts/final-robustness-smoke/e941bbfeb8/summary.json`.
It reports **PASS**, 27 synthetic factorial research runs, 81 research rounds,
two separately labeled two-round audits and **85 committed rounds total**.
This reduced synthetic fixture is expressly rejected for Covertype production.

The smoke uses the real IDE Java entry point and independently owned Uvicorn
worker. It verifies no training in preflight; admission budget stop/resume; a hard
Java interruption inside an uncommitted round and restart; no duplicate commits;
final-checkpoint-only test evaluation; paired model/data/environment; all three
observation scenarios and policies; channel-specific read-only replay; rejection
of corrupted mechanism evidence; no retraining of completed runs; report-only
regeneration; all 13 figures; and survival of the manual worker after IDE exit.

Independent read-only verification also returned PASS for:

`artifacts/final-robustness-smoke/e941bbfeb8/research/fuzzy-robustness-final-20261104-201008-5d36b6`

This proves process integration on the small fixture, not full-run performance,
statistical power or robustness against every hardware/storage failure.

## Production preflight, not training

Saved resource/partition inventory:
`artifacts/final-robustness-inspection/preflight/preflight.json`.

| Quantity | Observed/planned |
| --- | --- |
| Research matrix | 324 runs × 70 = 22,680 rounds |
| Separate reproducibility audit | 2 runs × 2 = 4 rounds |
| Total including audits | 326 runs / 22,684 rounds |
| Partition seeds | 7001–7006, no conflicts in repository-visible prior evidence |
| Conservative full disk requirement including protected reserve | 53.99 GiB |
| Free D: space at preflight | 18.06 GiB |
| Historical timing sample | 100 rounds, median 1.408 seconds |
| Extrapolated training-only time | 8.87 hours, excludes preparation/replay/report overhead and future load |

The complete production matrix was **not started**. Current disk capacity does
not pass admission for an unlimited run. Add/move capacity or use explicit
incremental admission budgets; budgets preserve the full scientific design and
do not eliminate its eventual cumulative storage requirement. No research
evidence was deleted and no disk/provenance guard was lowered.

The fixed reused test-example pool, shared exogenous seeds and six-partition
inference limitations are disclosed in the protocol. Only real completed
production evidence can answer the preregistered research questions.
