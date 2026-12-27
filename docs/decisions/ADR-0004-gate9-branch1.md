# ADR-0004 — Duyệt gate 9 cho Nhánh 1

- Ngày: 2026-12-21. Người quyết: chủ dự án (user). Trạng thái: accepted.
- Quyết định: duyệt docs/design/stage9_branch1.md với D1-D5 như đề xuất.
  D1 certainty CUB làm chân lý mức gia tử; D2 Go = P2 VÀ (P1 hoặc P3), claim "nhờ HA" cần S1;
  D3 cổng M1 trên CUB val; D4 CIFAR-100 ra khỏi phần lõi; D5 không claim fm(W) > 0.
- Đóng băng mục 2-7, sha256 (từ "## 2." tới trước "## 8."): `8ea5079ff74490d06e60ae0e0aed22d37e821b95a6fa51cf96b05758a308bc76`
- Hạn chế đã biết khi duyệt: certainty đo độ tự tin, không phải cường độ; công suất cổng trên val khoảng 0.76;
  CBM-P1TS chưa đọc; bản thiết kế 2 chưa được phản biện lại.
