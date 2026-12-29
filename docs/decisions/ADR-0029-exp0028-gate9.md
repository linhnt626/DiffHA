# ADR-0029 — Duyệt gate 9 và đóng băng thiết kế EXP-0028 (sàn phát hiện + đối chứng âm)
- Ngày: 2026-12-28. Người quyết: user ("đồng ý, làm EXP-0028"). Trạng thái: accepted.
- Đóng băng mục "## Vấn đề" trở xuống của docs/design/stage9_exp0028_mde_floor.md, sha256: `6de60d78bbd3f9e989f3a48f10fcede1c3687d13a1fd7378c17fd49763f44499`
- Hậu kiểm; báo bất kể hướng; không sửa thí nghiệm đã đóng băng (EXP-0026 giữ nguyên).
- Thay đổi so với đề xuất lời: mức 0.005/0.01 RMS không đạt được bằng tham số HA thuần (sàn ~0.0135 RMS ở θ=0.5), nên dùng chân lý nội suy giữa Ord2 gần nhất và HA(α=0.5327); λ=0 thành đối chứng âm chính xác.
- Mã: scripts/synth_b2_v4.py, run_exp0028.sh, analyze_exp0028.py.
