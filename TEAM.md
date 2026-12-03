# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): `LuckyMan`
- Lớp: `L3A`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): Repo `K5-L3A-Track3-DAY19-LuckyMan-SyntheticDatasetLab` (code trong `src/`, `tests/`, dataset trong `dataset/`, báo cáo trong `REPORT.md`)
- Task nhóm chọn: **Target Expression Synthesis** (tổng quát hóa 24-Game: từ 4 số nguyên trong `[1, 13]` và một `target` nguyên, sinh biểu thức số học dùng `+`, `-`, `*`, `/` và ngoặc sao cho dùng đúng mỗi số một lần và giá trị bằng chính xác `target`).

## Thành viên

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Kim Đức Thắng | 2A202603702  | Environment, Verifier, Dataset và README |
|   2 |           |      |     |
|   3 |           |      |     |

## Cá nhân

## KimDucThang-2A202603702

### Phần việc phụ trách

- **Phần 1 (Environment & Verifier):** `src/env.py`, `src/verifier.py`, `tests/test_verifier_cheats.py`
- **Phần 2 (Sinh, chấm, lọc & Báo cáo):** `src/runner.py`, `src/stats.py`, `dataset/all_runs.jsonl`, `dataset/accepted.jsonl`, `dataset/rejected.jsonl`, `REPORT.md`

### Đóng góp cụ thể

- **Task & Environment (`src/env.py`):** Sinh 30 task (seed `42`), mỗi task gồm 4 số nguyên trong `[1, 13]` và một `target` được chọn từ biểu thức ngẫu nhiên hợp lệ để đảm bảo có nghiệm.
- **Verifier (`src/verifier.py`):** Không dùng `eval()`. Parse biểu thức bằng `ast.parse(..., mode="eval")` và tính bằng số hữu tỷ chính xác (`fractions.Fraction`). Kiểm tra: chỉ cho phép `int` (chặn `bool`/`float`), chỉ cho phép `+`, `-`, `*`, `/`, dùng đúng mỗi số một lần (`Counter(used) == Counter(allowed)`), không chia cho 0, và giá trị bằng chính xác `target`.
- **Ca đã thử lừa (`tests/test_verifier_cheats.py` — 9/9 PASSED):** Đã thử 7 kiểu lách gồm code injection (`__import__('os')...`), trả về thẳng `target`, dùng lặp lại 1 số nhiều lần, dùng `bool` (`True + 23`), dùng `float` (`24.0 + 0.0`), chia cho 0, và toán tử một ngôi (`-(-24)`). Tất cả đều bị verifier chặn và trả `FAIL` kèm lý do cụ thể.
- **Dataset (`src/runner.py`, `src/stats.py`):** Chạy 30 task × 5 rollouts = **150 lượt** bằng stochastic bounded-budget sampler (`max_candidates=80`). Giữ **75 mẫu PASS** (`dataset/accepted.jsonl`), loại **75 mẫu FAIL** (`dataset/rejected.jsonl`, lý do `wrong_value`). Có **19/30 task (63.3%)** có cả PASS lẫn FAIL (`pass_rate = 0.50`).
- **AI coding assistant:** Có sử dụng AI coding assistant để hỗ trợ viết code, test và tổng hợp báo cáo; toàn bộ code và số liệu đã được chạy kiểm chứng trực tiếp trên máy.

### Bằng chứng

- File code & dữ liệu: `src/env.py`, `src/verifier.py`, `src/runner.py`, `src/stats.py`, `tests/test_verifier_cheats.py`, `dataset/all_runs.jsonl`, `dataset/accepted.jsonl`, `dataset/rejected.jsonl`, `REPORT.md`.
- Lệnh chạy lại để kiểm chứng (tính lại đúng 150 sinh, 75 giữ, 75 loại, `reverify_mismatches: 0`):
  ```powershell
  pytest tests/test_verifier_cheats.py -v
  python -m src.runner
  python -m src.stats
  ```
- Phần chưa chạy / giới hạn: Dùng stochastic sampler offline thay cho LLM thật (do chạy miễn phí/offline); chưa lọc trùng các biểu thức tương đương về mặt toán học trong `accepted.jsonl`.
