# EXP-0001 — Kiểm chứng đại số của tầng HA (đóng gói 2026-12-27)

Chạy `PYTHONPATH=src python scripts/run_exp0001.py` (ARC_torch). Số liệu: `summary/experiment_summary.json`.

- Cận khoảng cách eps^3: lưới 201x201 trên [eps, 1-eps]^2, eps ∈ {0.01, 0.02, 0.05, 0.1, 0.2}, float64; mốc tăng ngặt và nằm trong (0,1) ở mọi điểm. Chứng minh giấy: `docs/proofs/eps_cubed_bound.md`.
- pytest: 76 test, 0 lỗi (gradcheck float64, Ruspini, bão hoà float32, straight-through, conformal, leakage, pipeline).
- Đảo thứ tự trên 10 tập OpenML (EXP-0006..0015): HA 0%, Gaussian tự do 46.8% (trung bình). Thay cho "Heart/BCW/Diabetes" của thiết kế gốc, vì 10 tập đã chạy.
- Giới hạn: kiểm chứng số học và test, không phải chứng minh cho float32 mọi giá trị; chứng minh giấy áp dụng cho số thực.
