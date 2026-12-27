# ADR-0009 — Duyệt gate 9 cho Nhánh 2

- Ngày: 2026-12-25. Người quyết: chủ dự án (user). Trạng thái: accepted.
- Quyết định: duyệt docs/design/stage9_branch2.md (10 tập OpenML, 5-fold x 3 seed, Q1-Q3, Go = Q1 VÀ Q2 ở M2 2027-02-14), D1-D4 như đề xuất.
- Đóng băng mục 2-7, sha256 (từ "## 2." tới trước "## 8."): `df4a3017a4c7868095c11af0bf247aef6c63e0b2798e0e2a1cccf20fafbe5053`
- Chấp nhận rủi ro: chưa đọc hai chương LNICST (Han 2026) mà ADR-0003 yêu cầu trước gate này. Nếu bài được viết phải trích hai chương và kiểm lại độ trùng.
- Biết trước khi duyệt (ADR-0008): kiểm tra sớm trên 3 tập phát triển cho thấy HA ≈ Ord2, nên Q2 dự đoán trượt. Chạy trọn để có kết quả âm sạch.
- Làm rõ khi cài đặt, không đổi nội dung mục 2-7:
  - Q1 kiểm bằng Wilcoxon một phía trên (HA − Gaussian + 0.015) > 0; Q2 trên hiệu accuracy sạch và trên (suy giảm Ord2 − suy giảm HA) ở sigma 0.1, p = 2 x min; Q3 trên (suy giảm Gaussian − suy giảm HA) ở sigma 0.1. Holm trên 3 p-value, ngưỡng 0.05.
  - Suy giảm = accuracy sạch − accuracy dưới nhiễu (trung bình 5 lần nhiễu, cắt về [0,1]); báo kèm accuracy tuyệt đối dưới nhiễu.
  - Mỗi (tập, fold, seed) chọn cấu hình theo accuracy validation; mọi biến thể dùng cùng 4 cấu hình. MLP/XGBoost/EBM chỉ tham chiếu, tham số mặc định.
