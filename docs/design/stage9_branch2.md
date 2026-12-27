# Stage 9 — Thiết kế thí nghiệm Nhánh 2 (HA-ANFIS)

Trạng thái: **ĐÃ DUYỆT gate 9 (2026-12-25, ADR-0009).** Mục 2-7 đóng băng; muốn đổi phải ghi ADR mới. User chấp nhận rủi ro chưa đọc hai chương LNICST. User chọn chạy trọn thiết kế (ADR-0008) dù Q2 dự đoán trượt; mục đích là kết quả âm sạch.
Cơ sở: tài liệu gốc mục 3, ADR-0003, literature/synthesis.md, literature/prior_art/n2_ha_anfis_2026-12-20.md.
**Rủi ro chấp nhận (ADR-0003):** chưa đọc toàn văn hai chương LNICST của Nguyen Van Han; nếu trùng phương pháp thì kết luận đổi và bài phải trích hai chương đó.

## 1. Câu hỏi và đóng góp được claim
- RQ: trong ANFIS TSK học bằng gradient, ràng buộc các mốc theo HA (2 tham số mỗi đặc trưng) có lợi gì so với một tham số hoá
  có thứ tự bất kỳ cùng số tham số, mà không mất accuracy so với ANFIS Gaussian tự do?
- Không claim là mới: HA + ANFIS, MF có thứ tự, sparsemax/entmax.

## 2. Mô hình
Đặc trưng đưa về [0,1] bằng phân vị ước lượng trên train. 7 từ mỗi đặc trưng. Tầng luật và hệ quả TSK bậc 1 **giống hệt** cho mọi biến thể;
chỉ tầng mờ hoá khác:

| Biến thể | Tham số mờ hoá mỗi đặc trưng | Vai trò |
|---|---|---|
| HA-SQM (đề xuất) | 2 (theta, alpha) | |
| Uniform | 0 | cấu trúc cố định |
| Ord2 | 2, không HA | **ablation quyết định** |
| Ord-full | 8 (softmax của 8 khoảng, cumsum) | thứ tự, tự do hơn |
| Gaussian | 14 (tâm, rộng) | ANFIS chuẩn |

MF chính: phân hoạch tam giác Ruspini (mã `algebra.py`). Phụ: Gaussian khoá tâm, sigma = kappa x khoảng cách nhỏ nhất, kappa 0.4/0.55/0.7.
Luật: số luật R cố định trong lưới dò, cường độ chuẩn hoá bằng sparsemax, phạt chống sụp đổ.

## 3. Dữ liệu
10 tập OpenML chỉ có đặc trưng số, không thiếu giá trị, giấy phép "Public" theo OpenML (ID đã xác minh 2026-12-24):

| Tập | ID | n | Đặc trưng | Lớp |
|---|---|---|---|---|
| MagicTelescope | 1120 | 19020 | 10 | 2 |
| spambase | 44 | 4601 | 57 | 2 |
| wdbc | 1510 | 569 | 30 | 2 |
| diabetes (Pima) | 37 | 768 | 8 | 2 |
| page-blocks | 30 | 5473 | 10 | 5 |
| waveform-5000 | 60 | 5000 | 40 | 3 |
| satimage | 182 | 6430 | 36 | 6 |
| segment | 36 | 2310 | 19 | 7 |
| wall-robot-navigation | 1497 | 5456 | 24 | 4 |
| pendigits | 32 | 10992 | 16 | 10 |

Hồi quy logistic 3-fold đạt 0.67-0.98 nên không tập nào bão hoà. Tập phát triển (vehicle, phoneme, kc1, steel-plates-fault) không dùng trong 10 tập.
Giấy phép gốc của Pima và wdbc cần xác minh trước khi công bố. Chia: 5-fold phân tầng ngoài x 3 seed; validation tách 25% từ train mỗi fold;
phân vị ước lượng trên train; ngân sách dò bằng nhau (4 cấu hình: lr {3e-3, 1e-2} x số luật {50, 200}) cho mọi biến thể.

## 4. Baseline
Gaussian ANFIS, Ord2, Ord-full, Uniform, MLP, XGBoost, EBM (chỉ để tham chiếu, không vào luật Go). Bộ phân lớp HA tối ưu tiến hoá: cài nếu còn thời gian, không chặn M2.
SC-ANFIS chỉ thêm nếu tái lập được.

## 5. Chỉ số
Accuracy, macro-F1; số luật dùng và độ dài luật; tỉ lệ đảo thứ tự (Gaussian tự do); suy giảm accuracy dưới nhiễu Gaussian
sigma 0.05/0.1/0.2 trên đặc trưng đã chuẩn hoá; tỉ lệ mẫu giữ nguyên luật mạnh nhất dưới nhiễu.

## 6. Giả thuyết và thống kê
Đơn vị là tập dữ liệu (n=10, trung bình qua 15 lần chạy mỗi tập). Chỉ ba biến thể HA, Ord2, Gaussian vào các giả thuyết. Wilcoxon ghép cặp một phía, Holm trên 3 p-value.
- **Q1 (không kém):** accuracy HA-SQM không kém Gaussian ANFIS quá 1.5 điểm.
- **Q2 (lợi ích của HA):** HA-SQM hơn Ord2 về accuracy HOẶC về suy giảm dưới nhiễu sigma 0.1 (p của Q2 = 2 x p nhỏ hơn).
- **Q3 (bền với nhiễu, H2.2):** suy giảm của HA-SQM nhỏ hơn Gaussian ANFIS. Báo kèm accuracy tuyệt đối dưới nhiễu:
  mô hình xuất phát thấp không được tính là bền hơn nếu accuracy dưới nhiễu cũng thấp hơn.

## 7. Cổng M2 (2027-02-14)
- **Go:** Q1 đạt VÀ Q2 đạt. **Kill:** ngược lại. Q2 trượt nghĩa là không có đóng góp riêng cho HA (ADR-0003).
- Rủi ro đã biết, và đã thấy ở kiểm tra sớm (ADR-0008): HA-SQM và Ord2 gần như tương đương, nên Q2 dự đoán là trượt.
  Nếu trượt: Nhánh 2 không thành bài phương pháp; kết quả viết như kết quả âm cùng EXP-0003..0005.

## 8. Bài học từ cổng M1 (bắt buộc trước khi đóng băng)
1. Chạy thử trên 2 tập phát triển: mỗi biến thể phải đạt accuracy cách Gaussian ANFIS hoặc MLP trong mức hợp lý, rồi mới đóng băng mục 3-7.
2. Kiểm tra tầng luật riêng (đủ dung lượng, không sụp đổ) trước khi ghép.
3. Mọi chỉ số "tương đối" (mức suy giảm, mức tăng) phải đi kèm giá trị tuyệt đối.
4. Đo sàn nhiễu của chỉ số mới trên dữ liệu giả lập trước khi đưa vào luật cổng.

## 9. Quyết định (D1-D4 đã chấp nhận 2026-12-22)
- D1: MF chính là tam giác Ruspini, Gaussian khoá tâm làm ablation (đề xuất), hay ngược lại như tài liệu gốc ưu tiên.
- D2: biên không kém 1.5 điểm (giữ theo research-state.yaml).
- D3: luật Go của M2 như mục 7.
- D4: nếu chưa lấy được hai chương LNICST: chạy thử trên tập phát triển trước, chưa đóng băng (đề xuất).

## 10. Điều kiện gate 9
- ADR-0003 đòi đọc hai chương LNICST trước gate này; chưa có. Duyệt nghĩa là user chấp nhận rủi ro trùng phương pháp, và bài (nếu có) phải trích hai chương đó.
- Sau duyệt: đóng băng mục 2-7 bằng sha256 trong ADR-0009, rồi tạo EXP cho 10 tập.
