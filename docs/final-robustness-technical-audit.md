# Final robustness study: audit before implementation

Baseline inspected: main b17a03f, clean working tree. No source changes since the
published controlled ablation. All 76 executing-source ledger hashes match the
current files. Read the README/results index, ablation design/audit, uncertainty
workflow, generalization/robustness plan, production fuzzy classes, coordinator/
SQLite transactions, data preparation/training/evaluation, scenario generator,
retry/receipt/resume/watchdog and reporting implementations.

The actual publication has 225 research runs, all U0. Paired accuracy differences
are A2-A1=-.002563735, A3-A1=-.001283015, A4-A1=-.007333781 (45 pairs, three
partition assignments); offline changed-state fractions are .10/.19/.28.
These are motivation, not new evidence or a tuning objective.

## Verified scientific behavior

1. A1/A3/A4 map to fuzzy_topsis with crisp/history_based/error_calibrated widths.
   Every production decision uses FuzzyTopsisEngine, the same max-benefit/
   reciprocal-cost normalizer, weighted componentwise ideals, summed vertex
   distances and ascending integer-ID ties. Pure state has lambda=0 and no
   deficits; changing history after different selections is a treatment effect.
2. Criteria remain time .40 cost, Beta(1,1) reliability .35 benefit and previous
   local loss/(1+loss) .25 benefit. Feasibility observes RAM and noisy time against
   the deadline. Identical saved profiles/history yield identical candidate pools
   and point observations across width modes. Width can change scoring only.
3. ObservationUncertainty U0 has delta0; U1/U2 multiply time and probability by
   1+delta with delta in [-.1,.1]/[-.3,.3]. Time is epsilon-floored; probabilities
   clip to [0,1]. Thus realized probability error is censored near the bounds;
   nominal relative noise is not identical to realized error after clipping.
   CPU/RAM, previous-loss utility and simulation inputs are not perturbed.
4. Hash key observation-v1|trainingSeed|round|client|channel omits policy, run ID,
   scenario and partition. U1/U2 share standardized draws, scaled by magnitude;
   time/reliability have separate channels. Equal tuples receive identical draws.
   Cross-partition common randomness is intentional and will be disclosed;
   inference is conditional on the fixed shared exogenous/training seeds. No
   new noise definition is needed. Existing historical definitions stay intact.
5. ScenarioTrace uses independent SHA256 channels for availability/dropout/jitter
   over the entire population, omitting policy/scenario/partition. Only
   availability is read before selection. Worker duration/dropout/deadline
   outcomes are generated after local training. Observation noise cannot mutate
   the underlying ClientProfile resource values or true job inputs.
6. Reliability=(acceptedCount+1)/(selectedExecutedCount+2). All selected clients
   have execution/simulation results in committed rounds, otherwise the round
   fails atomically. Residual label is the same accepted boolean, including
   deadline/dropout rejection, not worker execution success. No denominator
   correction is warranted. Unselected clients have missing, not negative labels.
7. A4 retains nearest-rank q=.8, last32 residuals, minimum5, prior.1, cap.45.
   Residuals are committed after execution and used only in later decisions.
   Timing uses abs(effective-predicted)/max(predicted,epsilon); reliability uses
   absolute Bernoulli error; utility keeps prior.1. Membership supports are not
   confidence intervals. Selection-only calibration cannot identify population
   or unselected-client outcomes.
8. Model initialization and local batches use explicit paired seeds; local seed
   is trainingSeed+31*round+clientId. Preprocessing fits on train only. Proxy
   evaluation supplies every trajectory; held-out test is requested only at the
   last round, never for checkpoint selection. Existing SQLite commit atomically
   inserts round metrics and its snapshot, and safe receipts preserve retry IDs.

## Reservations and required extensions

The current inventory finds 201 recorded metadata/config references and no use
of seeds7001-7006. The evidence is saved at
artifacts/final-robustness-inspection/partition-inventory.json and must be pinned
again at batch creation. These are new client assignments of the same dataset,
not independent datasets or globally untouched test examples.

The previous reporter indexes contrasts without a scenario dimension and assumes
five policies. It must not be reused unchanged for this factorial experiment.
Keep legacy formulas/report outputs untouched; add dedicated scenario-aware
reporting. Reuse the existing experiment builder and recovery APIs. Add a
three-policy read-only replay endpoint and diagnostics, never a new selector.

Predeclare H1/H2/H3 on A3 Accuracy before any new training, retain all A1/A3/A4,
and use paired partition-level differences (seeds averaged within partition),
Bonferroni simultaneous intervals across the three primary contrasts and LOPO
sensitivity. A4/other metrics and mechanism associations remain exploratory.
No new results, favorable or otherwise, are asserted by this audit.

Analysis correction identified during implementation review: the old reporter's
drawdown expression can be negative on a strictly increasing trajectory. The
dedicated final reporter defines maximum drawdown as max(0, prior peak-current),
with a numerical regression test. This is versioned by the new study/report
protocol and applies equally to all three policies. Historical exports remain
unchanged; no scoring, training or uncertainty equation is corrected or retuned.
