# Bàn giao nghiên cứu MiniFLS trước khi cài Ubuntu (18/12/2026)

**Tổng kết kết quả đọc trực tiếp từ `artifacts/`:**
[artifacts-research-summary-2026-12-18.md](artifacts-research-summary-2026-12-18.md).

**Ảnh chụp mới nhất:** [tóm tắt kiểm kê 18/12/2026](data-inventory/research-summary-20261218-135658.json)
và [danh mục từng tệp](data-inventory/research-files-20261218-135658.jsonl.gz).
Lần quét này đọc được **524.583 tệp / 79.270.327.486 byte** trong `artifacts/`
và `results/`, SHA-256 của danh mục nén là
`bef8e1f9706e7dd422d002b2d5297c2f44dcb227b7caa94621244580c5a52b6a`.
Hai thư mục `artifacts/archive-roundtrip-test-0yuz7v6y/` và
`artifacts/minifls-results-np906b0_/` báo **Access is denied**, nên tổng số mới
*không bao gồm nội dung hai thư mục này* và không thể coi là kiểm kê đầy đủ.
Riêng bản kiểm kê 12/12 từng ghi 4 tệp / 1.578.821.615 byte trong thư mục thứ hai.
Chênh lệch giữa hai lần quét không chứng minh dữ liệu đã bị xóa; trước khi reset
cần kiểm tra quyền truy cập và sao lưu độc lập những thư mục này nếu còn cần.

## Doc truoc khi reset may

Tai lieu nay la ban do de tiep tuc nghien cuu tu repository `D:\research\federated-system`.
GitHub luu ma nguon, giao thuc, bao cao va cac bo ket qua da xuat ban; mot ban tom tat
khong the khoi phuc cac byte cua tep chua duoc sao luu. **Khong coi viec push Git la
backup day du cua `artifacts/`.** Xem [kiem ke chi tiet](research-data-inventory-2026-12-12.md)
va [trang thai bao ton](research-preservation-resume.md) truoc khi xoa phan vung Windows.

## Ban do du an

| Noi luu | Noi dung | Sau khi clone Git |
| --- | --- | --- |
| `README.md`, `docs/` | Kien truc, giao thuc, huong dan chay va kiem chung | Co |
| `ferderatedsystem/` | Java Spring Boot: chon client, dieu phoi, tong hop va workflow | Co, tru build cache |
| `ml-python/` | PyTorch/SimPy: du lieu, huan luyen, danh gia va API worker | Co, tru virtualenv |
| `configurations/`, `scripts/` | Cau hinh va cong cu chay, phan tich, khoi phuc | Co |
| `results/` | Bao cao, bang so, hinh, provenance, archive da cong bo | Co neu push thanh cong |
| `artifacts/` | Checkpoint, SQLite, partition arrays, log va du lieu thuc thi cuc bo | Khong; duoc `.gitignore` bo qua |
| `funchinese/` | Mot Git repo rieng ve ung dung hoc tieng Trung, co remote rieng | Khong thuoc MiniFLS Git |
| `funchinese-node_modules-partial-20261130/` | Thu vien Node cuc bo chua hoan chinh | Khong |

Danh muc metadata cua tung tep trong `artifacts/` va `results/` nam o
[data-inventory](data-inventory/). No ghi duong dan, kich thuoc va thoi gian sua;
**khong chua noi dung tep**. Xem ban chup moi nhat trong thu muc do. Thu muc
`.venv/`, `.gradle/`, `build/`, `.idea/` va dependency cache khong can cho viec doc
ket qua da xuat ban, nhung can cai lai de chay phan mem.

## Ket qua co the dung cho nghien cuu tiep

1. [Tong hop bang chung va gioi han suy luan](../results/research-synthesis-20261104/README.md):
   450 research runs phan biet, 31.500 research rounds. Ket luan chinh la thay
   doi fuzzy width co the doi tap client duoc chon, nhung chua cho thay loi ich
   Accuracy nhat quan. Doc cung [phan tich tieng Viet](../results/research-synthesis-20261104/agent-analysis.vi.md),
   cac CSV run/paired/partition, va [kiem toan](../results/research-synthesis-20261104/evidence-audit.json).
2. [Controlled fuzzy ablation](../results/research/controlled-fuzzy-ablation-20261104-002235-69ac39/README.md):
   225 run x 70 round, them hai audit 2 round; A1 la zero-width causal control
   cho A2/A3/A4. Chay tren U0, khong ket luan robustness U2.
3. [Fuzzy MCDM day du](../results/research/fuzzy-uncertainty-20261031-004757-b6b730-full-20261103/README.md):
   167 run / 11.554 round, trong do 135 run E3 held-out; protocol va policy lock
   nam trong publication.
4. [Pareto Covertype](../results/research/pareto-20261028-204148/pareto-tradeoff-summary.md):
   60 run x 70 round tren ba partition chua thay, nam training seed va bon policy;
   12 E0 audit rieng. Doc trade-off theo partition thay vi chon mot winner chung.
5. [Cac ket qua va cach restore archive cu](../results/README.md): gom F/L, E0,
   fairness-matched, smoke va archive co manifest/checksum. Du lieu smoke khong
   phai bang chung Covertype de dua ra ket luan khoa hoc.

## Viec nghien cuu dang do

[Final fuzzy robustness protocol](final-fuzzy-robustness.md) va
[technical audit](final-robustness-technical-audit.md) dinh nghia 324 run / 22.680
round tren A1/A3/A4, alpha 0.1/0.5/1.0, U0/U1/U2, sau partition assignment moi
va hai training seed. Theo ho so hien co, **full matrix chua duoc chay**; smoke va
preflight khong phai ket qua cua ma tran nay. Ma nguon, config, scripts va test
cho workflow nay duoc commit cung ban ban giao. Truoc khi chay lai, doc
[validation](validation/final-robustness-2026-11-04.md) va kiem tra dung luong,
worker, tham so, partition reservation va provenance. Khong tu dong cong ket qua
tu protocol nay vao 450 run da hoan thanh.

## Tinh trang bao ton du lieu cuc bo

[Ban kiem ke 12/12](research-data-inventory-2026-12-12.md) ghi 524.603 tep,
80.849.209.659 byte trong `artifacts/` va `results/`. Trong do `artifacts/models/`
chiem 56.375.341.671 byte va `artifacts/research/` gan 10 GB. Do la metadata
truoc ngay ban giao; so lieu moi hon nam trong `data-inventory/` neu da quet.

Publication trong `results/` bao gom bang so, per-round exports, source snapshot
va cac archive lich su, nhung khong gom moi checkpoint trung gian, database cuc bo,
dataset arrays hoac runtime. [Preservation workflow](research-preservation-resume.md)
co ke hoach 171 phan ZIP cho model/research evidence; marker cuc bo hien la
`PRESERVATION INCOMPLETE` va khong co final verification. Vi vay neu reset o D
luc nay, cac byte chua duoc sao luu trong `artifacts/` se mat. Nhung bao cao
da xuat ban van co the doc/ve lai neu GitHub push thanh cong.

## Khoi dong lai tren Ubuntu

1. Clone repository: `git clone https://github.com/phuochuan/Federated-System-Simulator.git`.
   Kiem tra `git log -1` co commit ban giao nay.
2. Doc [README](../README.md), [kien truc](architecture.md),
   [protocol](experiment-protocol.md), [kiem chung](validation/README.md) va
   [chi muc ket qua](../results/README.md). Dung Python 3.11+ va JDK 17+
   theo README; tren Linux dung `.venv/bin/python` thay cho duong dan Windows.
3. Cai lai dependency theo README, tai/tao Covertype va partition tu manifest va
   seed khi can. Khong duoc xem viec tao lai la phuc hoi dung byte checkpoint cu.
4. Neu can archive lich su da xuat ban, tu clone sach chay
   `python scripts/package_results.py --restore`; script kiem tra hash va khong
   ghi de tep khac noi dung. Can du dung luong de giai nen.
5. Chi tiep tuc run cu neu da co ban sao doc lap cua SQLite, model checkpoints,
   partition arrays va runtime tu `artifacts/`/Release, va da kiem tra hash.
   Neu khong, tao experiment ID moi va ghi ro day la lan chay moi.

Repo con mot Git repo long nhau `funchinese/`, khong lien quan den protocol MiniFLS.
Neu can ung dung nay sau reset, clone remote cua no rieng; du lieu `.env`, uploads
va media bi Gitignore cua repo do loai ra, khong co trong ban ban giao nay.
Kiem tra ngay 18/12 cho thay repo long nay co thay doi cuc bo o
`docs/account_test.txt` va `origin` (`phanphuochuan/funchinese`) tra ve
`Repository not found`; thay doi do **chua duoc push**. Thu muc
`funchinese-node_modules-partial-20261130/` cung khong duoc luu trong Git
MiniFLS. Neu can giu hai thu muc nay, phai xu ly rieng truoc khi reset.
