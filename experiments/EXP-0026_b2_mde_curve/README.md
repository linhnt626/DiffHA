# EXP-0026 — đường cong độ nhạy (MDE) (ADR-0027, hậu kiểm)
Dữ liệu tổng hợp D=8, N=4000, nhiễu nhãn 2%, chân lý HA θ=0.5 với α chọn để RMS nhỏ nhất tới Ord2 là 0.02/0.04/0.06/0.08 (α=0.533/0.653/0.739/0.814), 10 tập mỗi mức, biến thể ha/ord2/uniform.
Kết quả: cả 4 mức hợp lệ (HA ≥ 0.9667) và qua Wilcoxon một phía + Holm (p 0.004). HA−Ord2 = +0.21 [0.16, 0.27], +0.63 [0.52, 0.76], +0.97 [0.90, 1.04], +9.63 [8.66, 10.48] điểm. MDE = 0.02 RMS (thấp nhất đã thử, gần RMS thực 0.018). Mức 0.02: 10/10 tập nghiêng về HA, 6/10 tập tự đạt p<0.05.
Giới hạn: một đặc trưng mang thông tin, chân lý họ HA, nhiễu nhãn 2%; nhỏ hơn 0.02 chưa thử. Số liệu: summary/experiment_summary.json.
