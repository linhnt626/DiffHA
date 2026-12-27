# EXP-0003 — Cổng M1 trên CUB val (2026-12-21)

Kết quả theo luật đóng băng (mục 7, ADR-0006): **PIVOT**. Số liệu: `summary/experiment_summary.json` (5 seed, 20 cấu hình dò).

| Đại lượng | Kết quả |
|---|---|
| Accuracy R-bin | DiffHA 0.322, Soft 0.617, luật ngẫu nhiên 0.390 |
| P2 | trượt: chênh -0.296, CI95 [-0.318, -0.273] |
| P1 (OIS) | đạt trên danh nghĩa: excess giảm 32% |
| P3 | trượt: DiffHA không hơn UB-CBM; diện tích tuyệt đối thấp hơn Hard-CBM 0.274 |
| S1 | trượt: không hơn Ord2 |

## Đọc kết quả (chẩn đoán sau khi chạy, `analysis/`; là khám phá, không đổi quyết định cổng)
- P1 không nên được dùng làm bằng chứng: Soft lượng tử hoá 7 mức có OIS 0.104, thấp hơn DiffHA 0.123; DiffHA lại kém xa về accuracy.
- NIS của mọi mô hình học đều thấp hơn NIS của ground truth, nên không dùng được.
- Can thiệp làm giảm accuracy ở các mô hình đầu luật (DiffHA R-bin 0.319 -> 0.160, seed 0) nhưng tăng ở Soft (0.621 -> 0.920).
  Đầu luật huấn luyện riêng trên ground truth đạt 0.97-1.00, nên không phải thiếu dung lượng. Giải thích có khả năng nhất
  (chưa kiểm chứng): khi huấn luyện đồng thời, đầu luật dựa vào cách các từ trải trên 7 mức, tức là rò rỉ qua mã rời rạc.
- R-grad: từ ground truth theo ảnh, hồi quy logistic chỉ đoán lớp được 0.38, thấp hơn Hard-CBM trên khái niệm dự đoán (0.55).
  P3 như đang định nghĩa vì vậy khó đạt với mọi mô hình.
- Chưa tách được lỗi do đầu luật hay do HA: chưa chạy `diffha_l` (HA + đầu tuyến tính).
