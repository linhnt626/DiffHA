# ADR-0023 — Duyệt gate 9 và đóng băng EXP-0023 (control dương v2)
- Ngày: 2026-12-27. Người quyết: user ("duyệt", D1–D3 như đề xuất). Trạng thái: accepted.
- Đóng băng mục 1–2 của docs/design/stage9_exp0023_positive_control_v2.md (từ "## 1." tới trước "## 3."), sha256: `767aeda52acf3303df893173db40d8b6861cce12a81b243e33df29a9a94802f3`
- D1: chân lý HA (θ=0.5, α=0.8), Ord2 (a=0, dốc 1.15), D=8, N=4000, nhiễu 2%. D2: V = trung bình đúng họ ≥ 0.9667; hiệu ứng tối thiểu 0.5 điểm. D3: uniform là biến thể mô tả.
- Tham số chọn sau pilot seed 900; lô xác nhận seed 2000–2009.
- Mã thêm trước khi chạy: scripts/synth_b2_v2.py, run_exp0023.sh, analyze_exp0023.py.
