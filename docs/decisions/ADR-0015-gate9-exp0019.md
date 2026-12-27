# ADR-0015 — Duyệt gate 9 và đóng băng EXP-0019 (Gaussian khoá tâm HA)

- Ngày: 2026-12-27. Người quyết: user ("duyệt gate 9 EXP-0019, đóng băng và chạy 10 tập"). Trạng thái: accepted.
- Đóng băng mục 1-2 của docs/design/stage9_exp0019_ha_gaussian.md (từ "## 1." tới trước "## 3."), sha256: `cfde66e00204b2fbeaec9dd0f17ad1fa83af0ef5e5e44c04193660866e4eb0c5`
- Đã cài trước khi chạy: `ha_gauss`, `ord2_gauss` trong src/diffha/anfis.py (sigma_r = 0.5 x min khoảng cách tới láng giềng; hai đầu dùng một láng giềng; clamp 1e-6 chỉ chống chia 0). run_branch2.py thêm --variants, --no-refs, --adr; mặc định không đổi nên EXP-0006..0015 vẫn tái lập.
- Kiểm tra ghép cặp: chạy lại s0_f0 của wdbc cho `ha` cho đúng giá trị đã đóng băng (clean 0.9298245906829834, nhiễu 0.1 0.9368421077728272), nên ghép cặp với `ha`, `ord2`, `gauss` của EXP-0006..0015 hợp lệ.
- Test: tests/test_models.py thêm 4 test (2 tham số/đặc trưng, sigma dẫn từ mốc, không đảo thứ tự, gradient tới mốc); 34 test trong file pass.
- Nhắc lại: EXP-0019 là hậu kiểm thiết kế sau khi đã thấy M2; không đổi quyết định M1-M3.
