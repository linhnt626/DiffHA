# ADR-0012 — Đóng băng thiết kế Nhánh 3

- Ngày: 2026-12-26. Người quyết: chủ dự án (user). Trạng thái: accepted.
- Quyết định: đồng ý ba điều chỉnh từ ADR-0011 (F chính = entropy độ thuộc; Mice chia phân tầng theo lớp; HAR chính chỉ alpha 0.2, HAR phụ 9/3/9/9 cho alpha 0.1), đóng băng và chạy 20 lần chia.
- Đóng băng mục 2-6, sha256 (từ "## 2." tới trước "## 7."): `b6a1d1fc216bbae242aae7fcd309f1bc5b0ed125f3c04d35cc1336eec409e536`
- Làm rõ khi cài đặt (không đổi mục 2-6): thay "entropy khái niệm" ở G1 bằng entropy dự đoán của lớp vì F chính đã là entropy khái niệm; Go yêu cầu đạt trên cả hai tập (mục 6); APS không ngẫu nhiên hoá; RAPS lambda 0.01, k_reg 2, không dò; huấn luyện đầy đủ như Nhánh 2 (200 epoch, patience 20, 4 cấu hình lr {3e-3,1e-2} x luật {50,200}, chọn theo accuracy val).
- Hạn chế đã biết: chỉ hai tập; ít chủ thể; các lần chia dùng chung chủ thể (CI hai tầng); mạng mờ trên Mice yếu hơn logreg; chưa đọc hai chương LNICST; Mice là dữ liệu mức chuột.
