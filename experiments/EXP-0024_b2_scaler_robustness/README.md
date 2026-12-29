# EXP-0024 — tiền xử lý không phẳng hoá (ADR-0027, hậu kiểm)
10 tập OpenML, 5 fold × 3 seed, biến thể ha/ord2/uniform/gauss, scaler Min-Max và Robust (cắt phân vị 1–99 rồi min-max) thay quantile.
Kết quả (quy tắc c, chưa kết luận): sạch, HA−Ord2 = −0.09 [−0.23, 0.05] (Min-Max) và +0.06 [−0.11, 0.31] (Robust) điểm; TOST ±0.5 đạt, p Holm 0.004 và 0.041. Nhiễu σ=0.1: +0.62 [−0.06, 1.41] và +0.05 [−0.68, 0.70]; TOST không đạt (p Holm 0.46 và 0.23) vì chênh theo tập lên tới 3.5 và 2.5 điểm. Wilcoxon một phía HA>Ord2: không cấu hình nào qua Holm.
Mô tả: Uniform kém HA 0.5–0.9 điểm khi sạch (không đáng kể) nhưng hơn HA 2.2–2.4 điểm khi nhiễu (Robust: CI loại 0).
Giới hạn: hai scaler; tính tương đương dưới nhiễu không chứng minh được ở 10 tập. Số liệu: summary/experiment_summary.json.
