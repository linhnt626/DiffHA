# ADR-0021 — Duyệt gate 9 và đóng băng EXP-0022 (tương đương HA≈Ord2, độ xa khởi tạo, control dương)
- Ngày: 2026-12-27. Người quyết: user ("duyệt gate 9 EXP-0022, δ = 0.5"). Trạng thái: accepted.
- Đóng băng mục 1–2 của docs/design/stage9_exp0022_equivalence_sensitivity.md (từ "## 1." tới trước "## 3."), sha256: `4d674ea6ad8696f7ee3cea54eb7260959c97dcd2a0ed4a76e77413dbd623a240`
- Biên tương đương δ = 0.5 điểm do user xác nhận; chọn sau khi thấy chênh quan sát dưới 0.25 điểm ở dữ liệu sạch (hậu kiểm, đã khai).
- Mã cần thêm trước khi chạy: --save-anchors trong run_branch2.py (mặc định không đổi), scripts/synth_b2.py, run_exp0022.sh, analyze_exp0022.py.
