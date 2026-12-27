# ADR-0007 — Kết quả cổng M1 và quyết định Stage 15

- Ngày: 2026-12-21. Trạng thái: accepted. **User chọn phương án 2** (pivot + chẩn đoán).
- Số liệu: experiments/EXP-0003_m1_gate_cub_val (đã đóng băng), đọc README ở đó.

## Kết quả theo luật đóng băng
PIVOT: P2 trượt (accuracy 0.322 vs 0.617), P3 và S1 trượt. P1 đạt trên danh nghĩa nhưng không nên dùng làm bằng chứng.
H1.2, H1.3 ghi là refuted cho cấu hình đã kiểm (DiffHA với đầu luật sparsemax, CUB, feature đóng băng).

## Lựa chọn
1. Pivot sang Nhánh 2 đúng luật; giữ Nhánh 1 ở trạng thái treo.
2. Pivot, kèm một thí nghiệm chẩn đoán ngắn trên CUB val (`diffha_l`: HA + đầu tuyến tính) để biết lỗi do đầu luật hay do HA.
   Kết quả chỉ là khám phá, không đảo quyết định cổng.
3. Thiết kế lại Nhánh 1 (đầu luật / can thiệp) và đặt cổng mới. Đây là đổi thiết kế sau khi đã xem số, phải ghi rõ trong bài.

## Kết quả chẩn đoán (EXP-0004)
DiffHA đầu tuyến tính 0.549, đầu luật 0.322, Soft-CBM 0.617. Đầu luật là nguyên nhân lớn nhất; vẫn còn kém 6.8 điểm,
chưa biết do rời rạc hoá hay do HA. Nhánh 1 treo; chuyển sang Stage 9 của Nhánh 2.

## Kết quả đối chứng (EXP-0005)
Với đầu tuyến tính, accuracy của HA (0.549), mốc chia đều (0.544) và Ord2 (0.551) không khác nhau. Khoảng cách tới Soft-CBM (0.617)
do rời rạc hoá 7 mức. Can thiệp: Ord2 tốt hơn HA. Trên CUB val không có bằng chứng cho lợi ích của cấu trúc HA (S1).
Hệ quả cho Nhánh 2: giả thuyết Q2 (HA hơn Ord2) có cơ sở thấp; nên ưu tiên kiểm Q2 sớm trên tập phát triển đủ khó.
