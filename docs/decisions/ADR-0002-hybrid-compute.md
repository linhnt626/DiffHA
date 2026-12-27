# ADR-0002 — Tính toán lai local + HPC (2026-12-20)
Trạng thái: chấp nhận (user duyệt).
Local (GTX 1080 Ti, env ARC_torch): unit test, tabular, conformal, lát Go/Kill trên features cache.
HPC TNUT (PBS, H100; submit bằng user thường, `-k oe -j oe`, ncpus <= 32/node): full train, nhiều seed, ablation.
