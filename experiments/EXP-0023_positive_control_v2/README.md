# EXP-0023 — control dương v2 (ADR-0023)
Dữ liệu tổng hợp D=8, N=4000, nhiễu nhãn 2%, 10 bộ mỗi họ (seed sinh 2000–2009). Biến thể ha, ord2, uniform; 5 fold × 3 seed.
Kết quả: V đạt (HA-true: HA 0.9754; Ord2-true: Ord2 0.9760; ngưỡng 0.9667). C1 +8.70 điểm, C2 +1.77 điểm, cả hai p Holm 0.002.
Mốc học được cách chân lý RMS 0.020 (đúng họ) so với 0.08–0.11 (sai họ). Số liệu: summary/experiment_summary.json.
Giới hạn: cỡ hiệu ứng tổng hợp (>=1.8 điểm) lớn hơn biên TOST 0.5 điểm của EXP-0022; control không chứng minh độ nhạy tại 0.5 điểm.
