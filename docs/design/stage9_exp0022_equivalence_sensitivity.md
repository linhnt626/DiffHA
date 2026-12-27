# Stage 9 — EXP-0022: kiểm định tương đương HA ≈ Ord2, độ xa khởi tạo và control dương (xác nhận, đặt trước)
- Trạng thái: **ĐÃ DUYỆT gate 9 (2026-12-27, ADR-0021); mục 1–2 ĐÓNG BĂNG; δ = 0.5 do user xác nhận.** Soạn 2026-12-27.
- Động cơ: phản biện round 1 (BLOCKER B2, M3, M4) nêu ba lỗ hổng của kết luận "HA ≈ Ord2": (i) Q2 trượt chỉ là không chứng minh được HA hơn, chưa phải tương đương; (ii) chưa biết (θ,α) học được có rời khởi tạo không và Ord2 có xấp xỉ được HA không, nên null có thể có sẵn do thiết kế; (iii) chưa có control dương cho thấy audit đủ nhạy để thấy hiệu ứng nếu có.
- Không mở rộng: không biến thể mới, không tập dữ liệu thật mới. Phần B dùng 10 tập OpenML của Nhánh 2 và giao thức EXP-0006..0015 (cùng fold, seed, lưới, nhiễu).
## 1. Thiết kế
**Phần A — chẩn đoán tham số (chạy lại, không đổi kết quả cũ).**
- Chạy lại chỉ `ha` và `ord2` trên 10 tập, cùng 5 fold × 3 seed, cùng lưới, và **lưu thêm** mốc 7 từ học được của từng đặc trưng ở cấu hình được chọn (theo accuracy validation, như cũ). Thêm cờ `--save-anchors` vào `scripts/run_branch2.py`; mặc định không đổi. Kiểm tra tất định: s0_f0 của wdbc phải trùng tuyệt đối với giá trị đã đóng băng của EXP-0006 (sai thì dừng).
- Chỉ số mô tả (không kiểm định): (A1) độ dịch chuyển mốc: trung vị theo đặc trưng của max_r |v_học − v_khởi tạo|; (A2) khoảng cách tới Uniform: trung vị của RMS(v_học − Uniform); (A3) khả năng biểu diễn: với mốc HA học được, e_HA→Ord2 = min_{a,b} RMS(v_HA − v_Ord2(a,b)) (tối ưu số trên lưới + tinh chỉnh); và e_Ord2→HA = min_{θ,α} RMS(v_Ord2 − v_HA(θ,α)); (A4) giải tích, không dữ liệu: sup trên lưới (θ,α) ∈ [ε,1−ε]² của e_HA→Ord2.
- Ngưỡng diễn giải đặt trước: dịch chuyển trung vị < 0.03 (tức < ~ một phần tư khoảng cách giữa hai mốc ở khởi tạo 0.125) ⇒ "tầng mờ hoá hầu như không học"; e_HA→Ord2 trung vị < 0.02 ⇒ "Ord2 xấp xỉ HA tốt, null có sẵn do thiết kế". Hai ngưỡng này đặt trước, không điều chỉnh sau.
**Phần B — kiểm định tương đương trên dữ liệu đã đóng băng (không chạy lại).**
- Dữ liệu: EXP-0006..0015, đơn vị = trung bình 15 lần chạy theo tập (n = 10), chênh lệch ghép d_i = HA − Ord2.
- TOST bằng hai Wilcoxon một phía (d + δ > 0 và δ − d > 0), p tương đương = max của hai p. **Biên δ = 0.5 điểm accuracy** (lý do: nhỏ hơn 1/3 biên 1.5 của Q1 vì phản biện chỉ ra 1.5 gần như trống rỗng; lớn hơn mọi chênh quan sát giữa các biến thể mờ hoá ở dữ liệu sạch, < 0.25 điểm theo ADR-0010). Phân tích độ nhạy: δ = 1.0 (báo cáo, không vào Holm).
- Hai thước đo chính: B1 = accuracy sạch, B2 = accuracy nhiễu σ = 0.1. Phụ (mô tả): HA − Uniform (sạch, nhiễu), CI 95% bootstrap theo tập cho trung bình chênh.
**Phần C — control dương trên dữ liệu tổng hợp (chạy mới).**
- Mục đích: chứng minh audit đủ nhạy, **không** chứng minh HA có ích trên dữ liệu thật; nói rõ trong bài.
- Bộ sinh `scripts/synth_b2.py` (seed cố định): d = 8 đặc trưng, n = 4000; đặc trưng nền Gaussian rồi biến đổi phân vị như pipeline thật; nhãn 3 lớp theo khái niệm trên đặc trưng 1: s_1 thuộc từ gần nhất trong 7 mốc thật v\*, nhãn = bảng cố định không đơn điệu (từ 1..7 → 0,1,2,1,0,2,1), cộng nhiễu nhãn 5%, các đặc trưng 2..8 nhiễu thuần.
  - **C-HA**: v\* = SQM(θ\*=0.25, α\*=0.70) (bất đối xứng mạnh).
  - **C-Ord2**: v\* = Ord2(a\*=0.8, softplus(b\*)=0.45) (bất đối xứng mạnh).
  - 10 bộ cho mỗi loại (seed 0..9), cùng giao thức huấn luyện (5 fold × 3 seed, lưới 4 cấu hình, 200 epoch, dừng sớm), chỉ chạy `ha` và `ord2`.
- Kiểm định đặt trước: C1: trên C-HA, HA > Ord2 (accuracy sạch, Wilcoxon một phía, n=10 bộ); C2: trên C-Ord2, Ord2 > HA. Audit **nhạy** nếu cả hai qua Holm 0.05 và chênh trung bình ≥ 2 điểm; ngược lại ghi "audit không đủ nhạy ở ngân sách này" và hạ diễn giải của Phần B.
## 2. Giả thuyết và quy tắc đọc (đặt trước)
Họ Holm gồm 4 kiểm định: B1, B2, C1, C2 (mức 0.05).
- B1 và B2 đạt ⇒ HA và Ord2 tương đương trong biên 0.5 điểm trên 10 tập ở sạch và nhiễu. Chỉ báo "tương đương thực tế trong ± 0.5 điểm"; không báo "bằng nhau".
- B trượt ⇒ không chứng minh được tương đương; kết luận bài giữ ở "không phát hiện ưu thế", không nói "HA ≈ Ord2".
- A cho dịch chuyển < 0.03 hoặc e_HA→Ord2 < 0.02 ⇒ ghi trong bài: null một phần do thiết kế; kết luận chỉ áp dụng cho họ HA 2 tham số K=1 này.
- C-nhạy ⇒ audit có khả năng phát hiện hiệu ứng ≥ 2 điểm khi cấu trúc thật khớp một họ; C-không nhạy ⇒ ghi là hạn chế chính.
- Mọi kết quả báo bất kể hướng; không đổi kết luận M1–M3 đã đóng băng.
## 3. Minh bạch
EXP-0022 được thiết kế sau phản biện round 1 và sau khi thấy mọi kết quả của Nhánh 2, nên Phần B là hậu kiểm có đặt trước giả thuyết và biên; biên δ = 0.5 chọn trước khi tính nhưng sau khi thấy kích thước chênh quan sát ở dữ liệu sạch (< 0.25 điểm). Bài phải ghi điều này.
## 4. Công suất và chi phí
Phần B: n = 10, p tương đương nhỏ nhất 1/1024 ≈ 0.001 (Holm ×4 ≈ 0.004); đạt B cần phần lớn tập có |d_i| nhỏ hơn 0.5 điểm, nên có thể trượt vì nhiễu giữa các tập dù hiệu ứng thật nhỏ, và kết quả trượt là thông tin hợp lệ. Phần A: bằng ~2/5 khối lượng EXP-0006..0015 (≈ EXP-0019), local CPU 40 lõi. Phần C: 20 bộ nhỏ × 2 biến thể, vài phút mỗi bộ. Không dùng HPC.
## 5. Việc làm nếu duyệt
1. Thêm `--save-anchors` vào run_branch2.py (kèm test, kiểm tất định s0_f0 wdbc), viết `scripts/synth_b2.py`, `run_exp0022.sh`, `analyze_exp0022.py`; `code-reviewer` soát bộ sinh và phép đo A3.
2. Đóng băng mục 1–2 (sha256 vào ADR-0021), tạo EXP-0022, chạy A và C, chạy B, `freeze-exp`, ADR-0022 ghi kết quả.
3. Cập nhật bài 1 (mục 4 và 5, tóm tắt, G-guidelines, hạn chế), CLAIMS, RESULTS_INDEX, STATE, commit.
