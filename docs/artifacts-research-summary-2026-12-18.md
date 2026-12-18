# Tổng kết kết quả nghiên cứu trong `artifacts/` (18/12/2026)

Tài liệu này đọc các báo cáo, trạng thái workflow, bảng số và SQLite **trực tiếp từ
`artifacts/`** tại `D:\research\federated-system`, rồi đối chiếu với bản công bố
trong `results/`. Một checkpoint cho mỗi vòng hoặc một snapshot được chép lại
không phải một thí nghiệm độc lập. Các con số dưới đây không cộng các bản pilot,
retry, export và smoke trùng nhau vào tổng nghiên cứu chính.

## Kết luận để dùng cho nghiên cứu kế tiếp

Trong controlled ablation trên Covertype và U0, thay đổi độ rộng fuzzy thực sự
làm đổi tập client được chọn, nhưng **không cải thiện Accuracy cuối một cách nhất
quán** so với fuzzy zero-width A1. A3 (history) có tín hiệu thuận lợi tại
alpha=0,1; khoảng bất định theo partition vẫn chứa 0. A4 (calibrated) có mean
Accuracy thấp hơn A1 nhiều nhất trong ba treatment. E2/E4 chỉ là screening trên
proxy; E3 so C1 với C4/C5 khác cả công thức TOPSIS nên không tách được hiệu ứng
độ rộng. Chưa có kết quả Covertype cho ma trận robustness cuối dưới U0/U1/U2.

## Bản đồ toàn bộ nhóm kết quả

| Nhóm trong `artifacts/` | Trạng thái và kết quả chính | Bản dễ đọc trong Git |
| --- | --- | --- |
| `research/controlled-fuzzy-ablation/full/` | Một lần khởi tạo bị chặn do thiếu dung lượng: 0 run; lần sau hoàn tất **225 research runs × 70 rounds**, cộng hai audit 2 rounds. Chỉ lấy lần hoàn tất. | [Báo cáo và bằng chứng](../results/research/controlled-fuzzy-ablation-20261104-002235-69ac39/README.md) |
| `research/fuzzy-uncertainty/` | **167/167 runs, 11.554 rounds**: E2 24 run, E4 thêm 6 run, E3 135 run. Pilot cũ là tập con, không cộng lần nữa. | [Full publication](../results/research/fuzzy-uncertainty-20261031-004757-b6b730-full-20261103/README.md) |
| `research/pareto-20261028-204148/` | **60/60 runs × 70 rounds** trên ba partition, thêm E0 12 runs riêng; Phase A là `NO_MATCH`, Phase B là Pareto comparison. | [Báo cáo Pareto](../results/research/pareto-20261028-204148/pareto-tradeoff-summary.md) |
| `research/fairness-matched/`, `research/retry-20261028-183037/`, `fairness-matched/` | Validation đầu dở dang vì worker unavailable; retry E1 hoàn tất **42 runs × 70 rounds** trên proxy nhưng kết luận vẫn là `NO_MATCH`. Không có held-out fairness-matched confirmation. | [Phụ lục F/L và fairness](../results/research-synthesis-20261104/agent-legacy-context.vi.md) |
| `research/reproducibility-audit/`, `research/pareto-*/e0/` | E0: 12/12 run; replay deterministic cho decision/model/metric khớp. Measured duration làm một số trajectory phân kỳ, nên không suy ra tái lập tuyệt đối trên máy khác. | [Audit E0](../results/research/reproducibility-audit/reproducibility-audit.md) |
| `comparisons/` | Các matrix A/B/C, F và L lịch sử; một số batch Covertype 20/70 rounds, các batch khác chỉ synthetic 1–3 rounds. Xem bảng cụ thể bên dưới. | [Phân tích legacy](../results/research-synthesis-20261104/agent-legacy-context.vi.md) |
| `seed45-audit/` | Điều tra đợt giảm mạnh Accuracy round cuối của F5; giữ cả failure mode và dữ liệu từng client. | [Phân tích legacy](../results/research-synthesis-20261104/agent-legacy-context.vi.md) |
| `benchmarks/`, `validation/`, `results/` | Centralized baseline; kiểm tra MLP lớn; ba run Covertype 20 rounds đã xuất metrics. Đây là baseline/validation, không thêm vào 450 run nghiên cứu chính. | [Validation index](validation/README.md) và [result index](../results/README.md) |
| `final-robustness-inspection/`, `final-robustness-smoke/` | Inventory seed, preflight và synthetic smoke. **324-run full matrix chưa chạy**. | [Giao thức final robustness](final-fuzzy-robustness.md) |
| Các thư mục `*-smoke/`, `e2e/`, `logging-smoke/`, `worker-retry-smoke/` | Kiểm tra chức năng, khôi phục, transport, logging hoặc workflow; thường dùng synthetic data và ít rounds. Không dùng để khẳng định hiệu quả Covertype. | [Validation index](validation/README.md) |
| `models/`, `partitions/`, `logs/`, `model-release-backup/` | Tensor/checkpoint, mảng dữ liệu, log và hồ sơ bảo tồn; là vật liệu tái kiểm tra/resume, không tự tạo thêm kết luận thống kê. | [Hồ sơ dữ liệu](research-data-inventory-2026-12-12.md) |

Hai thư mục `archive-roundtrip-test-0yuz7v6y/` và
`minifls-results-np906b0_/` bị từ chối truy cập trong lần kiểm kê 18/12; **không
thể xác nhận nội dung hiện tại** của chúng. Bản kiểm kê 12/12 ghi thư mục thứ hai
có 4 tệp, khoảng 1,47 GiB. [Danh mục mới](data-inventory/research-summary-20261218-135658.json)
ghi 524.583 tệp đọc được trong `artifacts/` và `results/`, không phải số tệp
thí nghiệm độc lập.

## 1. Controlled fuzzy uncertainty ablation: phép so sánh nhân quả chính

Nguồn gốc: `artifacts/research/controlled-fuzzy-ablation/full/fuzzy-uncertainty-20261104-002235-69ac39/`.
`status.json` ghi 227/227 hoàn tất (225 research + 2 audit), `integrity-report`
không có anomaly. A0 là conventional Crisp để tham chiếu; A1–A4 chung fuzzy
engine, criterion và feasibility, chỉ khác cách tạo width. Mỗi policy có 45 runs:
ba alpha × ba partition assignments × năm training seeds. Tất cả chỉ dùng U0.

| Policy | Accuracy cuối trung bình | Macro-F1 | Vai trò |
| --- | ---: | ---: | --- |
| A0 conventional Crisp | 69,3935% | 0,3942 | Tham chiếu công thức |
| A1 fuzzy zero-width | 69,5139% | 0,3933 | Control chính |
| A2 fixed width | 69,2575% | 0,3961 | Width cố định |
| A3 history width | 69,3856% | 0,3980 | Width theo lịch sử |
| A4 calibrated width | 68,7805% | 0,3977 | Width theo residual |

Paired Accuracy A2−A1 = **−0,256 pp**, A3−A1 = **−0,128 pp**,
A4−A1 = **−0,733 pp**. Các khoảng t khám phá lấy ba partition means đều cắt 0;
45 seed/condition pairs không phải 45 partition độc lập. Riêng alpha=0,1,
A3−A1 = **+1,062 pp**, cả ba partition means dương nhưng khoảng khám phá vẫn
cắt 0. Replay cùng input đổi selected set ở 10%/19%/28% trạng thái tương ứng
A2/A3/A4. Điều này chứng minh width ảnh hưởng quyết định, chưa chứng minh
client mới giúp học tốt hơn. Trong mọi controlled run A1–A4 tại alpha=1,0,
minority recall theo hai lớp train hiếm nhất bằng 0; cần báo cáo Macro-F1 và
recall cùng Accuracy. Xem [phân tích độc lập](../results/research-synthesis-20261104/agent-analysis.vi.md).

## 2. Fuzzy workflow E0–E4

Nguồn gốc: `artifacts/research/fuzzy-uncertainty/fuzzy-uncertainty-20261031-004757-b6b730/`.
E0 đo **84.495** outcome của client đã được chọn và **1.438.045** trường hợp
không quan sát được outcome; vì selection bias, các sai số/calibration chỉ có
nghĩa điều kiện trên client đã chọn. E1 replay cho thấy conventional Crisp và
fuzzy zero-width khác chuẩn hóa/khoảng cách, nên C4−C1 không cô lập fuzzy width.

E2: 24 runs (C1–C4 × U0/U1/U2 × hai seeds), một partition, alpha=0,5, đọc proxy.
C4−C1 proxy Accuracy là −0,830/+0,764/+1,134 pp ở U0/U1/U2; khi so với
fuzzy zero-width C2 cùng formulation, chênh lệch là −0,005/+0,824/−0,091 pp,
không có lợi ích tăng đơn điệu theo noise. E4 thêm sáu run C5; C5−C4 qua sáu
cặp proxy trung bình +0,298 pp, sample SD 2,236 pp: chỉ là screening.

E3: **135 held-out runs × 70 rounds**, C1/C4/C5 trên ba alpha, ba partition
assignments và năm seeds, U0. Mean final Accuracy C1/C4/C5 lần lượt
**68,909% / 69,628% / 69,487%**. C4−C1 dương 0,718 pp, C5−C1 dương 0,578 pp,
nhưng so sánh này đổi cả formulation. Không diễn giải nó thành tác dụng riêng
của uncertainty. Test chỉ ở final checkpoint; proxy là trajectory.

## 3. Fairness, Pareto và nghiên cứu lịch sử

Fairness matching ban đầu giữ 17 result rows không cân bằng và một run `FAILED`
do worker unavailable. Retry E1 có 42/42 runs, bảy policies M1–M7, hai
partitions và ba seeds; final validation dùng **proxy**. Dù feasible coverage=1,
policy gần nhất M4 vẫn vượt tolerance Gini/staleness, nên kết luận đúng là
**NO_MATCH**. Không có phép so adaptive và fixed ở cùng fairness đã được chứng
minh từ batch này. Sau đó Pareto P1/P2/P3 fixed λ=0,650/0,675/0,725 và P4
adaptive chạy 60 held-out runs. Mean Accuracy P1/P2/P3/P4 tương ứng
**70,872% / 70,073% / 69,960% / 71,187%**; opportunity Gini
**0,501 / 0,480 / 0,386 / 0,561**. Trade-off đổi theo partition; không có
policy thắng trên mọi mục tiêu. Một số lớp hiếm có recall cuối bằng 0.

Các matrix lịch sử trong `artifacts/comparisons/`:

| Batch Covertype | Quy mô | Kết quả đọc được | Giới hạn |
| --- | --- | --- | --- |
| A/B/C `20261025-170857` | 20 rounds, seeds 42–44 | Model nhỏ/lớn mean Accuracy 70,083/70,426%; FedAvg/FedLBW 65,150/67,748% trong block riêng. | Không phải ablation uncertainty. |
| C `20261025-180444` | 25 runs × 70 rounds | Random/FedAvg 65,208%; resource-aware/FedAvg 69,675%; random/FedLBW 69,662%; resource-aware/FedLBW 69,340%; feasible-random/FedAvg 63,048%. | Các block selection và aggregation không có cùng causal contrast fuzzy width. |
| F `20261025-210944` | 25 runs × 70 rounds, một partition | F1/F2/F3/F4/F5 mean Accuracy 63,048/67,877/70,101/67,253/67,685%; F3 có participation tập trung hơn F5. | Năm seeds không phải năm partitions. |
| L `20261025-233756` | 30 runs × 70 rounds, một partition | L0–L5 mean Accuracy 68,731/62,541/67,899/66,673/67,576/70,312%; λ lớn hoặc adaptive có thể mở rộng feasible coverage. | Trade-off, không có kết luận superiority chung. |

Trong F seed45, F5 rơi từ Accuracy **72,256% ở round69 xuống 57,718% ở
round70**; năm update đều hoàn tất. Phân rã cho thấy tỷ lệ lớp 2 trong mẫu train
client được chấp nhận tăng mạnh, nhưng chưa chứng minh nguyên nhân drift. Giữ
seed này trong phân tích. Các F/L có timestamp mới hơn với 1–3 rounds là
**synthetic smoke**, không thay thế batch Covertype trên.

## 4. Baseline, SQLite và bằng chứng để tái sử dụng

`artifacts/benchmarks/centralized-42.json`: centralized Covertype, 5 epochs,
Accuracy **78,158%**, Macro-F1 **0,6264**, worst-class recall **0,2264**.
Không so trực tiếp với FL 70 rounds như một thí nghiệm ghép cặp.
`artifacts/validation/large-mlp-smoke-1a42e6f557.json` chỉ xác nhận đường
chạy MLP 47.879 tham số với hai client; Accuracy 48,760% sau một bước và
worst-class recall 0 là smoke, không phải kết quả học cuối. Ba thư mục
`artifacts/results/covertype-*` có 20 dòng round metrics mỗi run, gồm FedAvg,
FedAvg validated và resource FedLBW.

Đọc `artifacts/minifls.db` ở chế độ SQLite read-only cho thấy **158 experiment
records**: 152 `COMPLETED`, 5 `INTERRUPTED`, 1 `FAILED`, và **9.464 round rows**.
Database này chứa baseline và matrix lịch sử, kể cả run trước retry; các con số
đó **không cộng thêm** vào 450 research runs chính. Database, model binary,
checkpoint receipts và partition arrays vẫn cần nếu muốn đánh giá metric mới,
kiểm tra tensor hoặc tiếp tục training. [Bộ dữ liệu gọn cho paper](../results/research-synthesis-20261104/README.md)
đã chứa run, round, paired, partition, recall và provenance cho các phân tích
được công bố.

## Cách đếm và giới hạn bảo tồn

Ba study công bố chính có **450 research runs phân biệt**: controlled 225,
fuzzy workflow 165 (24 E2 + 6 E4 + 135 E3), Pareto 60; tổng **31.500 research
rounds**. Hai audit của controlled, hai audit của fuzzy, E0 Pareto, F/L và
fairness validation được ghi riêng. `artifacts/models/` có hơn 513 nghìn tệp
theo kiểm kê; nhiều tệp là checkpoint/receipt theo round, không phải run mới.

`results/` trên Git giữ báo cáo và exports đã công bố, **không giữ toàn bộ
`artifacts/`**. Hồ sơ Release cho model/research evidence còn ở trạng thái
`PRESERVATION INCOMPLETE`; đừng reset ổ chứa dữ liệu gốc nếu cần khôi phục
checkpoint, SQLite hoặc mọi byte của evidence. Xem
[bàn giao Ubuntu](research-handoff-ubuntu-2026-12-18.md) và
[hồ sơ bảo tồn](research-preservation-resume.md).
