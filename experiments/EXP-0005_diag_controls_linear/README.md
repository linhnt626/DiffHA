# EXP-0005 — Đối chứng đầu tuyến tính (CUB val, R-bin, khám phá)

Cùng giao thức EXP-0003/0004 (20 cấu hình, 5 seed). Chạy sau cổng M1, không đổi quyết định cổng.

| Mô hình (đầu tuyến tính) | Accuracy | Sau can thiệp nhị phân: 0 / 7 / 14 / 21 / tất cả nhóm (RAND) | OIS |
|---|---|---|---|
| Mốc chia đều (ub_l) | 0.544 | 0.544 / 0.604 / 0.642 / 0.625 / 0.541 | 0.130 |
| Ord2, có thứ tự không HA (ord2_l) | 0.551 | 0.551 / 0.683 / 0.809 / 0.871 / 0.886 | 0.093 |
| HA (diffha_l, EXP-0004) | 0.549 | 0.549 / 0.631 / 0.704 / 0.718 / 0.654 | 0.111 |
| Soft-CBM (EXP-0003) | 0.617 | 0.617 / 0.788 / 0.892 / 0.923 / 0.914 | 0.180 |

- Accuracy của ba biến thể rời rạc hoá giống nhau (chênh dưới 1 điểm, CI95 đều chứa 0). Khoảng cách 6-7 điểm so với Soft-CBM
  đến từ việc rời rạc hoá 7 mức, không phải từ HA.
- Can thiệp: Ord2 tốt nhất (0.886 khi sửa mọi nhóm), HA 0.654, mốc chia đều 0.541. HA kém Ord2 ở chỉ số này.
- Vì vậy S1 (lợi ích nhờ cấu trúc HA) không có cơ sở trên CUB val, kể cả với đầu tuyến tính.
