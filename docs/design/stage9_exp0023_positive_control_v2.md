# Stage 9 — EXP-0023: control dương v2 (chân lý xa họ kia, kiểm tra hợp lệ trước khi đọc kết quả) — đặt trước
- Trạng thái: **CHỜ DUYỆT gate 9.** Soạn 2026-12-27. Mục 1–2 sẽ bị đóng băng (sha256 ghi vào ADR) khi user duyệt.
- Động cơ: phản biện round 2 (F2): control dương của EXP-0022 trượt nên độ nhạy của audit chưa được chứng minh; chân lý Ord2-shaped chỉ cách họ HA 0.025 và mô hình đúng họ (0.913) còn xa trần Bayes (0.967), nên kết quả đó là "không có thông tin" chứ chưa phải "audit mù".
- Phạm vi: chỉ thay control dương. Không đổi dữ liệu thật, không đổi kết luận EXP-0022 (giữ nguyên như đã đóng băng); kết quả EXP-0023 bổ sung câu hỏi "audit có phát hiện được hiệu ứng cỡ X điểm không".

## 0. Pilot thiết kế (dữ liệu phát triển, KHÔNG phải bằng chứng)
`scripts/pilot_exp0023.py`, seed sinh dữ liệu 900, 1 seed × 5 fold, chỉ ha và ord2, nhiễu nhãn 2%. Chân lý HA (θ=0.5, α=0.8), chân lý Ord2 (a=0, độ dốc 1.15). Trần Bayes ≈ 0.987.
| Chân lý | D | N | HA | Ord2 | HA − Ord2 (điểm) |
|---|---|---|---|---|---|
| HA | 1 | 16000 | 0.985 | 0.983 | +0.21 |
| HA | 2 | 4000 | 0.979 | 0.953 | +2.58 |
| HA | 8 | 4000 | 0.983 | 0.880 | +10.30 |
| HA | 8 | 16000 | 0.982 | 0.958 | +2.42 |
| Ord2 | 1 | 16000 | 0.983 | 0.985 | −0.24 |
| Ord2 | 2 | 4000 | 0.967 | 0.982 | −1.48 |
| Ord2 | 8 | 4000 | 0.966 | 0.982 | −1.55 |
| Ord2 | 8 | 16000 | 0.977 | 0.983 | −0.59 |
(các dòng D=1 N=4000, D=2 N=16000 có ở thư mục pilot, cùng xu hướng.) Mô hình đúng họ đạt 0.982–0.986, sát trần; mô hình sai họ thua rõ nhất ở D=8, N=4000, cùng cỡ với control cũ. Phân tích biểu diễn (không huấn luyện): trên lưới, họ Ord2 chỉ khớp tối đa ~73% vùng nhãn của chân lý HA, họ HA khớp ~63% của chân lý Ord2 (control cũ: ~83% và ~92%). Chân lý được chọn SAU pilot này; vì vậy lô xác nhận dùng seed sinh dữ liệu khác hẳn (2000+).

## 1. Thiết kế
- **Sinh dữ liệu** (`scripts/synth_b2_v2.py`): D=8 đặc trưng chuẩn, chỉ đặc trưng 1 mang tín hiệu; s = Φ(x1); nhãn = bảng [0,1,2,1,0,2,1] theo mốc gần nhất trong 7 mốc chân lý; nhiễu nhãn 2%; N=4000. Mỗi họ 10 bộ dữ liệu, seed sinh 2000..2009 (khác pilot).
- **Chân lý:** HA-true θ=0.5, α=0.8; Ord2-true a=0, độ dốc 1.15. Mốc ghi vào exp.yaml.
- **Mô hình:** giao thức Branch 2 nguyên văn (FuzzyNet đầu luật, 5 fold × 3 seed, lưới 4 cấu hình), biến thể ha, ord2 (chính) và uniform (mô tả). Lưu mốc học được (`--save-anchors`).
- **Số lần chạy:** 2 họ × 10 bộ × 15 = 300 run mỗi biến thể.

## 2. Giả thuyết, tiêu chí hợp lệ và quy tắc đọc (đặt trước)
- **V (hợp lệ, kiểm trước):** với mỗi họ, accuracy sạch trung bình của mô hình ĐÚNG họ ≥ trần Bayes − 2 điểm (trần = 1 − 0.02·2/3 = 0.9867 ⇒ ≥ 0.9667). Nếu V trượt ở một họ, control của họ đó "không có thông tin" và không được dùng để nói về độ nhạy.
- **C1 (chân lý HA):** HA hơn Ord2 về accuracy sạch (Wilcoxon một phía trên trung bình theo bộ dữ liệu, n=10), cộng chênh trung bình ≥ 0.5 điểm.
- **C2 (chân lý Ord2):** Ord2 hơn HA, cùng tiêu chí.
- Holm trên C1, C2, α = 0.05. Báo cáo kèm CI bootstrap 95% theo bộ dữ liệu của chênh, RMS mốc học được so với chân lý (mô tả), và HA − Uniform (mô tả).
- **Đọc kết quả:**
  - V đạt và C1, C2 đạt: audit đã được chứng minh nhạy với hiệu ứng cỡ chênh nhỏ nhất quan sát được (ghi con số) trong thế giới HA-shaped hoặc Ord2-shaped với D=8, N=4000. Chỉ nói về cỡ hiệu ứng đó; chênh thật HA−Ord2 (−0.02 điểm) nhỏ hơn nhiều so với cỡ này, nên kết luận "không phát hiện hiệu ứng ≥ cỡ này" mạnh hơn trước nhưng không loại hiệu ứng nhỏ hơn.
  - V đạt, C1 hoặc C2 trượt: audit mù với chiều đó; giữ nguyên câu "độ nhạy hạn chế".
  - V trượt: control không có thông tin; không rút kết luận.
- Không đổi tiêu chí sau khi thấy kết quả.

## 3. Minh bạch
- Chân lý và N, D, nhiễu chọn sau pilot trên seed 900; ghi rõ trong bài. Pilot dùng cùng pipeline, có thể phản ánh thiên lệch chọn cấu hình: lô xác nhận dùng seed khác để giảm rủi ro đó.
- Cỡ hiệu ứng trong thế giới tổng hợp (1.5 đến 10 điểm) không đại diện cho dữ liệu thật; control chỉ chứng minh pipeline phát hiện được khác biệt khi nó tồn tại, không chứng minh khác biệt đó tồn tại trong thực tế.
- Vẫn là nội bộ, tự ghi hash; chạy khi cây git chưa sạch sẽ sinh cảnh báo `validate` như các EXP trước.

## 4. Chi phí
Khoảng 300 run × 2 biến thể chính + uniform, 40 lõi CPU local: ước 30–60 phút (pilot 12 cấu hình × 5 run mất ~1 giờ với 5 job).

## 5. Việc làm nếu duyệt
1. `new-exp` EXP-0023, ADR gate 9 (hash mục 1–2).
2. `scripts/synth_b2_v2.py`, `scripts/run_exp0023.sh`, `scripts/analyze_exp0023.py` (dùng lại logic của EXP-0022).
3. Chạy, kiểm V, phân tích, `freeze-exp`, ADR kết quả.
4. Cập nhật bài: đoạn EXP-0022 (control v2), tóm tắt, hạn chế, CLAIMS (C7 hoặc C8), bảng phân loại thành 22 thí nghiệm.

## Quyết định cần user
- D1: chấp nhận chân lý HA (0.5, 0.8) và Ord2 (a=0, dốc 1.15), D=8, N=4000, nhiễu 2% (chọn sau pilot).
- D2: ngưỡng hợp lệ V (≤ 2 điểm dưới trần) và cỡ hiệu ứng tối thiểu 0.5 điểm.
- D3: có đưa uniform vào làm biến thể mô tả hay không (đề xuất: có).
