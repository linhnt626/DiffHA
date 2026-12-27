# ADR-0010 — Kết quả cổng M2 (Nhánh 2): KILL theo luật đã đóng băng

- Ngày: 2026-12-25. Trạng thái: **accepted** (user chốt Stage 15 ngày 2026-12-27, xem ADR-0014). Luật theo ADR-0009; số liệu từ EXP-0006..0015 (đã freeze) và experiments/analysis_branch2/m2_analysis.json.
- Giao thức: 10 tập OpenML, 5-fold x 3 seed, 4 cấu hình dò bằng nhau, Wilcoxon một phía trên 10 tập, Holm trên Q1-Q3.

| Giả thuyết | Kết quả | p thô | p Holm | Đạt |
|---|---|---|---|---|
| Q1 HA không kém Gaussian quá 1.5 điểm | HA − Gaussian = −0.19 điểm trung bình | 0.0010 | 0.0029 | có |
| Q2 HA hơn Ord2 (accuracy hoặc suy giảm nhiễu) | accuracy −0.02 điểm (p 0.42); suy giảm ít hơn 0.19 điểm (p 0.065); p = 2 x min = 0.131 | 0.131 | 0.262 | không |
| Q3 HA bền nhiễu hơn Gaussian | suy giảm HA lớn hơn Gaussian 0.65 điểm | 0.862 | 0.862 | không |

- **M2 = Kill** (Go cần Q1 VÀ Q2). Dự đoán từ ADR-0008 đúng.
- Accuracy sạch trung bình: HA 0.9160, Ord2 0.9162, Gaussian 0.9180, Uniform 0.9183, Ord-full 0.9171. Tham chiếu: XGBoost 0.9218, EBM 0.9194, MLP 0.9003.
  Năm biến thể mờ hoá khác nhau dưới 0.25 điểm; cấu trúc HA không đổi accuracy.
- Dưới nhiễu sigma 0.1: HA 0.8424, Ord2 0.8407, Gaussian 0.8508. Gaussian tốt hơn tuyệt đối, chủ yếu nhờ pendigits (0.904 so với 0.846); các tập còn lại chênh dưới 2 điểm.
- Gaussian tự do bị đảo thứ tự ở 46.8% đặc trưng trung bình, nhưng không mất accuracy. Nghĩa là "không đảo thứ tự" là một tính chất, không phải lợi thế dự đoán.
- Độ ổn định luật mạnh nhất dưới nhiễu: HA 0.518, Ord2 0.506, Gaussian 0.502 (chênh nhỏ, chưa kiểm định, mô tả).
- Hạn chế: chưa đọc hai chương LNICST (ADR-0009); EBM/XGBoost/MLP dùng tham số mặc định; một tập (pendigits) quyết định phần lớn chênh lệch nhiễu của Gaussian; Pima/wdbc cần xác minh giấy phép gốc.
- Hệ quả đề xuất: Nhánh 2 không thành bài phương pháp. Giữ làm kết quả âm cùng EXP-0003..0005 (HA không thắng Ord2 ở cả hai nhánh). Việc cần user quyết: (a) viết gộp một bài kết quả âm "cấu trúc hedge-algebra không đem lợi dự đoán so với phân hoạch có thứ tự cùng số tham số"; (b) chuyển sang Nhánh 3 (M3 2027-03-14) và để phần HA làm phụ.
