# Stage 9 — EXP-0024..0027: bốn thí nghiệm bổ sung theo phản biện TMLR (đặt trước)
- Trạng thái: **ĐÃ DUYỆT gate 9 (2026-12-28, ADR-0027); các mục EXP-0024..0027 ĐÓNG BĂNG.** Soạn 2026-12-28. Nguồn: `paper/n1/versions/v1.2_20261227/src/phan_bien_tmlr_main_pdf.md` (Mục tiêu 1, yêu cầu 2–4), ADR-0026.
- Minh bạch: cả bốn là **hậu kiểm** (thiết kế sau khi thấy mọi kết quả của bài). Bài sẽ gọi chúng là post hoc, cùng nhóm EXP-0019–0023. Kết quả báo bất kể hướng; không sửa thí nghiệm đã đóng băng.
- Không mở rộng: không biến thể kiến trúc mới, không tập dữ liệu thật mới. Giao thức huấn luyện, lưới 4 cấu hình, 5 fold × 3 seed, nhiễu σ ∈ {0.05, 0.1, 0.2} giữ như EXP-0006..0015.

## EXP-0024 — tiền xử lý không phẳng hoá (W1)
- Câu hỏi: kết luận "HA ≈ Ord2" ở EXP-0022 có còn khi quantile transform (làm mọi phân phối thành đều) được thay bằng phép giữ độ lệch?
- Thêm `--scaler {quantile,minmax,robust}` vào `scripts/run_branch2.py` (mặc định `quantile`, hành vi cũ không đổi, kiểm bằng so sánh s0_f0 wdbc với EXP-0006).
  - `minmax`: (x − min_train)/(max_train − min_train), val/test cắt vào [0,1].
  - `robust`: cắt tại phân vị 1 và 99 của train rồi min-max (đuôi nặng không nén phần thân về 0).
- Dữ liệu: 10 tập OpenML của Nhánh 2. Biến thể: `ha`, `ord2`, `uniform`, `gauss`; không chạy tham chiếu mlp/xgb/ebm.
- Kiểm định (đơn vị = trung bình theo tập, n = 10): với mỗi scaler S ∈ {minmax, robust}, TOST HA vs Ord2 biên **δ = 0.5 điểm** (hai Wilcoxon một phía, p = max) ở accuracy sạch và nhiễu σ = 0.1. Họ Holm gồm 4 kiểm định. Phụ (mô tả): HA − Uniform, HA − Gauss, độ lệch (skewness) trung vị theo tập sau scaler, CI bootstrap 95% theo tập.
- Quy tắc đọc: (a) cả 4 đạt ⇒ "HA ≈ Ord2 trong ±0.5 điểm bền với tiền xử lý". (b) HA > Ord2 qua Wilcoxon một phía + Holm ở ít nhất một scaler ⇒ kết luận của bài đổi thành "tương đương chỉ dưới quantile transform"; viết lại tóm tắt và Mục 5. (c) còn lại ⇒ không kết luận tương đương, ghi "không phát hiện ưu thế".

## EXP-0025 — quét κ đến bão hoà (W4)
- Chạy `ha_gauss` và `ord2_gauss` ở κ ∈ {2.0, 2.5, 3.0} trên 10 tập, scaler quantile, giao thức EXP-0021 (nối với κ = 0.7, 1.0, 1.5 đã đóng băng).
- Chỉ số chính: accuracy nhiễu σ = 0.1, trung bình theo tập. Bão hoà đặt trước: **|acc(κ=3.0) − acc(κ=2.0)| ≤ 0.3 điểm** và không còn tăng đơn điệu ở hai mức cuối.
- Kiểm định phụ: tại κ tốt nhất (chọn theo chỉ số chính trên **tập validation**, không theo test), `ha_gauss` so với `gauss` tự do (EXP-0019, nhiễu σ = 0.1) bằng Wilcoxon hai phía n = 10, Holm 2 (ha_gauss vs gauss, ha_gauss vs ord2_gauss). Báo kích thước hiệu ứng và CI.
- Quy tắc đọc: bão hoà ⇒ bài báo mức κ bão hoà và nói rõ đỉnh; không bão hoà ⇒ ghi quét còn dở và giữ câu "accuracy was still rising". Thắng gauss tự do không được gọi là "phương pháp mới" trong bài này.

## EXP-0026 — đường cong độ nhạy (MDE) (W4)
- Bộ sinh mới `scripts/synth_b2_v3.py` (cùng khung với `synth_b2_v2.py`: D = 8, N = 4000, nhiễu nhãn 2%, đặc trưng 1 mang thông tin, bảng nhãn [0,1,2,1,0,2,1]). Chân lý HA với θ = 0.5 và α ∈ {α₁..α₄}. Mỗi α được chọn bằng chia đôi sao cho **RMS nhỏ nhất giữa mốc HA và mốc Ord2 tốt nhất (tối ưu a, slope)** bằng d ∈ {0.02, 0.04, 0.06, 0.08} (d = 0.018 là khoảng cách thực ở EXP-0022). Nếu một d không đạt được trong α ∈ (0.5, 0.95), báo và bỏ mức đó, không thay bằng tham số khác.
- 10 tập mỗi mức (seed sinh 3000 + 10·mức + k), biến thể `ha`, `ord2`, `uniform`, giao thức EXP-0023. Chỉ chân lý họ HA (hiệu ứng ngược đã có ở EXP-0023).
- Chỉ số: chênh accuracy sạch HA − Ord2 mỗi mức (CI bootstrap theo tập), Wilcoxon một phía mỗi mức, Holm 4, và công suất = tỉ lệ tập có HA > Ord2 theo kiểm định ghép theo seed. MDE báo = d nhỏ nhất qua Holm 0.05; nếu không mức nào qua thì báo "MDE > 0.08 trong thiết kế này".
- Điều kiện hợp lệ (như EXP-0023): V — mô hình đúng họ đạt ≥ 0.9667 ở mức d = 0.08 (trần Bayes ≈ 0.9867); mức nào không hợp lệ thì loại khỏi đường cong.
- Quy tắc đọc: đường cong dùng để nói audit nhạy từ đâu trở lên; không dùng để khẳng định tương đương ở ±0.5 điểm.

## EXP-0027 — Nhánh 3 trên bộ phân lớp chung (W2)
- `scripts/run_branch3_shared.py` (sao chép khung `run_branch3.py`, cùng split, seed, lưới, bootstrap hai cấp). Chia hai chế độ, mỗi chế độ một bộ phân lớp duy nhất cho mọi F: **HA-classifier** và **Ord2-classifier**.
- F so sánh trên cùng bộ phân lớp: F_HA (entropy phân hoạch), F_HA-width (độ rộng đoạn), F_Ord2 (tính từ mạng Ord2), và đối chứng **entropy dự đoán** của softmax. F_HA-width là độ đo không dao động thay H(t) cho thí nghiệm cơ chế ở Mục 5.2 của bài (entropy phân hoạch Ruspini = 0 tại mốc, ln 2 giữa hai mốc).
- Chỉ số: G1' AUROC phát hiện lỗi (logit pmax + F, LR hiệu chuẩn trên cal) và G2' kích thước tập normalised (η chọn trên val) so với LAC cùng bộ phân lớp. Tập dữ liệu như EXP-0016/0018 (UCI HAR α = 0.2, Mice α ∈ {0.1, 0.2}). HAR-alt không chạy lại.
- Quy tắc đọc đặt trước (theo G1/G2 đã dùng): G1' đạt nếu CI 95% của AUROC(F_HA) − AUROC(F_Ord2) trên cùng bộ phân lớp nằm hẳn trên 0; G2' đạt nếu CI kích thước tập (LAC − normalised) hoặc (normalised F_Ord2 − normalised F_HA) nằm hẳn trên 0. F_HA-width tốt hơn F_HA entropy ⇒ ủng hộ giải thích dao động ở Mục 5.2; không hơn ⇒ giải thích chưa được xác nhận, bỏ khỏi bài hoặc hạ xuống giả thuyết.
- Trong bài, các kết luận trước đây "so sánh cả pipeline" được thay bằng kết quả bộ phân lớp chung nếu hai kết quả khác nhau; ghi cả hai.

## Chi phí và rủi ro
- EXP-0024: 2 scaler × 10 tập × 15 lần × 4 biến thể, ước ~vài giờ trên 40 lõi. EXP-0025: 3 κ × 10 tập × 15 lần × 2 biến thể, ước ~vài giờ. EXP-0026: 4 mức × 10 tập × 15 lần × 3 biến thể, ước ≤ 1 ngày. EXP-0027: 2 tập × 20 split, ước vài giờ. Chạy tuần tự trên CPU cục bộ, không HPC.
- Rủi ro: (i) Min-Max/Robust có thể đổi kết luận (đã có quy tắc b ở EXP-0024); (ii) EXP-0026 có thể không đạt d thấp (quy tắc loại mức); (iii) bốn thí nghiệm đều hậu kiểm nên chỉ mô tả, không dùng làm bằng chứng "đặt trước".
## Việc làm nếu duyệt
1. Thêm `--scaler` vào run_branch2.py (+ test tất định), viết synth_b2_v3.py, run_branch3_shared.py, run_exp0024..0027.sh, analyze_exp0024..0027.py; `code-reviewer` soát.
2. Đóng băng mục 1 (sha256 vào ADR-0027), `new-exp` EXP-0024..0027, chạy tuần tự, analyze, `freeze-exp`, ADR-0028 ghi kết quả.
3. Cập nhật `draft_tmlr` (bảng, hình, CLAIMS, RESULTS_INDEX, STATE).
