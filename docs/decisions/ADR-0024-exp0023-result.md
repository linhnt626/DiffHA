# ADR-0024 — Kết quả EXP-0023 (control dương v2)
- Ngày: 2026-12-27. Trạng thái: accepted (kết quả đọc theo quy tắc đã đặt trước ở ADR-0023, không đổi tiêu chí).
- V đạt cả hai họ: HA-true, HA đạt 0.9754; Ord2-true, Ord2 đạt 0.9760 (ngưỡng 0.9667, trần Bayes 0.9867).
- C1 (HA hơn Ord2 trên chân lý HA): +8.70 điểm, CI95 [7.69, 9.56], p một phía 0.00098, Holm 0.0020; chênh nhỏ nhất theo bộ +5.16.
- C2 (Ord2 hơn HA trên chân lý Ord2): +1.77 điểm, CI95 [1.47, 2.12], Holm 0.0020; chênh nhỏ nhất theo bộ +1.15.
- Mô tả: RMS mốc học được so chân lý 0.020 (HA/Ord2 đúng họ) so với 0.080 (Ord2 trên HA-true) và 0.106 (HA trên Ord2-true). HA−Uniform: +4.1 điểm (HA-true), +1.7 điểm (Ord2-true).
- Đọc: audit nhạy với chênh >= ~1.8 điểm trong thế giới tổng hợp D=8, N=4000. Biên TOST 0.5 điểm (EXP-0022) nhỏ hơn cỡ đã kiểm chứng ⇒ không khẳng định nhạy tại 0.5 điểm. Chênh HA−Ord2 thật (−0.02 điểm) nhỏ hơn nhiều so với 1.8.
- Hạn chế: tham số chọn sau pilot seed 900; dữ liệu tổng hợp không đại diện dữ liệu thật.
