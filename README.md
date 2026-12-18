# MiniFLS — Resource-Aware Federated Learning Simulator

> Trước khi cài lại máy: đọc [bàn giao nghiên cứu và hướng dẫn tiếp tục trên Ubuntu](docs/research-handoff-ubuntu-2026-12-18.md).
> Các kết quả và trạng thái thí nghiệm trong `artifacts/` được tổng hợp tại [hồ sơ kết quả nghiên cứu](docs/artifacts-research-summary-2026-12-18.md).

A research testbed built with **Java Spring Boot + Python/PyTorch + SimPy**, using CPU training with **100 logical clients**, **5 selected clients per round**, and **one active local training job** at a time. The primary dataset is **UCI Covertype**, with an **MLP 54 → 256 → 128 → 7** (47,879 parameters) by default. The original 54 → 128 → 64 → 7 baseline and its checkpoints remain supported.

The pipeline prepares data, selects clients in Java, trains each client from the same global checkpoint in PyTorch, simulates outcomes with SimPy, filters updates in Java, computes weights in method-specific Python packages, validates weights in Java, aggregates and evaluates in Python, and commits results to SQLite. Aggregation supports FedAvg and FedLBW. Selection supports Random, Feasible Random, Resource-aware, Fuzzy TOPSIS, Fuzzy TOPSIS with Fairness Credit, and Adaptive Fuzzy TOPSIS with Fairness Credit. Metrics, CSV/JSON exports, plots, and recovery after interruption are included.

The implementation follows the [Notion plan](https://app.notion.com/p/3fbb6ecc362380b29145ed0a5324deac). Smoke-test results do not establish that one algorithm outperforms another.

## Fuzzy uncertainty research workflow — 31 October 2026

The final planned [fuzzy uncertainty robustness and mechanism study](docs/final-fuzzy-robustness.md)
is implemented separately: **324 research runs / 22,680 rounds** across A1/A3/A4,
three alpha levels, U0/U1/U2, six new partition assignments and two training seeds.
It preserves the existing scoring engine and preregisters partition-aware H1–H3
contrasts. Start the manual Uvicorn worker and select **Final Fuzzy Robustness**
in IntelliJ. Read the [technical audit](docs/final-robustness-technical-audit.md)
and [validation/preflight record](docs/validation/final-robustness-2026-11-04.md)
before execution; the full matrix has not been launched.

The full historical workflow has completed: **167 runs / 11,554 rounds**, including
135 held-out E3 runs. See the [completed publication](results/research/fuzzy-uncertainty-20261031-004757-b6b730-full-20261103/README.md).

The new [controlled fuzzy uncertainty ablation](docs/controlled-fuzzy-ablation.md)
uses A1 zero-width Fuzzy TOPSIS as its causal control for A2/A3/A4. Its separate
pilot design is 40 runs; the predefined full matrix is 225 runs. Read the
[technical audit](docs/controlled-fuzzy-ablation-audit.md) and run preflight first.
The user-requested full Covertype ablation completed on4 November2026:
**225 research runs x70 rounds**, plus two2-round audits, totaling
**227 completed runs /15,754 committed rounds**. See the
[completed controlled ablation results](results/research/controlled-fuzzy-ablation-20261104-002235-69ac39/README.md).
The publication includes reports, figures, compressed round evidence and provenance.

For the requested manual worker and IntelliJ full225-run launch, select
**Controlled Fuzzy Ablation Full**; see the [full IDE launch guide](docs/intellij-controlled-ablation-full.md).
It skips the separate Covertype pilot and preserves an explicit predeclared full
protocol. Resource/provenance guards still apply.

For the existing frozen E3 batch, the requested **manual Uvicorn + IntelliJ**
launch is documented in [the IntelliJ resume guide](docs/intellij-frozen-e3.md).
Select **Resume Frozen E3**; it retains the original scientific JAR/policy lock
and avoids regenerating the completed pilot reports before resuming training.

The separate E0 → E1 → E2 → E4 → E3 workflow adds conventional Crisp TOPSIS,
observation-only uncertainty, residual-calibrated fuzzy widths and resumable
Windows watchdog launchers. Its default pilot contains 24 robustness runs plus
six calibration runs; locked confirmation contains 90 or 135 runs. Existing
completed F/L/E/Pareto evidence remains separate.

See the [two-terminal workflow and configuration guide](docs/fuzzy-uncertainty-workflow.md)
and [implementation validation](docs/validation/fuzzy-uncertainty-2026-10-31.md).
Current checks: 85 Java and 32 Python tests, plus real synthetic process recovery,
workflow and legacy integration checks. Production admission requires at least
8 GiB free disk and estimates the additional storage needed for confirmation.
The [Covertype pilot results](results/research/fuzzy-uncertainty-20261031-004757-b6b730/README.md)
now contain 32 completed experiments and 2,104 rounds. C1/C4/C5 are locked for
135 E3 confirmation runs. That historical pilot snapshot preserves the earlier
disk-blocked state; the separate full publication above contains the subsequent
completed confirmation. Completion alone does not establish superiority.

## Completed Covertype results — 29 October 2026

The held-out Pareto evaluation is complete: **60/60 runs, 70 rounds per run
(4,200 rounds)** across three unseen partitions, five training seeds and four
locked policies. The associated E0 audit completed **12/12 runs**. These are
real Covertype experiments, not synthetic smoke results.

- [Readable Pareto report](results/research/pareto-20261028-204148/pareto-tradeoff-summary.md)
- [Final results CSV](results/research/pareto-20261028-204148/pareto-tradeoff-results.csv)
- [Full JSON results and trajectories](results/research/pareto-20261028-204148/pareto-tradeoff-results.json)
- [Accuracy–fairness plot](results/research/pareto-20261028-204148/accuracy-gini-pareto.png)
- [E0 reproducibility report](results/research/pareto-20261028-204148/e0/reproducibility-audit.md)
- [All published results, archives and restoration instructions](results/README.md)
- [Completion and verification record](docs/validation/pareto-completed-2026-10-29.md)

P1/P2/P3 use fixed fairness lambdas .650/.675/.725; P4 uses the adaptive
controller, initially .300. Final scores use the test split; stability and
time-to-target use the proxy trajectory. Compare the reported partition-specific
trade-offs and paired differences; the protocol does not select an overall winner.

The archived run used build hash
`fda9679f2f0147106416d9779e40bb3da24e0e00deab3fe94c663dab296ab6df`.
After an export-time heap failure, the exact original runtime was reconstructed
and verified; 55 completed runs were reused and the remaining five were trained.
The current source adds streaming JSON export, streaming canonical hashes and
disk-backed research round histories. Its **80 Java tests and 23 Python tests
pass**. A new build requires its own E0 evidence and output folder; it must not
claim the archived runtime's identity.

## Installation on Windows

Requirements: **JDK 17+** (validated on 17; supports 21), **Python 3.11–3.13**, and network access for the initial dependency and Covertype downloads. Run PowerShell from the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install --upgrade pip
.\.venv\Scripts\python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python -m pip install -e 'ml-python[test]'
```

`ml-python/requirements-validated.txt` records the validated Windows environment. To reproduce it, run `pip install -r ml-python/requirements-validated.txt --extra-index-url https://download.pytorch.org/whl/cpu`, followed by `pip install --no-deps -e ml-python`. On Linux, use `.venv/bin/python` instead of the Windows Python path.

## Data preparation

```powershell
# Real dataset: train/proxy/test split of 435759 / 29051 / 116202.
.\.venv\Scripts\python -m minifls.data --dataset covertype --output artifacts/partitions/covertype-iid-42

# Non-IID data with the same seed; existing manifests cannot be overwritten.
.\.venv\Scripts\python -m minifls.data --dataset covertype --strategy dirichlet_label_skew --alpha 0.5 --output artifacts/partitions/covertype-dirichlet-42

# Synthetic data is intended for quick tests only.
.\.venv\Scripts\python -m minifls.data --dataset synthetic --output artifacts/partitions/synthetic-iid-42
```

Only the first ten numerical Covertype features are scaled, using statistics fitted on training data. Labels are mapped from 1–7 to 0–6. Proxy and test rows are excluded from client partitions. Other partition modes are `iid_quantity_skew` and `dirichlet_mixed_skew`. Each manifest stores seeds, indices, hashes, scaler statistics, and class histograms.

## Starting services and running experiments

The [controlled matrix workflow](docs/controlled-matrix.md) contains the existing A/B/C comparisons and the separate **F group for Fuzzy Multi-Criteria Decision Making (FMCDM)**. `MINIFLS_METHOD=fuzzy_matrix` calls `compareFuzzyClientSelection()` and runs F1–F5, producing six paired comparisons in one TXT report. It uses `configurations/fuzzy-matrix.json`: five seeds, 70 rounds, 100 clients, K=5, Non-IID alpha=.5 and FedAvg throughout.

The A/B/C comparison functions use `configurations/controlled-matrix.json`.
Their historical `matrix` dispatch is commented out in the current developer
entry point; enable the desired calls in `FerderatedsystemApplication.paperExperiment()`
before using that mode. The explicit F/L and research modes are available directly.

For the **fixed-lambda ablation L0–L5**, use `MINIFLS_METHOD=lambda_ablation` and `MINIFLS_LAMBDA_MATRIX_CONFIG=configurations/lambda-ablation.json`. It compares pure TOPSIS (lambda0), fixed lambdas .3/.5/.7/.9 and the existing adaptive controller with controlled settings, adds trajectory stability and slots changed vs raw TOPSIS, and writes `L-fixed-lambda-ablation.txt`. See [protocol, metrics and launch instructions](docs/lambda-ablation.md).

For Java **E0 reproducibility audit** (three repeats per policy and duration mode)
and **E1 fairness-matched M1–M7 validation / locked evaluation**, see
[Java research protocol and commands](docs/reproducibility-fairness-matched.md).
Modes are `reproducibility_audit`, `fairness_matched_validation` and
`fairness_matched_evaluation`; the new protocols preserve the existing F/L baselines.

After a `NO_MATCH` pilot, the separate **Held-out Pareto Trade-off Evaluation**
locks P1–P4 and compares 60 paired runs across unseen partitions without claiming
matched fairness. See [Pareto protocol, E0 gate, CLI and output paths](docs/pareto-tradeoff.md).

To select a paper-specific Python package from the Java application class or IDE, see
[method packages and environment configuration](docs/method-packages.md) and [.env.example](.env.example).
Set `MINIFLS_LAUNCH_ENABLED=false` for API-only startup. With launch enabled,
use an explicit supported method such as `heldout_pareto`, `pareto_workflow`,
`reproducibility_audit` or `lambda_ablation`. The current developer entry point
falls back to the manual E0 → validation → evaluation sequence for other values,
including `none`; inspect that entry point before launching long experiments.

```powershell
powershell -ExecutionPolicy Bypass -File scripts/start.ps1
.\.venv\Scripts\python -m minifls.experiment configurations/fedavg.json
```

The script builds Java and starts both services in hidden processes. It writes PIDs to `artifacts/processes.json` and logs to `artifacts/logs/`. Java listens at `http://127.0.0.1:8080`, Python at `http://127.0.0.1:8000`, and the Python OpenAPI UI is available at `/docs`.

| Configuration | Dataset | Selection / aggregation | Simulation |
| --- | --- | --- | --- |
| `configurations/fedavg.json` | Covertype IID | Random / FedAvg, 20 rounds | Disabled |
| `configurations/resource-aware-fedlbw.json` | Covertype Dirichlet | Resource-aware / FedLBW | CPU/RAM, availability, dropout, deadline |
| `configurations/smoke.json` | Synthetic | Random / FedAvg, 20 rounds | Heterogeneous |
| `configurations/fuzzy-matrix.json` | Covertype Non-IID | F1–F5 client selection / FedAvg, 70 rounds × 5 seeds | Shared heterogeneous traces |

The fuzzy matrix file is a batch protocol, not a single-experiment API body. See the [F1–F5 launch and result instructions](docs/controlled-matrix.md#nhóm-f--fmcdm-client-selection) and [mathematical specification](docs/fuzzy-mcdm-client-selection.md).

Each new run requires a unique `experimentId`. To continue a `FAILED` or `INTERRUPTED` run, use its original configuration with `--resume`:

```powershell
.\.venv\Scripts\python -m minifls.experiment configurations/fedavg.json --resume
Invoke-RestMethod http://127.0.0.1:8080/experiments
```

To start services manually, create the `artifacts` directory first and use two terminals:

```powershell
# Terminal 1, from the repository root; always use --workers 1.
.\.venv\Scripts\python -m uvicorn minifls.api:app --host 127.0.0.1 --port 8000 --workers 1

# Terminal 2
$env:MINIFLS_LAUNCH_ENABLED = 'false' # API only; explicit batch modes enable this.
cd ferderatedsystem
.\gradlew.bat bootRun
```

To stop services started by the script, run `powershell -ExecutionPolicy Bypass -File scripts/stop.ps1`. The stop script checks process identities before terminating services and their child processes. Environment settings: `MINIFLS_WORKSPACE`, `MINIFLS_WORKER_URL`, `MINIFLS_SERVER_PORT`, `MINIFLS_DATABASE`, and `MINIFLS_TORCH_THREADS`.

## Results and validation

Java and Python now log experiment/round/client progress, per-epoch training loss,
aggregation, server evaluation metrics and failures. Set `MINIFLS_LOG_LEVEL=DEBUG`
in both processes for detailed diagnostics; see [logging guide](docs/logging.md).

The SQLite database is stored at `artifacts/minifls.db`. The CLI exports `experiment.json`, `rounds.json`, and `metrics.csv` under `artifacts/results/<experimentId>/`. Snapshots include the manifest, Git commit, checkpoint, and client histories; the experiment record also stores the configuration. Round JSON includes selection decisions, statuses, model versions, weights, proxy losses, test metrics, physical wall time, and virtual time.

```powershell
.\.venv\Scripts\python -m minifls.plot artifacts/results/covertype-fedavg-42/metrics.csv
.\.venv\Scripts\python -m minifls.benchmark artifacts/partitions/covertype-iid-42 --epochs 5
.\.venv\Scripts\python -m pytest ml-python/tests -q
Push-Location ferderatedsystem
.\gradlew.bat test bootJar --no-daemon
Pop-Location
.\.venv\Scripts\python scripts/verify_e2e.py
```

The integration test starts services on separate ports, runs 100 clients for 20 rounds, checks exclusion of OOM/dropout/timeout updates, exercises FedLBW, and verifies crash recovery. CI runs the same checks on Linux.

CPU and RAM constraints are **virtual simulation**. Measured RSS belongs to the entire worker process. CPU scaling, `requiredRamMb`, and cold-start priors require benchmark calibration before drawing conclusions about resource efficiency. Virtual time depends on measured training duration; a fixed seed does not guarantee identical wall times. Logical clients do not require 100 processes or containers.

Fuzzy TOPSIS, fairness credit and adaptive fairness selectors are available through `MINIFLS_METHOD=fuzzy_matrix`; see [formulas, parameters, F1–F5 protocol and smoke validation](docs/fuzzy-mcdm-client-selection.md). FedProx, Oort, Lyapunov optimization and WAN emulation remain research extensions.

Further details: [architecture](docs/architecture.md), [API](docs/api-contract.md), [experiment protocol and requirement coverage](docs/experiment-protocol.md), and [validation results](docs/validation/README.md).
