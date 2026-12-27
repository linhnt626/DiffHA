# EXP-0004 — Chẩn đoán: HA với đầu tuyến tính (CUB val, R-bin, khám phá)

20 cấu hình dò, 5 seed, cùng giao thức EXP-0003. Chạy sau cổng M1, không đổi quyết định cổng.

| Mô hình | Accuracy | Sau can thiệp nhị phân: 0 / 7 / 14 / 21 / tất cả nhóm (RAND) | OIS |
|---|---|---|---|
| DiffHA, đầu luật (EXP-0003) | 0.322 | 0.322 / 0.304 / 0.261 / 0.200 / 0.139 | 0.123 |
| DiffHA, đầu tuyến tính | 0.549 | 0.549 / 0.631 / 0.704 / 0.718 / 0.654 | 0.111 |
| Soft-CBM (EXP-0003) | 0.617 | 0.617 / 0.788 / 0.892 / 0.923 / 0.914 | 0.180 |

- Đầu luật chiếm khoảng 23 điểm trong khoảng cách 30 điểm.
- Đầu tuyến tính vẫn kém Soft-CBM 6.8 điểm (CI95 [-8.5, -5.1]), quá biên 3 điểm.
- Phần còn lại chưa tách được giữa rời rạc hoá 7 mức và cấu trúc HA: cần `ub_l`, `ord2_l` (chưa chạy).
