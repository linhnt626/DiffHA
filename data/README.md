`raw/` bất biến (chỉ đọc). Biến đổi qua `scripts/` → `interim/`, `processed/`. Khai báo mọi dataset trong `DATA_MANIFEST.yaml`.
Dữ liệu ≥ 10 GB hoặc ≥ 100k tệp nhỏ: stage lên NVMe của node trước khi train (`ops/nvme-cache/auto_stage_dataset.sh`), kết quả vẫn ghi lên GPFS.
