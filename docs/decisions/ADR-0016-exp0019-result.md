# ADR-0016 — Kết quả EXP-0019 (Gaussian khoá tâm HA)

- Ngày: 2026-12-27. Trạng thái: accepted (kết quả mô tả, không có cổng). Luật theo ADR-0015; số liệu: experiments/EXP-0019_b2_ha_gaussian/summary/experiment_summary.json (đã freeze).
- R1 ha_gauss hơn ha: −2.64 điểm nhiễu 0.1, p Holm 1.0, không đạt. R2 ha_gauss hơn ord2_gauss: +0.91 điểm nhiễu (p thô 0.019), p = 0.037, p Holm 0.111, không đạt. R3 ha_gauss không kém gauss quá 1.5 điểm: −3.48 điểm, p Holm 1.0, không đạt. Bảo vệ sạch đạt (−0.34 điểm).
- Hệ quả cho bài kiểm toán: (1) giả thuyết "do hình dạng tam giác" bị bác; khoảng cách dưới nhiễu với Gaussian tự do nên được mô tả là do độ rộng/tâm tự do, chưa phân tách được thêm; (2) HA ≈ Ord2 vẫn đứng; hướng nhỉnh hơn dưới nhiễu có ở cả EXP-0006..0015 (0.19 điểm) và EXP-0019 (0.91 điểm) nhưng không qua Holm, phải viết đúng như vậy, không nâng thành lợi ích; (3) EXP-0019 phải được nêu là hậu kiểm.
- Câu trả lời cho phản biện "sao không thử Gaussian khoá tâm": đã thử, kết quả âm, báo cáo đầy đủ.
