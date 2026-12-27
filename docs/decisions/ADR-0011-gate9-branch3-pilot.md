# ADR-0011 — Duyệt gate 9 Nhánh 3 và kết quả thí điểm D4

- Ngày: 2026-12-26. Người quyết: chủ dự án (user). Trạng thái: accepted (duyệt D1-D4); **đóng băng chưa làm**, chờ ba điểm ở cuối.
- Duyệt: docs/design/stage9_branch3.md với dữ liệu UCI HAR + Mice Protein (công khai, CC BY 4.0), F = độ rộng đoạn SQM (D2), Go = G1 VÀ G2 (D3), thí điểm trước khi đóng băng (D4).
- Phương pháp thí điểm: scripts/pilot_branch3.py, 3 lần chia chủ thể mỗi tập, tối đa 60 epoch, 2 cấu hình. **Không tính AUROC lỗi/kích thước tập của F trên dữ liệu thật** (G1/G2 chưa bị nhìn trước); chỉ kiểm tính đúng đắn của giao thức. Số liệu: experiments/pilot_branch3/{har,mice}.json (chưa freeze, khám phá). Mã mới: src/diffha/conformal.py, FuzzyNet.fuzziness, tests/test_conformal.py (6 test qua).

## Kết quả
| Kiểm tra | UCI HAR (30 chủ thể; chia 10/4/8/8) | Mice (73 chuột; chia 27/8/16/22) |
|---|---|---|
| Accuracy chủ thể lạ, HA / Ord2 / Gaussian | 0.86-0.87 / 0.86-0.87 / 0.84-0.90 | 0.37-0.53 / 0.36-0.47 / 0.37-0.49 (logreg 0.54-0.64) |
| Tỉ lệ lỗi | 13-14% | 47-63% |
| Coverage LAC-HCP trung bình 3 lần chia (kiểm mã) | alpha 0.2: 0.878 (đạt); alpha 0.1 không làm được vì K=8 < 9 | alpha 0.1: 0.909, alpha 0.2: 0.838 (đạt); mỗi lần chia dao động 0.69-0.96 |
| Kích thước tập LAC | ≈ 1.0 | 3.4-4.9 trên 8 lớp |
| Độ phân tán F_HA(width): CV | 0.158 | **0.012 (gần hằng)** |
| CV F_Ord2(width) / entropy HA / entropy Ord2 | 0.233 / 0.559 / 0.540 | 0.054 / 0.233 / 0.270 |
| Tương quan F_HA(width) với F_Ord2(width) | 0.79 | 0.23 |
| Sàn của "gain AUROC" khi hoán vị F (20 lần x 3 chia) | 0.0000 ± 0.0001 | 0.0000 ± 0.0001 |
| Gain khi gài F = lỗi + nhiễu | 0.04-0.09 | 0.08-0.63 |
Unit test HCP: coverage mô phỏng ≥ 1-alpha - 0.02 ở (alpha 0.2, K=12) và (0.1, K=20); T = ∞ khi K < 9 ở alpha 0.1.

## Phát hiện cần quyết trước khi đóng băng
1. **F_HA(width) gần hằng trên Mice (CV 0.012)**: các mốc SQM học được gần như đều nhau, nên "độ rộng đoạn" của HA không mang thông tin; G1 với F này kiểm trên nhiễu. Entropy độ thuộc có phân tán tốt hơn. Đề xuất: giữ width làm F phụ, đặt **F chính = entropy độ thuộc của chính phân hoạch (HA, Ord2 cùng công thức)**; đây là đổi D2 nên cần user duyệt.
2. **Chia chủ thể**: Mice cần chia phân tầng theo lớp (nhãn hằng theo chuột); chia ngẫu nhiên không phân tầng cho accuracy 0.25-0.78 vì thiếu lớp ở train. HAR 30 chủ thể: chia 10/4/8/8 chỉ cho alpha 0.2; muốn alpha 0.1 cần cal ≥ 9, tức train còn khoảng 9+3. Đề xuất: HAR chỉ báo alpha 0.2 (và 0.1 với chia 9/3/9/9 như phân tích phụ), Mice báo alpha 0.1/0.2.
3. **Công suất**: HAR có 8 chủ thể test, Mice 22; coverage mỗi lần chia dao động lớn, nên bắt buộc ≥ 20 lần chia và kết luận chỉ ở mức tổng thể. Accuracy Mice thấp (đa số bị lỗi) nên tập dự đoán lớn; G2 trên Mice phản ánh chủ yếu độ khó của nhiệm vụ.
- Giới hạn của thí điểm: 3 lần chia, huấn luyện ngắn (60 epoch), chưa tinh chỉnh; accuracy Mice của mạng mờ thấp hơn logreg nên cần huấn luyện đầy đủ trước khi so.
