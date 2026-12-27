# ADR-0003 — Thu hẹp đóng góp Nhánh 2 (HA-ANFIS)

- Ngày: 2026-12-20. Người quyết: user. Trạng thái: chấp nhận.

## Bối cảnh
ANFIS dựa trên Đại số gia tử đã được công bố (DOI 10.1007/978-3-032-12846-1_5; chưa đọc toàn văn).
Xem literature/prior_art/n2_ha_anfis_2026-12-20.md.

## Quyết định
- KHÔNG claim "HA + ANFIS" là mới. Không claim sparsemax/entmax hay "MF có thứ tự" là mới.
- Đóng góp được claim: tái tham số hoá khả vi các mốc SQM (2 tham số mỗi đặc trưng), học đầu-cuối bằng gradient,
  và bằng chứng thực nghiệm về giá trị của cấu trúc HA.
- Ablation then chốt: MF có thứ tự theo tham số hoá KHÔNG dùng HA (mốc = cumsum softplus/softmax).
- Baseline bắt buộc thêm: bộ phân lớp HA tối ưu tiến hoá; Gaussian ANFIS.

## Hệ quả
- H2.1 đổi: so thêm với MF có thứ tự không dùng HA. Nếu HA không hơn ablation này thì Nhánh 2 không còn đóng góp riêng
  (xét gộp vào Nhánh 1 tại M2).
- Đọc toàn văn hai chương LNICST trước gate 9 của Nhánh 2.

## Bổ sung 2026-12-20 (sau Stage 6)
Zhang2026 đã ablate MF có thứ tự vs không thứ tự. Ablation của ta đổi thành: HA-SQM vs MF có thứ tự không HA
CÙNG số tham số (và thêm biến thể cumsum đầy đủ).
