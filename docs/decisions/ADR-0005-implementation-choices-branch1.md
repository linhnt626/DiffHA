# ADR-0005 — Lựa chọn cài đặt Nhánh 1 (bổ sung cho thiết kế đã đóng băng)

- Ngày: 2026-12-21. Người quyết: Claude khi cài đặt; **user duyệt 2026-12-21, trước EXP-0003**. Trạng thái: accepted.

1. **Sửa concept loss của mô hình theo từ (lệch so với câu chữ mục 3).** "Độ thuộc trên 7 từ" nếu là hàm tam giác thì
   từ đích thường có độ thuộc 0 (loss vô hạn, không gradient) và các mốc có thể co cụm mà loss vẫn 0. Concept loss dùng
   cross-entropy trên softmax(-(s - v_r)^2 / T), T = 0.005 cố định, như nhau cho HA, UB, Ord2. Đầu phân loại không đổi
   (tam giác + ST-LQ).
2. **111 thuộc tính, không phải 112.** Lọc theo quy tắc ở mục 2 trên 80% train (4795 ảnh) cho 111; đếm trên 5994 ảnh cho 109.
   Con số 112 của Koh phụ thuộc split của họ. Không ép cho đủ.
3. Backbone: torchvision ResNet-50 IMAGENET1K_V2, transform mặc định của trọng số, không chuẩn hoá thêm feature.
4. Huấn luyện: Adam, batch 256, tối đa 200 epoch, dừng sớm 20 epoch theo accuracy val, giữ epoch tốt nhất.
5. "Không nhìn thấy": không tính concept loss, không can thiệp.
6. Concept accuracy: mô hình theo từ coi là "có" khi s > v(W) (từ giữa của phân hoạch); mô hình số khi s > 0.5.
