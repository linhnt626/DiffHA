# ADR-0014 — Quyết định Stage 15 toàn chương trình: bài kiểm toán thực nghiệm gộp

- Ngày: 2026-12-27. Người quyết: user (lệnh "triển khai tiếp theo kế hoạch ke_hoach_trien_khai_bai_bao_1_audit.md"). Trạng thái: accepted.
- Bối cảnh: ADR-0007 (M1 = PIVOT), ADR-0010 (M2 = Kill), ADR-0013 (M3 = Kill). Cả ba nhánh cho HA ≈ Ord2.
- Quyết định: phương án (a), viết **một bài kiểm toán preregistered** gộp EXP-0003..0018 và EXP-0001, thêm một thí nghiệm khép kín EXP-0019 (Gaussian khoá tâm HA). Không dừng chương trình. Kế hoạch: `docs/ke_hoach_trien_khai_bai_bao_1_audit.md`.
- Chuyển trạng thái giả thuyết: H1.2, H1.3, H2.1, H2.2, H3.1, H3.2 giữ "refuted"; thêm hướng "paper n1 = audit".
- Ràng buộc đã nhắc lại: không mở rộng sang dữ liệu mới/kiến trúc mới; EXP-0019 chỉ chạy sau khi user duyệt gate 9 và thiết kế được đóng băng; số trong bài chỉ lấy từ `experiment_summary.json` đã freeze.
- Chưa làm trong ADR này: git init/commit (cần user duyệt vì repo gốc ARC_Diff_HA chứa nhiều dự án), xoay khoá bị lộ (việc của user).
