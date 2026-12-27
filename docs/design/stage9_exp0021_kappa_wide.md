# Stage 9 — EXP-0021: quét κ rộng cho Gaussian khoá tâm HA (xác nhận, đặt trước)
- Trạng thái: **ĐÃ DUYỆT gate 9 (2026-12-26, ADR-0019); mục 1–2 ĐÓNG BĂNG.** Soạn 2026-12-26.
- Bối cảnh: EXP-0019 (κ=0.5) cho R1–R3 trượt; EXP-0020 (pendigits, κ∈{0.3,0.5,0.7}) cho thấy accuracy nhiễu của `ha_gauss` tăng đơn điệu theo κ và chưa bão hoà ở 0.7. Kết luận "Gaussian khoá tâm không giúp" hiện chỉ đúng cho κ=0.5.
- Câu hỏi duy nhất: khi σ rộng hơn (κ ∈ {0.7, 1.0, 1.5}), `ha_gauss` có ngang `ha` tam giác dưới nhiễu trên **10 tập** không, và cấu trúc HA có còn hơn Ord2 không?
- Không mở rộng: cùng 10 tập, fold, seed, lưới, nhiễu, giao thức như EXP-0019/0020. Không dò thêm biến thể mới.
## 1. Thiết kế
- Biến thể: `ha_gauss`, `ord2_gauss`. κ ∈ {0.7, 1.0, 1.5} đặt trước, **không chọn κ theo kết quả**. κ=0.7 chạy lại trên cả 10 tập (gồm pendigits) để đồng nhất; pendigits κ=0.7 phải tái lập đúng số của EXP-0020 (kiểm tra tất định, sai thì dừng).
- Đối chứng dùng lại, ghép cặp theo (tập, seed, fold): `ha`, `ord2`, `gauss` (EXP-0006..0015) và κ=0.5 (EXP-0019). Kiểm tra n_test và băm chỉ số fold trước phân tích.
- Mã: dùng `scripts/run_branch2.py --kappa K --tag kXX --variants ha_gauss ord2_gauss --no-refs` (không đổi mã nguồn); `scripts/run_exp0021.sh`, `scripts/analyze_exp0021.py` (mới). Chạy local CPU.
## 2. Giả thuyết đặt trước (thước đo chính = accuracy nhiễu σ=0.1; Wilcoxon trên 10 tập; Holm trên 6 kiểm định)
- **N(κ), κ∈{0.7,1.0,1.5}** (không kém): `ha_gauss` không kém `ha` quá 1.5 điểm (một phía, biên 1.5 như Q1/R3).
- **S(κ), κ∈{0.7,1.0,1.5}** (cấu trúc): `ha_gauss` ≠ `ord2_gauss` (hai phía, p = 2·min của p nhiễu và p sạch).
- Mô tả, không vào Holm: xu hướng κ (0.3…1.5 trên pendigits; 0.5…1.5 trên 10 tập), khoảng cách tới `gauss` tự do, accuracy sạch (bảo vệ: không kém `ha` quá 1.5 điểm), đảo thứ tự (kỳ vọng 0), từng tập.
- Nguyên tắc đọc (đặt trước):
  - N đạt ở ít nhất một κ: hình dạng hẹp là nguyên nhân EXP-0019 trượt; ghi bài như hạn chế đã giải quyết, không như thắng lợi của Gaussian.
  - N trượt ở cả ba κ: kết luận EXP-0019 được củng cố trên 10 tập với κ rộng.
  - S đạt: cấu trúc HA có giá trị khi hình dạng đúng; báo như phát hiện mới, ghi rõ là hậu kiểm.
  - Không báo "κ tốt nhất"; không bác bỏ/xác nhận `gauss` tự do (đã có R3).
  - Nếu accuracy nhiễu tiếp tục tăng ở κ=1.5: ghi "chưa bão hoà", không ngoại suy.
## 3. Minh bạch
EXP-0021 được thiết kế **sau** khi thấy EXP-0019 và EXP-0020 (cùng lưới, cùng tập), là hậu kiểm có đặt trước giả thuyết. Bài phải ghi điều này; kết quả báo cáo bất kể hướng. Không đổi kết luận M1–M3.
## 4. Công suất và chi phí
10 tập: p một phía nhỏ nhất 1/1024 (Holm ×6 ≈ 0.006); hai phía 2/1024 (×6 ≈ 0.012). Cần ≥9/10 tập cùng hướng để đạt S. Chi phí ≈ 3 × EXP-0019 (pendigits ≈ 8–9 phút/κ; tổng ước tính sau lần chạy đầu), local 40 lõi, không dùng HPC.
## 5. Việc làm nếu duyệt
1. Đóng băng mục 1–2, ghi sha256 vào ADR-0019; `arc_project.py new-exp` tạo EXP-0021.
2. Viết `run_exp0021.sh`, `analyze_exp0021.py` (khẳng định ghép cặp, kiểm tái lập pendigits κ=0.7).
3. Chạy 3 κ × 10 tập, phân tích, `freeze-exp`, ADR-0020 ghi kết quả, cập nhật bài 1 (G4, hạn chế, tóm tắt), RESULTS_INDEX, STATE, commit.
