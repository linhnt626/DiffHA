# ADR-0022 — Kết quả EXP-0022 (tương đương, độ xa khởi tạo, control dương; đã đóng băng)
- Ngày: 2026-12-27. Thiết kế: ADR-0021 (δ = 0.5 do user xác nhận). Nguồn: experiments/EXP-0022_b2_equivalence_sensitivity/summary/experiment_summary.json (freeze-exp, 542 file). Kiểm tất định: s0_f0 wdbc trùng tuyệt đối EXP-0006.
- B1 sạch: chênh −0.02 điểm, CI95 [−0.15, +0.09], p Holm 0.004 (đạt). B2 nhiễu 0.1: +0.17 [−0.03, +0.38], p Holm 0.029 (đạt). Một tập (page_blocks +0.75) vượt biên 0.5; TOST dùng Wilcoxon hạng nên không loại điều đó.
- A: dịch chuyển mốc trung vị 0.062 (> 0.03: lớp có học); Ord2 xấp xỉ mốc HA học được RMS trung vị 0.0183 (< 0.02: theo quy tắc đặt trước, null một phần do thiết kế).
- C: C1 −0.54 điểm (p 0.997), C2 −0.12 (p 0.990): không đạt; audit không được chứng minh là đủ nhạy. Hai mô hình đều không khôi phục mốc thật (RMS 0.13–0.17). Điểm yếu của control: mốc Ord2-shaped chỉ cách họ HA 0.025.
- Đọc: "HA ≈ Ord2 trong ±0.5 điểm" được hỗ trợ trên 10 tập, nhưng không chứng tỏ đại số vô dụng; thiết kế này không tách được nó khỏi đối chứng có thứ tự. Quy tắc đặt trước: hạ diễn giải Phần B. Không chỉnh bộ sinh dữ liệu sau khi thấy kết quả; control mới = thí nghiệm mới với ADR mới.
- Tác động lên bài 1: tóm tắt, §4 (đoạn EXP-0022), §5 (giả thuyết cơ chế), hạn chế, kết luận, CLAIMS C7.
