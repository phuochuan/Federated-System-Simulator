# Hồ sơ dữ liệu nghiên cứu MiniFLS — 12/12/2026

## Phạm vi và kết luận

Thư mục gốc hiện tại: `D:\research\federated-system`. Danh mục này quét **toàn bộ tệp đọc được trong `artifacts/` và `results/`** lúc 05:41 UTC ngày 12/12/2026: **524.603 tệp, 80.849.209.659 byte (75,297 GiB)**, không có lỗi đọc metadata. Đây là ảnh chụp *đường dẫn, kích thước, thời gian sửa đổi*; nó **không chứa nội dung tệp và không chứng minh tệp có thể khôi phục**.

- [Danh mục từng tệp (JSONL nén)](data-inventory/research-files-20261212-053946.jsonl.gz), 7,08 MiB. Mỗi dòng có `path`, `bytes`, `mtime_ns`.
- [Tổng hợp máy đọc được](data-inventory/research-summary-20261212-053946.json), gồm nhóm, số tệp, dung lượng, tệp lớn nhất và lỗi quét. SHA-256 của tệp danh mục nén: `a16cae8c34a78dd1183e5cdafbf9014f5407ad3a3562d06b187753964a401b58`.
- [Lệnh tạo lại danh mục](../scripts/inventory_research_data.py). Kết quả mới có dấu thời gian mới; không sửa dữ liệu nghiên cứu.

**Chưa đủ điều kiện coi `artifacts/` là đã sao lưu an toàn.** Bản sao E thiếu phần lớn tệp, còn hồ sơ bảo tồn model ghi trạng thái chưa hoàn tất. Xóa dữ liệu gốc lúc này sẽ làm mất các byte chưa được sao lưu, dù báo cáo kết quả vẫn còn.

## Dữ liệu đang chiếm chỗ

Các số dưới đây là dung lượng tệp theo danh mục hiện tại, không phải dung lượng FAT/NTFS đã cấp phát. Danh mục JSON có tất cả nhóm còn lại, kể cả các thư mục smoke, validation và log nhỏ.

| Đường dẫn | Tệp | GiB | Vai trò |
|---|---:|---:|---|
| `artifacts/models/` | 513.327 | 52,504 | Checkpoint/trọng số model và biên nhận theo lần chạy; chiếm nhiều nhất và không thể tái tạo đúng byte nếu không có bản sao |
| `artifacts/research/` | 2.010 | 9,285 | Cơ sở dữ liệu thí nghiệm, bằng chứng từng vòng, log và hồ sơ gốc của các nghiên cứu |
| `artifacts/model-release-backup/` | 495 | 5,986 | ZIP, SQLite snapshot, manifest và biên nhận của lần bảo tồn dở dang; xóa mục này cũng xóa các bản sao cục bộ của nó |
| `artifacts/minifls-results-np906b0_/` | 4 | 1,470 | Snapshot/cơ sở dữ liệu nghiên cứu cũ |
| `results/raw/` | 34 | 1,010 | Các phần ZIP của bằng chứng đã công bố, gồm checkpoint cuối, cơ sở dữ liệu, research và smoke |
| `artifacts/partitions/` | 42 | 0,917 | Mảng dữ liệu Covertype và phân hoạch khách hàng; tái tạo có thể tốn thời gian và cần đúng seed/quy trình |
| `artifacts/comparisons/` | 992 | 0,794 | Dữ liệu so sánh phương pháp |
| `results/research/` | 2.177 | 0,732 | Báo cáo, bảng số, hình, provenance và bằng chứng nén của các nghiên cứu đã công bố |
| Tệp trực tiếp ở `artifacts/` | 13 | 0,636 | Đặc biệt `minifls.db` (680.648.704 byte), các WAL/SHM và hồ sơ kiểm kê |
| `artifacts/controlled-ablation-smoke/` | 751 | 0,419 | Chạy thử ablation |
| `artifacts/fuzzy-uncertainty-smoke/` | 1.420 | 0,363 | Chạy thử fuzzy uncertainty |
| `artifacts/research-smoke/` | 668 | 0,222 | Chạy thử workflow nghiên cứu |
| Các nhóm còn lại | xem JSON | ~0,960 | E0, Pareto, fairness, validation, smoke khác, log và báo cáo |

Tổng `artifacts/` **73,517 GiB**, `results/` **1,779 GiB**. Những số này có thể thay đổi nếu chương trình đang tạo dữ liệu mới.

## Các nghiên cứu và nơi tìm kết quả

| Nghiên cứu | Dữ liệu gốc | Kết quả đã xuất bản / trạng thái |
|---|---|---|
| Pareto Covertype, hoàn tất 29/10/2026: 60 lần chạy × 70 vòng, thêm 12 lần E0 | `artifacts/research/pareto-20261028-204148/` | [Báo cáo và manifest](../results/research/pareto-20261028-204148/pareto-tradeoff-summary.md); [hướng dẫn khôi phục archive](../results/README.md) |
| Fuzzy uncertainty pilot, 32 thí nghiệm / 2.104 vòng | `artifacts/research/fuzzy-uncertainty/` | [Pilot](../results/research/fuzzy-uncertainty-20261031-004757-b6b730/README.md) |
| Fuzzy MCDM đầy đủ, 167 lần chạy / 11.554 vòng, gồm 135 lần E3 | `artifacts/research/fuzzy-uncertainty/` | [Kết quả đầy đủ](../results/research/fuzzy-uncertainty-20261031-004757-b6b730-full-20261103/README.md) |
| Controlled fuzzy ablation, 227 lần chạy / 15.754 vòng | `artifacts/research/controlled-fuzzy-ablation/` | [Kết quả và checksum](../results/research/controlled-fuzzy-ablation-20261104-002235-69ac39/README.md) |
| Fairness matched, E0, so sánh và kiểm thử khác | `artifacts/fairness-matched/`, `artifacts/comparisons/`, các nhóm smoke | [Chỉ mục kết quả](../results/README.md), [manifest archive](../results/archive-manifest.json) |
| Final fuzzy robustness, thiết kế 324 lần chạy | `artifacts/final-robustness-inspection/` và smoke | Theo [README gốc](../README.md), ma trận đầy đủ **chưa chạy**; tài liệu thiết kế `docs/final-fuzzy-robustness.md` hiện chỉ có trong bản làm việc, chưa commit |

Mã nguồn, cấu hình và hướng dẫn chạy nằm tại `ferderatedsystem/`, `ml-python/`, `configurations/`, `scripts/`, `docs/` và [README gốc](../README.md). Các thư mục này **không nằm trong danh mục 524.603 tệp**. Repo đang có thay đổi chưa commit, nên Git lịch sử không chắc chứa đúng phiên bản mã hiện tại. `.venv/`, build cache và `funchinese/` cũng ngoài phạm vi dữ liệu nghiên cứu vừa quét.

## Những bản sao hiện có và giới hạn của chúng

1. **Ổ E:** đối chiếu với D trong phiên kiểm tra này cho thấy `E:\federated-system` có 7.876 tệp, trong khi thư mục gốc D có 638.009 tệp tại thời điểm đó. Bản sao `E:\Federated-Research-Backup\artifacts` có 5.241/521.977 tệp của `artifacts/`, thiếu 516.736; riêng `models/` thiếu 513.327. Các tệp trùng đường dẫn chỉ được so kích thước, **chưa đối chiếu hash nội dung**. CHKDSK đọc-only báo lỗi FAT32 ở nhiều thư mục E. Không dùng E làm bằng chứng sao lưu hoàn chỉnh.
2. **`results/`:** có báo cáo, CSV/JSON, hình, archive và manifest với checksum; [hướng dẫn khôi phục](../results/README.md) dùng `python scripts/package_results.py --restore` trong clone sạch. Phạm vi archive xuất bản có giới hạn, đặc biệt không chứa toàn bộ checkpoint trung gian và mảng dữ liệu.
3. **Bảo tồn model/research evidence:** [hồ sơ tiếp tục bảo tồn](research-preservation-resume.md) dự kiến 171 phần ZIP. Manifest cục bộ hiện ghi 75 phần có `remoteVerification.status=PASS`, 96 phần chưa có PASS; status hiện lưu tại `artifacts/model-release-backup/models-backup-20261104/preservation-v2/preservation-status.json` là `PRESERVATION INCOMPLETE`. Đây là **trạng thái hồ sơ cục bộ**, chưa kiểm tra lại remote trong ngày 12/12. [Bản tổng hợp cũ](../results/research-synthesis-20261104/preservation-status.json) cũng ghi việc lưu model chưa hoàn tất và không bảo toàn toàn bộ SQLite/dataset/mã nguồn chưa commit.

## Hệ quả nếu dọn dữ liệu

- Xóa `artifacts/models/` có thể giải phóng khoảng **52,5 GiB** dung lượng tệp, nhưng mất checkpoint chưa có bản sao xác minh. Báo cáo và đồ thị vẫn có thể đọc từ `results/`; đánh giá lại checkpoint, lấy chỉ số chưa xuất hoặc tiếp tục lần chạy cũ không được bảo đảm.
- Xóa `artifacts/research/` làm mất cơ sở dữ liệu gốc và bằng chứng chi tiết ngoài phạm vi archive đã xuất bản. Các bản CSV/JSON công bố không thay thế toàn bộ DB.
- Xóa `artifacts/model-release-backup/` làm mất snapshot, ZIP, receipt và trạng thái sao lưu cục bộ; không nên coi nó chỉ là cache.
- Xóa `results/` làm mất các báo cáo và archive đã xuất bản ở bản làm việc này nếu chưa có bản Git/remote khớp từng byte.
- Danh mục này chỉ ghi metadata. Để quyết định xóa một nhóm, cần bản sao độc lập có checksum/khôi phục thử đối với đúng nhóm đó. Chưa thực hiện xóa hay sửa dữ liệu trong lần lập hồ sơ này.
