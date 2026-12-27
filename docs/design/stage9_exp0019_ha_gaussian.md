# Stage 9 — EXP-0019: Gaussian khoá tâm HA (ablation khép kín của Nhánh 2)

- Trạng thái: **ĐÃ DUYỆT gate 9 (2026-12-27, ADR-0015); mục 1-2 ĐÓNG BĂNG.** Ngày soạn: 2026-12-27. Theo `docs/ke_hoach_trien_khai_bai_bao_1_audit.md` mục 3.4 và ADR-0014.
- Câu hỏi duy nhất: Gaussian tự do hơn HA dưới nhiễu σ = 0.1 (nhất là pendigits: 0.9036 so với 0.8462) là do **hình dạng hàm thuộc** (tam giác hỗ trợ hữu hạn) hay do **cấu trúc mốc HA**?
- Không mở rộng: cùng 10 tập, cùng chia fold, cùng lưới, cùng nhiễu như EXP-0006..0015.

## 1. Biến thể mới (chỉ 2, mỗi biến thể 2 tham số/đặc trưng như HA và Ord2)
- `ha_gauss`: 7 mốc v_r từ (θ, α) như HA; hàm thuộc φ_r(x) = exp(−(x − v_r)² / (2σ_r²)), σ_r = κ · min(v_r − v_{r−1}, v_{r+1} − v_r), κ = 0.5 cố định. Với r = 0 và r = 6 chỉ có một láng giềng nên σ lấy khoảng cách tới láng giềng đó. σ_r không phải tham số học: dẫn ra từ mốc.
- `ord2_gauss`: cùng công thức trên mốc của Ord2 (đối chứng tách riêng hình dạng khỏi cấu trúc HA).
- Dùng lại từ EXP-0006..0015 (không chạy lại, ghép cặp theo (tập, seed, fold)): `ha`, `ord2`, `gauss` (14 tham số tự do). Điều kiện: seed, fold và lưới giống hệt; kiểm tra bằng băm chỉ số fold trước khi phân tích.
- Giao thức huấn luyện giữ nguyên: 4 cấu hình lr {3e-3, 1e-2} × luật {50, 200}, 200 epoch, dừng sớm 20 epoch theo accuracy val, chọn cấu hình theo accuracy val, đầu luật sparsemax; nhiễu Gaussian σ ∈ {0.05, 0.1, 0.2} trên đặc trưng phân vị, như `run_branch2.py`.
- κ = 0.5 đặt trước, không dò. Một phân tích độ nhạy κ ∈ {0.3, 0.7} chỉ làm trên pendigits, ghi là khám phá.

## 2. Giả thuyết đặt trước (Wilcoxon một phía trên 10 tập, Holm trên R1–R3)
Thước đo chính = accuracy dưới nhiễu σ = 0.1.
- **R1 (hình dạng):** `ha_gauss` hơn `ha` (tam giác).
- **R2 (cấu trúc):** `ha_gauss` hơn `ord2_gauss`. Hai phía (p = 2·min) trên accuracy nhiễu σ = 0.1 và accuracy sạch, lấy min.
- **R3 (khoảng cách tới Gaussian tự do):** `ha_gauss` không kém `gauss` quá 1.5 điểm accuracy nhiễu σ = 0.1 (một phía, biên 1.5, như Q1).
- Bảo vệ: accuracy sạch của `ha_gauss` không kém `ha` quá 1.5 điểm (báo cáo, không vào Holm).
- Mô tả (không kiểm định): từng tập, đặc biệt pendigits; tỉ lệ đảo thứ tự (kỳ vọng 0 do mốc HA); độ ổn định luật.
- Nguyên tắc đọc: R1 và R3 đạt, R2 trượt ⇒ lợi thế dưới nhiễu của Gaussian là do hình dạng, HA ≈ Ord2 giữ nguyên. R1 trượt ⇒ giải thích hình dạng không đủ. R2 đạt ⇒ cấu trúc HA có giá trị khi hình dạng đúng, phải đưa vào bài như phát hiện mới và nêu rõ EXP-0019 được thêm sau khi xem số của EXP-0006..0015.
- Không có quyết định Go/Kill; EXP-0019 không đổi các kết luận M1–M3.

## 3. Minh bạch phương pháp luận
EXP-0019 được thiết kế **sau** khi đã thấy kết quả M2, nên là phân tích hậu kiểm có đặt trước giả thuyết, không phải preregistered gốc. Bài phải ghi rõ điều này; kết quả R1–R3 được báo cáo bất kể hướng.

## 4. Công suất và chi phí
10 tập, Wilcoxon một phía: p nhỏ nhất 1/1024 ≈ 0.00098 (Holm ×3 ≈ 0.0029); tức cần cả 10 tập cùng hướng để đạt ở mức rất chặt, và 9/10 cùng hướng vẫn có thể đạt ở 0.05. Chạy local CPU (40 core), 2 biến thể × 4 cấu hình × 15 lần chạy × 10 tập, tương đương khoảng 2/5 khối lượng EXP-0006..0015.

## 5. Việc làm nếu duyệt
1. Thêm `ha_gauss`, `ord2_gauss` vào `src/diffha/anfis.py` kèm test (đúng 2 tham số, σ dẫn từ mốc, không đảo thứ tự, gradient chạy qua mốc); `code-reviewer` soát.
2. `scripts/run_branch2.py --variants ha_gauss ord2_gauss` (giữ nguyên mọi thứ khác), `scripts/run_exp0019.sh`, `scripts/analyze_exp0019.py`.
3. Đóng băng mục 1–2 (ghi sha256 vào ADR-0015), tạo `EXP-0019_b2_ha_gaussian`, chạy 10 tập, `freeze-exp`, ghi kết quả vào ADR-0016.
