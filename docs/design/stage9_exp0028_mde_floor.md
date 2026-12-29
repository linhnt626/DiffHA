# Stage 9 — EXP-0028: sàn phát hiện và đối chứng âm cho đường cong độ nhạy (hậu kiểm, theo phản biện nội bộ round-6)
Người duyệt: user ("đồng ý, làm EXP-0028", 2026-12-28). Toàn bộ là hậu kiểm; báo kết quả bất kể hướng.

## Vấn đề
EXP-0026: cả 4 mức (0.02-0.08 RMS) đều chạm sàn p của Wilcoxon (n=10, Holm 4) nên ngưỡng phát hiện chỉ có cận trên; thiếu mức nhỏ hơn; thiếu đối chứng âm (chân lý không thuộc họ HA); bước nhảy +0.97 -> +9.63 điểm giữa 0.06 và 0.08 RMS chưa giải thích.

## Phát hiện dựng dữ liệu (trước khi chạy)
Với θ=0.5, khoảng cách RMS nhỏ nhất giữa neo HA và họ Ord2 là ~0.0135 (tại α~0.43), nên mức 0.005 và 0.01 không đạt được bằng tham số HA thuần. Do đó dựng chân lý nội suy: v(λ) = (1-λ)·o* + λ·h, h = neo HA của mức 0.02 của EXP-0026 (α=0.5327), o* = điểm Ord2 gần h nhất (RMS). λ chọn bằng chia đôi để min-RMS(v, họ Ord2) = d. λ=0 là chân lý thuộc đúng họ Ord2.

## Thiết kế (khung dữ liệu y hệt EXP-0026: D=8, N=4000, nhiễu nhãn 2%, một đặc trưng thông tin, bảng nhãn [0,1,2,1,0,2,1])
Bốn nhóm, mỗi nhóm 10 tập (seed sinh 4000+10g+k), 3 seed × 5 fold, biến thể ha, ord2, uniform; scaler quantile (như EXP-0026).
- g0 N-Ord2: chân lý Ord2 (λ=0), min-RMS = 0. Đối chứng âm chính xác: HA không được hơn Ord2.
- g1 d=0.005 RMS; g2 d=0.01 RMS (nội suy).
- g3 N-Uniform: chân lý cách đều v_r=(r+0.5)/7 (min-RMS tới họ Ord2 ~0.026).

## Phân tích (quy tắc đặt trước)
1. Hợp lệ: HA mean >= trần Bayes - 0.02 (trần = 1 - 0.02·2/3), như EXP-0026.
2. Mỗi nhóm: HA-Ord2 clean (trung bình 10 tập, bootstrap CI), Wilcoxon một phía theo hai hướng (HA>Ord2 và Ord2>HA), công suất = tỉ lệ tập có p<0.05 (15 cặp).
3. Phát hiện: g1, g2 với HA>Ord2, Holm 2 (và báo thêm Holm 6 cùng 4 mức EXP-0026, chỉ mô tả). Đọc: nếu g1 qua -> MDE <= 0.005 RMS; nếu chỉ g2 -> (0.005, 0.01]; nếu không -> (0.01, 0.02].
4. Dương giả: g0, g3 dùng HA>Ord2 một phía, Holm 4 cùng g1, g2. "Dương giả" nếu p_Holm<0.05 ở g0 hoặc g3. Cũng báo Ord2>HA.
5. Giải thích bước nhảy: với mỗi mức (6 mức HA của EXP-0026/0028 + hai nhóm đối chứng), tính phần khối lượng nhãn bất khớp lớn nhất mà họ Ord2 buộc phải chịu: min trên (a,b) của P_s~U(0,1)[nhãn(s; neo thật) != nhãn(s; neo Ord2(a,b))] (lưới 100x100 rồi tinh chỉnh). Đây là cận trên lý thuyết của chênh accuracy HA-Ord2; so với chênh quan sát.
Hạn chế khai trước: một đặc trưng thông tin; chân lý nội suy không thuộc họ HA đúng; n=10 tập cho sàn p 1/1024 một phía (Holm 2 -> 0.002).
