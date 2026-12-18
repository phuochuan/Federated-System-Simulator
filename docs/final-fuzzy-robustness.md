# Final planned fuzzy uncertainty robustness and mechanism study

Baseline audit: [final-robustness-technical-audit.md](final-robustness-technical-audit.md).
Protocol `final-fuzzy-robustness-v1` is separate from all completed publications.
No selector, normalization, criterion, width equation or training algorithm is added.
All prior study outputs/policy locks remain immutable.

## Fixed design and registration

| Axis | Fixed values |
| --- | --- |
| Policies | A1 zero-width, A3 history_based, A4 error_calibrated |
| Alphas | 0.1, 0.5, 1.0 |
| Observation scenarios | U0, U1, U2 |
| New assignment seeds | 7001, 7002, 7003, 7004, 7005, 7006 |
| Training/model seeds | 42, 43 |
| Rounds | 70 |

**324 research runs /22,680 research rounds**. Two2-round executing-build
reproducibility audits are separately labeled/excluded: **326 runs /22,684 rounds**
including audits. A0/A2, channel-only training matrices and extra algorithms are
not admitted. The initial repository inventory found no use of7001-7006;
the launcher rechecks recorded assignment evidence and saves the reservation.

All runs use Covertype, splitSeed42, train-only fitted preprocessing,100 clients,
K5, MLP54-256-128-7, FedAvg, epoch1, batch32, LR.01. Required RAM600MB, deadline10s,
availability.9/dropout.05/jitter.1 and deterministic virtual duration.0005 seconds/
sample retain the validated environment. Target Accuracy.7 is measured on proxy.
All intermediate evaluations are proxy; test is requested only at round70.
There is no best-test checkpoint selection, policy promotion or parameter tuning.

The configuration is `configurations/fuzzy-robustness-final.json`.
Before any research training the workflow pins `preregistration.json`,
`planned-matrix.json` and `policy-lock.json`, including source/runtime/config,
all hypotheses, the fixed three-policy set and the historical replay input hash.
Registration is immutable on restart. This is the final planned training stage;
completion requests research synthesis, not another automated method search.

## Primary hypothesis family

Let G(alpha,U)=Accuracy_A3-Accuracy_A1 for a paired assignment/training seed.

- H1: G(.1,U2). Practical positive relevance threshold+.005 absolute Accuracy
  (+.5 percentage points), not a power guarantee or equivalence margin.
- H2: G(.1,U2)-G(.1,U0). Positive means reduced relative noise degradation;
  A3 can still be worse than A1 under U2 when H1 remains negative.
- H3: [G(.1,U2)-G(.1,U0)]-[G(1.,U2)-G(1.,U0)]. Alpha.5 is an intermediate
  condition, with its own exploratory degradation contrast.

Form the paired seed contrast within each assignment, then average seeds42/43.
The **six partition assignments** are the inferential units. Alpha/noise/policy
conditions within one assignment and the two training seeds are dependent repeats.
Report all seed pairs descriptively and all six assignment effects separately.

Primary H1/H2/H3 A3 Accuracy intervals use two-sided partition Student-t with
Bonferroni alpha=.05/3, yielding simultaneous approximate family coverage95%.
No interval/classification is promoted from incomplete partitions. With six
clusters, normality is unverified and power limited; these are conditional
approximations, not guaranteed generalization. Zero empirical variance is not
treated as certainty. Export mean/median/SD, signs/ties, standardized partition
effects and leave-one-assignment-out means/range. Positive adjusted intervals
support a positive contrast only under the stated assumptions; negative intervals
are unfavorable, crossing intervals inconclusive. Practical relevance is reported
separately for H1. No equivalence/TOST analysis is claimed.

A4 and Macro-F1/loss/minority recall/stability/fairness/efficiency contrasts are
secondary exploratory analyses with unadjusted partition intervals. Their
improvement is not proof of Accuracy improvement. Negative results and missing/
failed conditions remain visible. Do not treat324 model runs as324 independent
replications or select favorable seeds.

## Observation boundary and paired randomness

The unchanged observation-v1 generator uses SHA256(trainingSeed,round,client,
channel). U1/U2 use the same standardized draws scaled to relative10%/30%.
Time is epsilon-floored, probability is clipped to[0,1]. U0 adds no observation
noise but retains availability/dropout/jitter. No CPU/RAM, previous-loss utility,
dataset or true job duration is mutated. Time/reliability switches exist for
read-only channel replay; both are enabled in every research training run.

Nominal relative draws match across paired policies. Actual absolute errors can
differ after policies acquire different histories or clipping occurs. On the
same immutable input, all three receive identical points and candidate pools;
only widths differ. Across observation scenarios the estimated deadline pool may
change, and this is logged separately from score correlation on common candidates.

Common draws also span assignments and observation scenarios: inference is
conditional on the fixed shared training/exogenous seeds. The whole-population
availability/dropout/jitter ScenarioTrace is policy/noise independent. Separate
hashed `observation-traces/` contain reference probes reconstructing relative
noise, explicitly outside selector inputs. Selectors never receive these trace
payloads, actual errors, future dropout/jitter/outcomes or test scores.

Reliability remains accepted-given-selected-executed-v1 with Beta(1,1), including
dropout/deadline rejection. A4 uses only past committed absolute relative time
and Bernoulli reliability residuals: q.8/window32/minimum5/prior.1/cap.45;
utility remains the prior width. TFN membership supports are not confidence
intervals. Histories may diverge as a legitimate downstream treatment effect.

## Mechanism evidence

- **M1:** Paired A1/A3/A4 replay uses identical pre-decision profiles/history.
  Record Spearman, Kendall tau-b, top-K overlap/Jaccard, changed selected clients,
  K-boundary margins, selected/unselected score separation, widths, endpoint
  clipping, saturation, cold start, fallback and history counts. Online replay
  must reproduce the committed actual policy selection exactly.
- **M2:** `observation-calibration.csv` separates injected observation error,
  baseline forecast error against nominal simulated input, realized jitter,
  physical worker elapsed time, nominal versus clipped probability, Brier bins,
  past-history maturity, fallback/caps, dropout, deadlines and accepted labels.
  Signed identity: effective-observed=(nominal-base)+(effective-nominal)-
  (observed-base). Only executed selected clients have outcomes; unselected/
  unavailable outcomes stay missing, with missing-cohort counts reported.
- **M3:** `decision-quality.csv` records observed selected utility, training-only
  label coverage/entropy/counts, accepted ratio, local loss, coverage/staleness/
  participation diagnostics and next proxy Accuracy change. Changes from an
  older local loss span different global models; they are not marginal
  learning contributions. No unselected-client counterfactual training is done.
- **M4:** Paired final learning and system effects are experimental contrasts.
  Within policy/alpha/scenario, exploratory correlations between assignment-mean
  mechanism summaries and Accuracy are associations, not identified mediation.
- **M5:** Up to60 predetermined evenly sampled published immutable inputs are
  replayed under U0/U1/U2 with timing-only, reliability-only and both channels.
  No new FL matrices result. Source conditions and hashes are retained.

Online replay samples predeclared rounds1/35/70 from every research run, bounding
analysis cost; other actual outcomes/trajectories are streamed from every round.
Replay timing includes JVM warmup/order/load and is diagnostic, not a randomized
performance benchmark. Width statistics represent these sampled decision states,
not independent population observations. Cached replay requests exclude outcomes.

## Outputs and definitions

`final-robustness-results.json`, `final-run-results.csv`, `paired-condition-effects.csv`,
`partition-hypothesis-effects.csv` and `final-robustness-report.md` contain all
conditions, primary/secondary effects, LOPO and explicit incompleteness.
`learning-trajectories.csv`, `per-class-recall.csv`, `mechanism-ranking.csv`,
`mechanism-widths.csv`, `observation-calibration.csv` and `decision-quality.csv`
support mechanism analysis. `figures/` has13 PNG/SVG views including Accuracy/
Macro-F1 trajectories, gains across noise/alpha, primary/partition/LOPO effects,
rank changes, width/residuals, class diversity and fairness tradeoffs.

Minority recall averages the two least frequent **training** classes, not classes
chosen by test performance. Tail SD uses the last10 proxy rounds; maximum
drawdown is the largest nonnegative drop from a previous proxy peak. This
nonnegative definition fixes an old reporter edge case without rewriting old
reports. `simulatedOnlySeconds` excludes server overhead; `virtualSeconds`
retains the legacy cumulative simulation+measured-server-overhead definition.
Physical worker/round times are elapsed wall times on a CPU-only worker,
not hardware CPU-cycle measurements. Selector overhead is separate.

## Launch: manual worker and IntelliJ

Start the worker from repository root using the existing command:

```powershell
.\.venv\Scripts\python.exe -m uvicorn minifls.api:app --host 127.0.0.1 --port 8000
```

In IntelliJ reload the `ferderatedsystem` Gradle module/shared configurations,
choose JDK17 and Run **Final Fuzzy Robustness**. It invokes the existing Java
IDE launcher with `--stage=robustness --run-budget=0 --round-budget=0`.
Zero budgets mean all324 runs. The actual scientific JVM uses a pinned JAR,
512MiB heap and a bounded coordinator watchdog. The manual worker is not started,
restarted or stopped by the IDE launcher. Startup waits for compatible readiness.

For a terminal-only launch, these are the two primary commands, both from the
repository root. Start the worker first; alternatively the coordinator waits for
readiness. IntelliJ users run **Final Fuzzy Robustness** instead of command 1.

Command 1 — Java coordinator with the existing pinned-build supervisor:

```powershell
$env:MINIFLS_STUDY='fuzzy-robustness-final'; $env:MINIFLS_FUZZY_MODE='full'; .\.venv\Scripts\python.exe scripts/research_watchdog.py java
```

Command 2 — independently owned Python worker:

```powershell
.\.venv\Scripts\python.exe -m uvicorn minifls.api:app --host 127.0.0.1 --port 8000
```

For command 1, set `MINIFLS_FUZZY_MODE` to `preflight` or `report-only`, or set
`MINIFLS_FUZZY_RUN_BUDGET` / `MINIFLS_FUZZY_ROUND_BUDGET` before invoking the
supervisor. These correspond to the IntelliJ arguments below. Do not run the
terminal coordinator and the IntelliJ coordinator concurrently.

Program arguments `--mode=preflight` produce counts/resources without training;
restore `--mode=run` (or omit mode) to execute. `--mode=report-only` regenerates
cached/disk reports without a worker or retraining. `--run-budget=N` and
`--round-budget=M` limit admissions, including audits, while retaining the full
324-condition design. Round budgets reserve remaining rounds before admitting
a run. The two initial audits are2 rounds each, not a pilot study.

Output pointer: `artifacts/research/fuzzy-robustness-final/active-batch.json`.
Each unique batch uses its own database, protocol, source/runtime/build ledger,
datasets, traces, mechanism cache/index and reports. Re-run the same configuration
to resume; compatible completed runs are verified and reused. A different output
root requests a new study family and must pass unused-partition checks again.

## Resources, recovery and limitations

Full storage planning uses measured300KB checkpoint/receipt and220KB SQLite row
bounds,160MiB per dataset assignment,512MiB diagnostics/build/log allowance,
four audit rounds and8GiB protected free reserve. The full324-run matrix requires
about54GiB conservatively. Admission planning accounts for already prepared
assignments and completed runs. Smaller budgets do not remove accumulated
storage needs. Preflight also reports a bounded historical physical-round timing
sample, with preparation/replay/IO/load limitations; no one-night guarantee.
One Uvicorn process, Torch thread1, Java heap512MiB and streamed analytics fit
the established8GB memory plan, with OS/IDE/page-cache overhead still relevant.

Existing atomic SQLite commits, idempotent checkpoint receipts, identical retry
IDs, bounded transport retries, runtime checks and verified interrupted-round
resume are reused. Mechanism caches have input/protocol/runtime hashes; changes
or corruption fail closed. The final evidence index is pinned before completion.
Critical outputs use atomic writes/fsync. No evidence/checkpoints are deleted.
Hard IDE stop cleans owned coordinator/controller children; the independent
manual worker survives. Manual sleep/power loss/unavailable disk are not repaired
by an HTTP retry. Keep immutable sources/configs during the batch.

Check completion.json COMPLETED, integrity-report.json passed=true,324 completed
research runs and separately two audits. BUDGET_REACHED requests another run of
the same batch; BLOCKED requires inspecting lastError. Verify read-only with the
venv and `scripts/verify_final_robustness_batch.py <batch-folder>`.

Six assignments are new partitions of the same Covertype examples. The fixed
test pool has been inspected in previous studies; it is not new untouched data.
Inference targets this simulator and conditional assignment/randomness design,
not arbitrary devices/datasets or population-wide uncertainty calibration.
Negative/inconclusive results are valid final outcomes. There is no automatic
follow-up optimization or favorable-seed search.
