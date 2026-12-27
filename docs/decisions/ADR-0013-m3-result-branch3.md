# ADR-0013 — Kết quả cổng M3 (Nhánh 3): KILL theo luật đã đóng băng

- Ngày: 2026-12-27. Trạng thái: **accepted** (user chốt Stage 15 ngày 2026-12-27, xem ADR-0014). Luật theo ADR-0012; số liệu từ EXP-0016 (UCI HAR) và EXP-0018 (Mice), đã freeze; experiments/analysis_branch3/m3_analysis.json. 20 lần chia chủ thể, bootstrap hai tầng (1000 lần). EXP-0017 (HAR 9/3/9/9, alpha 0.1, mô tả) xem cuối.
- **M3 = Kill:** G1 và G2 trượt trên cả hai tập.

## G1 — F của HA có thông tin về lỗi? Không.
| Hiệu AUROC phát hiện lỗi | HAR | Mice |
|---|---|---|
| (p_max + F_HA) − p_max đơn | +0.0001 [−0.005, +0.005] | +0.003 [−0.032, +0.038] |
| − (p_max + F_Ord2) | +0.007 [−0.008, +0.022] | −0.022 [−0.059, +0.014] |
| − (p_max + entropy dự đoán) | −0.001 [−0.006, +0.006] | +0.004 [−0.031, +0.040] |
Tuyệt đối: HAR AUROC p_max 0.851, +F_HA 0.851, +F_Ord2 0.844; Mice 0.604, 0.606, 0.629 (F_Ord2). F không thêm thông tin ngoài p_max.

## G2 — tập nhỏ hơn LAC và hơn Ord2?
| Hiệu kích thước tập | HAR alpha 0.2 | Mice alpha 0.1 | Mice alpha 0.2 |
|---|---|---|---|
| norm_HA − LAC_HA | 0.00 [−0.003, +0.004] | **+1.21** [+0.86, +1.57] | **+0.97** [+0.61, +1.33] |
| norm_HA − norm_Ord2 | −0.034 [−0.068, −0.006] | +0.15 [−0.10, +0.39] | +0.12 [−0.23, +0.51] |
Kích thước tuyệt đối (LAC_HA / norm_HA): HAR 1.03 / 1.03; Mice alpha 0.1: 5.57 / 6.79; alpha 0.2: 3.98 / 4.94. Độ phủ trung bình đạt 1−alpha ở mọi cấu hình (HAR 0.898 so với 0.8 yêu cầu; Mice 0.952 và 0.856).

## Diễn giải
- Score chuẩn hoá bằng F **làm tập lớn hơn** trên Mice (+1 lớp trên 8) và không đổi trên HAR. Trên Mice, F không giúp tách mẫu khó nên chia cho (1+eta·F) chỉ nới tập.
- Vế "hơn Ord2" trên HAR đạt (−0.034), nhưng không do F: LAC trên Ord2 cũng 1.05 so với 1.03 của LAC trên HA, và Ord2 hiệu chuẩn kém hơn (ECE 0.177 so với 0.075). Đây là khác biệt bộ phân lớp, không phải khác biệt F; G2 vẫn trượt vì không hơn LAC.
- Các baseline: APS/RAPS lớn hơn LAC rõ trên HAR (2.47, 1.88); độ rộng đoạn F phụ (norm_ha_w) gần LAC (HA width gần hằng); temperature scaling không đổi.
- Accuracy chủ thể lạ: HAR 0.890/0.887/0.892 (HA/Ord2/Gaussian), Mice 0.422/0.421/0.408. HA ≈ Ord2 ≈ Gaussian lần thứ ba.

## Hạn chế
Chỉ hai tập; ít chủ thể (HAR 8 test, Mice 22); các lần chia dùng chung chủ thể; mạng mờ trên Mice yếu (lỗi 58%); temperature scaling chạm biên lưới (0.3) ở lần thử; chưa đọc hai chương LNICST; eta chọn trên rất ít chủ thể validation.

## Hệ quả đề xuất
Nhánh 3 không thành bài phương pháp. Cả ba nhánh cho cùng kết luận: cấu trúc HA không đem lợi thế đo được so với đối chứng có thứ tự cùng số tham số. Việc cần user quyết ở Stage 15: viết một bài kết quả âm gộp EXP-0003..0005, 0006..0015, 0016..0018, hoặc dừng chương trình HA.

## EXP-0017 (HAR chia 9/3/9/9, mô tả, không vào luật Go)
alpha 0.1 với K=9: độ phủ 0.999, tập LAC 4.66 so với 5.30 của norm_HA (+0.64, CI [+0.24, +1.08]); HCP ở K sát ngưỡng 9 gần như tầm thường (ngưỡng ≈ cực đại điểm) nên số này không cho thấy gì về F. alpha 0.2: norm_HA − LAC = +0.007 [−0.000, +0.016]. G1: F_HA − p_max đơn +0.003 [−0.000, +0.006]. Cùng kết luận với EXP-0016.
