# ADR-0006 — Thay đổi sau code review, trước EXP-0003

- Ngày: 2026-12-21. Người quyết: Claude đề xuất; **user duyệt 2026-12-21**. Trạng thái: accepted. Chưa có kết quả nào được xem.
- Lý do: review độc lập (agent code-reviewer) thấy OIS/NIS phụ thuộc thang giá trị và probe chưa hội tụ ở cỡ CUB val.

## Đã cài (đụng mục 4-5 đã đóng băng)
1. Probe leakage chuẩn hoá từng cột theo phần train của probe; OIS probe tối thiểu 1000 bước Adam.
2. OIS dùng cross-fitting 5 fold thay một lần chia 80/20.
3. Excess âm của DiffHA tính là 0 trong tỉ lệ giảm (không để giảm quá 100%).
4. lambda_c: log-uniform [1e-3, 10] cho mọi mô hình thay {0.1, 1, 10}, vì concept loss theo từ lúc khởi tạo
   lớn hơn BCE hàng chục lần.
5. Tính leakage ở cả R-bin và R-grad (mục 3 yêu cầu; bản đầu chỉ tính R-bin).
6. S1 "accuracy không kém quá 1 điểm" là so ước lượng điểm, không phải CI.

## Hạn chế đã đo (dữ liệu giả lập 111 khái niệm, n=1199)
- Sàn nhiễu OIS của biểu diễn liên tục không rò rỉ: 0.071 (một lần chia), 0.032 (5 fold). Rò rỉ nhỏ/vừa: 0.12 / 0.16.
- NIS: ground truth 0.636, không rò rỉ 0.652, rò rỉ nhỏ 0.647, rò rỉ lớn 0.719. NIS không tách được rò rỉ nhỏ.
  Biểu diễn rời rạc của DiffHA và biểu diễn liên tục của Soft có thể có sàn nhiễu khác nhau, nên P1 có thể
  nghiêng vì nhiễu đo chứ không vì leakage.

## Đã duyệt và cài (2026-12-21, trước khi có kết quả)
- A. P1 chỉ quyết bằng OIS (giảm excess ít nhất 15%, CI loại 0, Holm); NIS vẫn tính và báo là phụ. P1 dễ đạt hơn bản đóng băng.
- B. P3 cần cả diện tích mức tăng lẫn diện tích accuracy tuyệt đối cao hơn, so với UB-CBM (theo mức) và Hard-CBM (nhị phân);
  p = max của 4 p-value. P3 khó đạt hơn. S1 giữ nguyên.

## Chưa làm
Phân tích độ nhạy "gộp mọi mức vắng"; CEM, Soft+L_int, Gaussian ANFIS-CBM, FLARE, independent/sequential,
đối chứng luật ngẫu nhiên và dòng lệnh cho ablation (cần trước EXP-0004/0005).
