# Chuẩn cấu trúc dự án nghiên cứu ARC (v1.0)

Mục tiêu: mỗi con số trong bài báo truy ngược được tới **một thí nghiệm, một cấu hình, một phiên bản mã, một phiên bản dữ liệu**, và mỗi phiên bản bài báo biết chính xác nó dùng kết quả nào.

Tạo dự án mới: `python scripts/arc_project.py init <tên> --dest <thư mục cha>`. Dự án cũ **không** bị đụng; migrate là việc riêng, làm từng dự án (xem mục 8).

## 1. Cây thư mục

```
<project>/
├── README.md              # 1 trang: câu hỏi nghiên cứu, cách chạy lại, bản đồ thư mục
├── CLAUDE.md  STATE.md    # điều phối agent + trạng thái dài ngày (xem ARC_framework/CLAUDE.md)
├── research-state.yaml    # trạng thái máy của pipeline (stage, gate, hypotheses)
├── configs/               # cấu hình gốc, có version (base.yaml, mỗi biến thể 1 file)
├── data/
│   ├── DATA_MANIFEST.yaml # mỗi dataset: id, nguồn, giấy phép, version, sha256, split
│   ├── raw/               # BẤT BIẾN, chỉ đọc, không vào git
│   ├── interim/  processed/   # sinh ra bởi scripts/, xoá và tạo lại được
│   └── splits/            # file chia train/val/test (nhỏ, vào git)
├── src/                   # mã nguồn dùng lại (package), có test
│   └── runmeta.py         # ghi siêu dữ liệu mỗi run (commit, môi trường, seed, phần cứng)
├── scripts/               # điểm vào: tiền xử lý, train, eval, tổng hợp, vẽ hình
├── experiments/
│   ├── INDEX.md           # sổ đăng ký thí nghiệm (id, giả thuyết, trạng thái, kết luận)
│   └── EXP-0001_<slug>/
│       ├── exp.yaml       # giả thuyết, cấu hình, dữ liệu, mã, tính toán, trạng thái
│       ├── README.md      # mục đích, quan sát, kết luận (viết tay)
│       ├── runs/<run-id>/ # mỗi seed/lần chạy: config.snapshot.yaml, run_meta.json, metrics.json, train.log, ckpt/
│       ├── summary/experiment_summary.json   # tổng hợp nhiều seed (nguồn số liệu duy nhất cho paper)
│       └── exp.lock.yaml  # tạo khi "freeze": sha256 của config + summary
├── results/
│   ├── RESULTS_INDEX.yaml # mỗi bảng/hình: đường dẫn, exp, script sinh ra, sha256
│   ├── tables/  figures/  # CHỈ sinh bằng script từ experiment_summary
├── literature/            # refs.bib, knowledge cards, prior_art/ (kết quả kiểm prior art có ngày)
├── paper/
│   ├── CLAIMS.yaml        # sổ claim: mỗi khẳng định → results trong RESULTS_INDEX
│   ├── draft/             # bản đang sửa (tex, bib, hình)
│   └── versions/vX.Y_YYYYMMDD/   # bản chụp bất biến + PROVENANCE.yaml + CHANGELOG.md
├── reviews/               # round-N/: báo cáo phản biện (agent/người), response letter
├── artifacts/             # run của pipeline ResearchClaw (rc-*/)
└── docs/                  # LAYOUT.md (bản sao chuẩn này), decisions/ADR-NNNN-*.md
```

## 2. Quy tắc bất biến (vi phạm = lỗi của `validate`)

1. **Dữ liệu thô bất biến.** `data/raw/` chỉ đọc. Mọi biến đổi đi qua script ghi ra `interim/` hoặc `processed/`. Dataset khai trong `DATA_MANIFEST.yaml` kèm `sha256` (file đơn hoặc file danh sách băm cho thư mục lớn) và version.
2. **Thí nghiệm là đơn vị lưu vết.** Mỗi thí nghiệm có ID tăng dần `EXP-NNNN` và gắn một giả thuyết (`H1`…) trong `research-state.yaml`. Đổi cấu hình/mã/dữ liệu ⇒ **thí nghiệm mới**, không sửa đè thí nghiệm đã chạy xong. Sửa lỗi nhỏ ghi thành `EXP-0007b` hoặc thí nghiệm mới trỏ `supersedes: EXP-0007`.
3. **Mỗi run tự mô tả.** `run_meta.json` có: commit git (và `dirty` hay không), hash cấu hình, seed, phiên bản Python/torch/CUDA, tên máy, GPU, job PBS, thời điểm. Không có `run_meta.json` thì run không dùng được cho paper.
4. **Freeze trước khi trích số liệu.** `arc_project.py freeze-exp` ghi `exp.lock.yaml` (sha256 config + summary) và đặt `status: finished`. `validate` báo lỗi nếu file đã freeze bị đổi.
5. **Số liệu paper chỉ từ `experiment_summary.json`.** Bảng/hình trong `results/` do script sinh ra và đăng ký trong `RESULTS_INDEX.yaml` (sha256). Không dán số thủ công; không lấy số từ domain profile.
6. **Claim có nguồn.** Mỗi claim định lượng trong `paper/CLAIMS.yaml` trỏ tới một hoặc nhiều mục `RESULTS_INDEX`. Claim mới tạo ở trạng thái `provisional` cho tới khi nguồn được freeze.
7. **Phiên bản bài báo bất biến.** `snapshot-paper` sao `paper/draft/` sang `paper/versions/vX.Y_YYYYMMDD/` và ghi `PROVENANCE.yaml`: danh sách EXP, sha256 summary, commit mã, sha256 PDF, các round review đã xử lý. Bản chụp không bao giờ bị ghi đè.
8. **Prior art là một phần của hồ sơ.** `literature/prior_art/` lưu truy vấn, nguồn, ngày, kết luận (CLEAR/FOUND) trước khi viết novelty claim.
9. **Tệp lớn không vào git.** `raw/`, `ckpt/`, `*.pt`, `*.npz`, `artifacts/` bị `.gitignore`; lưu bản lớn trên GPFS (`/gpfs0/users/$USER/<project>/`) và ghi đường dẫn vào `exp.yaml: storage`.

## 3. Vòng đời một thí nghiệm

```
new-exp  →  (planned)  viết exp.yaml: hypothesis, config, data, code
         →  (running)  chạy script/PBS; mỗi run ghi run_meta.json bằng src/runmeta.py
         →  tổng hợp  summary/experiment_summary.json (ARC Stage 14)
         →  freeze-exp (finished) → đăng ký results/ → cập nhật CLAIMS.yaml → INDEX.md
```
Trạng thái hợp lệ: `planned | running | finished | failed | abandoned`. Nhiều bài báo trong một dự án: `paper/<id>/{draft,versions,CLAIMS.yaml}` (dùng `--paper <id>`). Thí nghiệm migrate từ dự án cũ ghi `provenance: partial`. Thí nghiệm `failed/abandoned` **giữ lại** kèm lý do (kết quả âm cũng là dữ liệu).

## 4. Phiên bản mã

Khuyến nghị `git init` ngay khi tạo dự án (`init --git`). `exp.yaml: code.commit` ghi commit lúc chạy; `run_meta.json` ghi lại `dirty`. Chạy với cây làm việc bẩn được phép khi thử nghiệm, nhưng `freeze-exp` cảnh báo.

## 5. Phiên bản bài báo

`v0.1` bản nháp đầu, `v1.0` bản nộp, `v1.1-r1` bản sửa sau round review 1, `v2.0` bản camera-ready. Tên thư mục: `v<ver>_<YYYYMMDD>`. `CHANGELOG.md` mỗi bản nêu thay đổi và comment review nào được xử lý (tham chiếu `reviews/round-N/`).

## 6. Liên hệ với pipeline ResearchClaw

| Stage | Ghi vào |
|---|---|
| 3-6 | `literature/`, `literature/prior_art/` |
| 8-9 | `research-state.yaml: hypotheses`, `experiments/EXP-*/exp.yaml` (planned) |
| 10-13 | `src/`, `scripts/`, `experiments/EXP-*/runs/` |
| 14 | `experiments/EXP-*/summary/experiment_summary.json`, rồi `freeze-exp` |
| 15 | `STATE.md`, `research-state.yaml` |
| 16-19 | `paper/draft/`, `reviews/round-N/` |
| 20-22 | `snapshot-paper`, `validate` phải sạch trước khi nộp |

## 7. Công cụ

```
python scripts/arc_project.py init NAME --dest DIR [--venue V] [--git]
python scripts/arc_project.py new-exp PROJECT SLUG --hypothesis H1 [--title T]
python scripts/arc_project.py freeze-exp PROJECT EXP-0001
python scripts/arc_project.py snapshot-paper PROJECT --version v0.1 [--paper ID] [--source DIR --date YYYY-MM-DD --legacy]
python scripts/arc_project.py validate PROJECT          # mã thoát ≠ 0 nếu có lỗi
```

## 8. Migrate dự án cũ (làm từng dự án, có duyệt)

Không di chuyển hàng loạt. Với mỗi dự án: (1) `init` một bản mới **cạnh** bản cũ; (2) phân loại **từng** file của dự án cũ (copy / dedup / archive / exclude + lý do) và ghi `MIGRATION_MANIFEST.yaml` (old → new, sha256), script phải dừng nếu số mục ≠ số file nguồn; (3) sao (không xoá), kiểm sha256 sau khi sao; (4) mỗi nhóm thí nghiệm cũ thành một `EXP-NNNN` với `provenance: partial` (không bịa `run_meta.json`; `validate` hạ các kiểm tra run_meta/config thành cảnh báo, `freeze-exp` cho phép thiếu summary); (5) mỗi bài báo một thư mục `paper/<id>/` (`snapshot-paper --paper <id> --source <dir> --date <ngày từ mtime> --legacy`); (6) `validate` phải 0 lỗi; (7) chỉ khi chủ dự án xác nhận mới lưu trữ bản cũ. Job PBS và checkpoint đang dùng đường dẫn cũ giữ nguyên cho tới khi chạy xong.

Bài học từ lần thử đầu (LLM_Fake-news, 2026-12-18; script mẫu: `docs/examples/migrate_llm_fakenews.py`):
- **Quét bí mật trước khi sao chép** (khoá API, mật khẩu trong `config.yaml`, file ghi chú lệnh). Không sao chép; redact giá trị; báo user xoay khoá. Bản cũ vẫn còn bí mật cho tới khi user xử lý.
- Dự án cũ thường chứa **bản sao framework** (`researchclaw/`, `tests/`, `docs/`…): so hash với ARC_framework, loại bản trùng; nếu mã pipeline khác bản hiện tại thì lưu tar.gz làm tham chiếu tái lập.
- Một tên file/đường dẫn nhìn như lỗi có thể chỉ là hiển thị bị ngắt dòng: kiểm bằng `ls | cat -A` trước khi ghi vào hồ sơ.
- Giả thuyết, điều kiện bác bỏ, kết luận không có trong dự án cũ thì để trống hoặc ghi `reconstructed: true`; không suy diễn lý do quyết định.
- Mã cũ giữ nguyên (đường dẫn cũ); ghi rõ để không tưởng đã chạy lại được.
