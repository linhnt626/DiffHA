# EXP-0022 — tương đương HA≈Ord2, độ xa khởi tạo, control dương (ADR-0021)
Thiết kế đóng băng: docs/design/stage9_exp0022_equivalence_sensitivity.md mục 1–2 (sha256 trong ADR-0021); δ = 0.5 điểm do user xác nhận. Hậu kiểm sau phản biện round 1. Chạy lại s0_f0 wdbc cho ha và ord2 trùng tuyệt đối EXP-0006 (kiểm tất định).
## Phần B — TOST trên EXP-0006..0015 (10 tập, biên ±0.5 điểm)
- Sạch: chênh trung bình −0.02 điểm, CI95 bootstrap theo tập [−0.15, +0.09], p Holm 0.004: tương đương.
- Nhiễu σ=0.1: +0.17 [−0.03, +0.38], p Holm 0.029: tương đương. Một tập (page_blocks, +0.75) vượt biên; TOST dùng Wilcoxon hạng nên không loại điều đó.
- Mô tả HA − Uniform: sạch −0.22 điểm [−0.49, +0.06]; nhiễu −0.92 [−1.80, −0.17] (Uniform nhỉnh hơn dưới nhiễu).
## Phần A — mốc học được (ha/ord2 chạy lại, lưu mốc)
- Dịch chuyển mốc trung vị so với khởi tạo: HA 0.062, Ord2 0.059 (> 0.03 ⇒ lớp có học, không phải "hầu như không học").
- Khả năng biểu diễn: Ord2 xấp xỉ mốc HA học được RMS trung vị 0.0183 (< 0.02 ⇒ theo quy tắc đặt trước, null một phần có sẵn do thiết kế); HA xấp xỉ mốc Ord2 0.0219. Giải tích trên lưới (θ,α): sai số HA→Ord2 trung vị 0.026, lớn nhất 0.128.
- Khoảng cách tới Uniform (RMS trung vị) 0.047 cho cả hai.
## Phần C — control dương tổng hợp (10 bộ mỗi họ)
- C1 (nhãn HA-shaped): HA − Ord2 = −0.54 điểm, p một phía 0.997: không đạt. C2 (nhãn Ord2-shaped): Ord2 − HA = −0.12, p 0.990: không đạt. Audit **không được chứng minh là đủ nhạy** (quy tắc đặt trước: hạ diễn giải Phần B).
- Độ chính xác: HA-true: HA 0.913, Ord2 0.918 (trần Bayes ≈ 0.967); Ord2-true: 0.952 / 0.951. Cả hai mô hình không khôi phục mốc thật (RMS trung vị tới mốc thật: HA 0.173, Ord2 0.132 trên bộ HA-true).
- Điểm yếu của control: mốc Ord2-shaped chỉ cách họ HA 0.025, nên C2 vốn khó phân biệt; mốc HA-shaped cách họ Ord2 0.054.
## Đọc kết quả (theo nguyên tắc đặt trước)
B đạt nhưng A cho thấy hai họ gần nhau ở thang mốc học được và C cho thấy audit chưa chứng minh được độ nhạy; vì vậy "HA ≈ Ord2 trong ±0.5 điểm" đúng trên các tập này nhưng không chứng tỏ đại số vô dụng, chỉ rằng thiết kế này không tách được nó khỏi đối chứng có thứ tự. Không chỉnh bộ sinh dữ liệu sau khi thấy kết quả (sẽ là thí nghiệm mới).
