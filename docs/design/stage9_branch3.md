# Stage 9 — Thiết kế thí nghiệm Nhánh 3 (Conformal HA)

Trạng thái: **ĐÃ DUYỆT gate 9 (ADR-0011) và ĐÓNG BĂNG mục 2-6 (ADR-0012, 2026-12-26).** Muốn đổi phải ghi ADR mới. Mốc M3: 2027-03-14.
Cơ sở: tài liệu gốc mục 4, literature/prior_art/n3_conformal_ha_2026-12-20.md (CLEAR), literature/synthesis.md (H3 viết lại), ADR-0010.

## 0. Bối cảnh bắt buộc đọc
Hai nhánh trước cho cùng một kết quả: cấu trúc HA không hơn phân hoạch có thứ tự cùng số tham số (S1 ở EXP-0005, Q2 ở EXP-0006..0015).
Nhánh 3 dùng độ mờ F(x) lấy từ chính tầng HA, nên **câu hỏi quyết định phải là: F từ HA có hơn F từ phân hoạch có thứ tự không HA (Ord2) và hơn entropy?**
Nếu không, Nhánh 3 chỉ còn là "conformal theo chủ thể trên một bộ phân lớp mờ", không phải đóng góp HA.

## 1. Câu hỏi
- RQ3.1 (= H3.1): F(x) có thông tin về lỗi ngoài xác suất dự đoán, và HA cho thông tin đó nhiều hơn Ord2?
- RQ3.2 (= H3.2): dưới split conformal phân cấp (HCP, theo chủ thể), score chuẩn hoá (1-p_y)/(1+eta*F(x)) cho tập nhỏ hơn LAC ở cùng alpha?
- Coverage KHÔNG phải giả thuyết: HCP bảo đảm cho mọi score cố định trước (Lee 2023). Chỉ kiểm bằng mô phỏng như unit test mã.
- Không claim là mới: split conformal, LAC/APS/RAPS, HCP; không claim "fm(W) lớn nhất" (xem 2.2).

## 2. Mô hình và score
### 2.1 Bộ phân lớp
FuzzyNet (src/diffha/anfis.py) với đầu luật sparsemax trên đặc trưng backbone đóng băng đã giảm chiều, hoặc trên đặc trưng bảng. Ba biến thể mờ hoá giống Nhánh 2: HA, Ord2, Gaussian (Gaussian không có F xác định theo thứ tự nên chỉ dùng làm bộ phân lớp đối chứng).
Mọi biến thể cùng ngân sách dò (4 cấu hình), cùng tiền xử lý.

### 2.2 Định nghĩa F (đã sửa theo thí điểm, ADR-0011/0012)
F chính = **entropy độ thuộc** của phân hoạch: với mỗi khái niệm j, q = p_j / sum(p_j), H_j = -sum q log q / log K; F(x) = sum_j (w@pi)_j H_j, w là cường độ luật sparsemax, pi là trọng số khái niệm của luật. Cùng công thức cho HA và Ord2 (F_HA, F_Ord2), mỗi biến thể dùng chính bộ phân lớp của nó.
F phụ = độ rộng đoạn SQM (thí điểm: F_HA(width) gần hằng trên Mice, CV 0.012), chỉ báo cáo mô tả và làm ablation. Không gọi là fm cổ điển (fm(W) lớn nhất chưa đối chiếu với Nguyen-Wechler).
F không phụ thuộc y nên score chính là score chuẩn hoá: y ∈ C(x) ⇔ (1-p_y)/(1+eta*F(x)) ≤ T. Score cộng (1-p_y)+eta*F là ablation.
eta chọn trong {0.5, 1, 2, 4, 8} trên các chủ thể validation (không dùng cal/test): eta làm tập nhỏ nhất với T = phân vị 0.8 có trọng số 1/N_k của score trên chủ thể validation (chỉ để chọn eta, không dùng để bảo đảm; không có khối +∞ nên dùng được khi val có ít chủ thể), hoà thì lấy eta nhỏ; cùng eta cho mọi alpha.

### 2.3 Hiệu chuẩn
HCP: chủ thể là đơn vị hoán vị; train / cal / test là ba nhóm chủ thể rời nhau. Cần ≥ 19 / 9 / 4 chủ thể cal cho alpha = 0.05 / 0.1 / 0.2. eta chọn trên một nhóm chủ thể riêng (không dùng cal/test).

## 3. Dữ liệu (chốt theo yêu cầu user 2026-12-25: chỉ dùng tập công khai, không cần thoả thuận hay đăng ký)
Loại: MSU-MFSD, CASIA-FASD (có Agreement.pdf), Derm7pt (phải đăng ký). Face anti-spoofing và Derm7pt ra khỏi Nhánh 3.

| Tập | Nguồn, giấy phép | Chủ thể | Mẫu | Đặc trưng | Lớp | Ghi chú |
|---|---|---|---|---|---|---|
| UCI HAR | UCI id 240, CC BY 4.0, tải được và đã kiểm zip ngày 2026-12-25 | 30 (train 21, test 9; subject_*.txt) | 10299 (281-409 mỗi chủ thể) | 561 đặc trưng cửa sổ cảm biến | 6 | đặc trưng thủ công có sẵn; chia lại chủ thể theo mục 2.3, không dùng chia train/test gốc |
| Mice Protein Expression | OpenML 46617 (gốc UCI id 342, CC BY 4.0) | 73 chuột (MouseID dạng "309_1": số chuột + lần đo) | 1095 (15 mỗi chuột) | 77 biểu hiện protein | 8 (nhãn hằng theo chuột) | có 1906 giá trị thiếu: điền trung vị của train; nhãn là mức chuột nên mọi lần đo của một chuột cùng lớp |

- Cả hai đa lớp, nên kích thước tập có thông tin. Số chủ thể: HAR 30 (train/cal/test khoảng 14/8/8 hoặc 12/9/9), Mice 73 (khoảng 37/18/18). Với 30 chủ thể chỉ có thể báo alpha 0.2 và 0.1 (cần ≥ 4 và ≥ 9 chủ thể cal); alpha 0.05 chỉ báo trên Mice nếu cal ≥ 19.
- Chia chủ thể (đã sửa theo thí điểm): bốn nhóm rời nhau fit / val / cal / test. **Mice** (nhãn hằng theo chuột): phân tầng theo lớp, 27/8/16/22; báo alpha 0.1 và 0.2. **HAR** chính: 10/4/8/8, chỉ báo alpha 0.2 (K=8 < 9 nên alpha 0.1 không khả thi); **HAR phụ** 9/3/9/9 cho alpha 0.1 (báo mô tả, không vào luật Go).
- **20 lần chia ngẫu nhiên** mỗi cấu hình (seed 0-19); ghi phương sai theo cách chia. Các lần chia dùng chung chủ thể nên CI của mục 6 là bootstrap hai tầng: lấy mẫu lại các lần chia, rồi lấy mẫu lại chủ thể test trong mỗi lần chia.
- Dữ liệu mô phỏng có cụm: chỉ làm unit test/đo sàn, không phải kết quả.
- Số tập chỉ là hai nên kết luận Nhánh 3 là "bằng chứng trên hai tập", không dùng Wilcoxon trên tập; hạn chế này phải ghi vào bài. Có thể thêm tập thứ ba nếu tìm được tập công khai có ID chủ thể (chưa có).

## 4. Baseline
Cùng HCP cho mọi score: LAC (1-p_y), APS không ngẫu nhiên hoá (tổng xác suất các lớp có p ≥ p_y), RAPS (APS + 0.01·max(0, hạng-2), không dò), LAC trên xác suất hiệu chỉnh nhiệt độ (T chọn trên val), LAC trên bộ phân lớp Ord2 và Gaussian, score chuẩn hoá-Ord2 (F_Ord2), score cộng-HA (ablation), score chuẩn hoá bằng F độ rộng. So sánh phát hiện lỗi: p_max đơn, p_max + entropy dự đoán (lớp), p_max + F_Ord2.

## 5. Chỉ số (luôn kèm giá trị tuyệt đối)
Coverage (trung bình và nhóm tệ nhất), kích thước tập trung bình và tỉ lệ rỗng/1/≥2, AUROC phát hiện lỗi, AURC, ECE, accuracy của bộ phân lớp. Bootstrap theo chủ thể; lặp ≥ 20 lần chia chủ thể ngẫu nhiên khi số chủ thể nhỏ.

## 6. Giả thuyết và luật Go (M3)
Phát hiện lỗi = hồi quy logistic trên (logit p_max, F) khớp trên mẫu cal, AUROC trên mẫu test; so từng cặp theo lần chia.
- **G1 (H3.1), trên mỗi tập:** AUROC(p_max + F_HA) hơn AUROC(p_max đơn của HA), VÀ hơn AUROC(p_max + F_Ord2 của Ord2), VÀ hơn AUROC(p_max + entropy dự đoán của HA); CI 95% bootstrap hai tầng của mỗi hiệu > 0.
- **G2 (H3.2), trên mỗi (tập, alpha khả thi):** kích thước tập trung bình của score chuẩn hoá-HA nhỏ hơn LAC-HA VÀ nhỏ hơn score chuẩn hoá-Ord2 (CI 95% của hiệu < 0), độ phủ trung bình theo chủ thể ≥ 1-alpha. Alpha khả thi: Mice 0.1 và 0.2; HAR 0.2 (HAR phụ 0.1 báo mô tả).
- **Go:** G1 và G2 cùng đạt **trên cả hai tập**. Chỉ đạt một tập: Kill cho bài phương pháp (báo cáo như kết quả một tập). Nếu hơn LAC nhưng không hơn Ord2/entropy: kết luận "độ mờ hữu ích, không nhờ HA".
- Báo kèm giá trị tuyệt đối: AUROC, kích thước tập, độ phủ, tỉ lệ tập rỗng/1/≥2, độ phủ tệ nhất theo lớp, AURC, ECE, accuracy.
- Rủi ro đã biết: HA ≈ Ord2 ở Nhánh 1 và 2 nên G1/G2 vế Ord2 dễ trượt; chấp nhận trước.

## 7. Bài học M1/M2 áp dụng (trước khi đóng băng)
1. Thí điểm trên tập phát triển (không dùng trong kết quả): bộ phân lớp phải đạt accuracy hợp lý và F phải có phương sai (không hằng).
2. Đo sàn: AUROC của F trên mô phỏng không chứa thông tin lỗi phải ≈ 0.5; coverage mô phỏng phải ≥ 1-alpha - sai số Monte Carlo.
3. Kiểm F ít phụ thuộc y (vấn đề nêu ở prior art) bằng mô phỏng trước khi chọn score.
4. Mọi chỉ số tương đối đi kèm số tuyệt đối; kiểm công suất theo số chủ thể trước khi đóng băng.

## 8. Quyết định cần user duyệt
- D1: dữ liệu = UCI HAR + Mice Protein (mục 3), theo chỉ định của user; chấp nhận chỉ có hai tập.
- D2: định nghĩa F là độ rộng đoạn SQM (mục 2.2), không phải fm cổ điển.
- D3: luật Go G1 VÀ G2, có điều kiện hơn Ord2 và entropy (mục 6).
- D4: thí điểm trên tập phát triển trước khi đóng băng (mục 7), như đã làm ở Nhánh 2.
