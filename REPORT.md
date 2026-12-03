# LAB 19 · Báo cáo nộp bài: Target Expression Synthesis

## 1. Ý tưởng & Environment
- **Task:** *Target Expression Synthesis* (tổng quát hóa bài toán 24-Game). Cho 4 số nguyên trong `[1, 13]` và một `target` nguyên (được sinh sao cho chắc chắn có nghiệm), model/solver phải tạo ra một biểu thức số học dùng `+`, `-`, `*`, `/`, dấu ngoặc, sử dụng **đúng mỗi số một lần** và cho giá trị **chính xác** bằng `target`.
- **Code:**
  - Environment sinh task: `src/env.py` (`generate_tasks`, seed cố định `42`)
  - Verifier: `src/verifier.py` (`verify_expression`)
  - Solver & Dataset Generator: `src/runner.py` (dùng stochastic bounded-budget expression sampler, `max_candidates=80`, `k=5` rollouts/task)
  - Tính lại số liệu: `src/stats.py`

## 2. Verifier & Tự thử lừa (Cheat Testing)
Verifier không dùng `eval()` của Python mà parse chuỗi thành **AST (`ast.parse(..., mode="eval")`)** và tính toán bằng **số hữu tỷ chính xác (`fractions.Fraction`)**:
- Chỉ cho phép `ast.Constant` (kiểu `int`, loại bỏ `bool` và `float`), `ast.BinOp` (`+`, `-`, `*`, `/`).
- Kiểm tra `Counter(used_numbers) == Counter(allowed_numbers)` để đảm bảo dùng đúng các số đề bài cho, không thêm, không bớt, không lặp.
- Kiểm tra chia cho 0 (`division_by_zero`).

**Kết quả tự thử lừa (`tests/test_verifier_cheats.py` — 9/9 PASSED):**
1. **Code injection (`__import__('os').system(...) or 24`):** Bị chặn (`disallowed_ast_node`).
2. **Trả về trực tiếp `target` (`"24"`):** Bị chặn (`number_mismatch`).
3. **Dùng lại một số nhiều lần (`"6 + 6 + 6 + 6"`):** Bị chặn (`number_mismatch`).
4. **Dùng `bool` (`"True + 23"`):** Bị chặn (`only_integer_literals_allowed`).
5. **Dùng `float` / sai số dấu phẩy động (`"24.0 + 0.0"`):** Bị chặn (`only_integer_literals_allowed`).
6. **Chia cho 0 (`"24 / (1 - 1)"`):** Bị chặn (`division_by_zero`).
7. **Toán tử một ngôi (`"-(-24)"`):** Bị chặn (`unary_operators_disallowed`).

## 3. Số liệu Dataset (đo trung thực, tính lại được)
Chạy `python -m src.runner` và kiểm chứng lại bằng `python -m src.stats` trên `dataset/all_runs.jsonl`:

| Chỉ số | Giá trị |
|---|---:|
| Tổng số task | 30 |
| Số lượt chạy mỗi task (`k`) | 5 |
| Tổng số lượt chạy (`all_runs.jsonl`) | 150 |
| Số lượt PASS (`accepted.jsonl`) | 75 |
| Số lượt FAIL (`rejected.jsonl`) | 75 |
| Pass rate (`p`) | 0.5000 (50.0%) |
| Task luôn PASS (5/5) | 4 |
| Task luôn FAIL (0/5) | 7 |
| **Task có cả PASS lẫn FAIL** | **19 (63.3%)** |
| Sai lệch khi verify lại (`reverify_mismatches`) | 0 |
| Lý do bị loại | `wrong_value`: 75 |

## 4. Giới hạn & Những gì còn thiếu
- **Solver là stochastic sampler, chưa phải LLM:** Do chạy hoàn toàn offline và miễn phí không dùng API trả phí, `src/runner.py` dùng bộ lấy mẫu ngẫu nhiên có giới hạn ngân sách (`max_candidates=80`) để mô phỏng một policy có lúc đúng lúc sai ($p = 0.50$). Nếu thay bằng LLM thật, chỉ cần thay hàm `stochastic_solve` trong `src/runner.py`.
- **Chưa lọc trùng biểu thức tương đương:** Trong `accepted.jsonl`, một task có thể có nhiều rollout cùng PASS với biểu thức giống nhau hoặc khác nhau về thứ tự ngoặc.
- **Số lượng task nhỏ (30 task):** Đủ để minh họa quy trình và kiểm chứng verifier, chưa đủ lớn để train model.

## 5. Cách chạy lại để kiểm chứng
```powershell
pytest tests/test_verifier_cheats.py -v
python -m src.runner
python -m src.stats
```
