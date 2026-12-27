# ADR-0008 — Kiểm tra sớm Q2 của Nhánh 2

- Ngày: 2026-12-23. Trạng thái: accepted. User chọn phương án 2 (chạy trọn thiết kế) ngày 2026-12-24.
- Số liệu: experiments/pilot_branch2/q2_early.json (khám phá, 3 tập phát triển, 10 seed, đầu luật; chưa đóng băng).

## Kết quả (quy tắc đặt trước: tập có tín hiệu khi CI95 của HA - Ord2 nằm hẳn trên 0)
| Tập | HA sạch / nhiễu | Ord2 sạch / nhiễu | HA - Ord2 sạch (CI95) | HA - Ord2 nhiễu (CI95) |
|---|---|---|---|---|
| vehicle | 0.729 / 0.663 | 0.735 / 0.662 | -0.006 [-0.029, +0.021] | +0.001 [-0.007, +0.010] |
| phoneme | 0.878 / 0.786 | 0.876 / 0.784 | +0.002 [-0.003, +0.007] | +0.001 [-0.004, +0.007] |
| kc1 | 0.855 / 0.840 | 0.855 / 0.840 | -0.001 [-0.007, +0.005] | -0.001 [-0.007, +0.006] |

- HA không hơn Ord2 ở tập nào, sạch hay có nhiễu; mọi khoảng tin cậy chứa 0 và hiệu số dưới 1 điểm. Q2 không đạt.
- HA so với Gaussian tự do: trên phoneme kém 0.9 điểm khi sạch nhưng hơn 0.45 điểm dưới nhiễu (CI loại 0); vehicle kém 1.4 điểm
  khi sạch (CI chạm 0); kc1 không khác. Q1 (không kém quá 1.5 điểm) có vẻ đạt, nhưng chưa kiểm trên 10 tập chính.
- Cùng hướng với EXP-0005 (CUB): HA không hơn mốc có thứ tự không dùng HA.
- Giới hạn: 3 tập, MF tam giác, 7 từ, nhiễu Gaussian trên đặc trưng phân vị. Chưa thử Gaussian khoá tâm theo HA, nhiều từ hơn, hay dữ liệu lệch mạnh.

## Lựa chọn
1. (Đề xuất) Dừng Nhánh 2 như bài báo phương pháp (ADR-0003: Q2 trượt nghĩa là không còn đóng góp riêng). Chuyển sang Stage 9 của Nhánh 3,
   giữ EXP-0003/0004/0005 và pilot làm tư liệu kết quả âm.
2. Chạy hết thiết kế (10 tập, gate M2 14/02) dù dự đoán Q2 trượt, để có bằng chứng kết quả âm sạch cho một bài ngắn.
3. Thử một lần nữa Nhánh 2 với biến thể khác (Gaussian khoá tâm HA, kappa 0.4-0.7) trên 3 tập này trước khi quyết; chi phí thấp.
