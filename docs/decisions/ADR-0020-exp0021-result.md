# ADR-0020 — Kết quả EXP-0021 (quét κ rộng, đã đóng băng)
- Ngày: 2026-12-27. Thiết kế: ADR-0019. Nguồn số: experiments/EXP-0021_b2_kappa_wide/summary/experiment_summary.json (freeze-exp, 542 file).
- Kiểm tra tái lập: pendigits κ=0.7 trùng EXP-0020 tuyệt đối (sai lệch 0.0).
- N (ha_gauss không kém ha, biên 1.5 điểm): đạt ở cả κ=0.7, 1.0, 1.5 (p Holm 0.041, 0.006, 0.006; chênh −0.46, +0.97, +1.78 điểm).
- S (ha_gauss hơn ord2_gauss): đạt ở κ=0.7 (0.039) và 1.0 (0.041), không đạt ở 1.5 (0.193); chênh +1.16, +0.94, +0.35 điểm.
- Đọc theo nguyên tắc đặt trước: N đạt ⇒ thất bại của EXP-0019 do σ hẹp, ghi như hạn chế đã giải quyết chứ không như thắng lợi của Gaussian. S đạt một phần: ưu thế cấu trúc HA nhỏ, p Holm sát 0.05, biến mất ở κ rộng nhất. Không chọn κ tốt nhất.
- Cẩn trọng: N là không-kém, không phải ưu thế; so với ha và gauss tự do ở κ=1.5 chỉ là mô tả; chưa bão hoà ở κ=1.5; mức tăng tập trung ở segment, pendigits, satimage; S dùng quy ước p của EXP-0019; hậu kiểm sau khi thấy EXP-0019/0020.
- Tác động lên bài 1: tóm tắt, §4.2 (đoạn EXP-0021), G4, hạn chế, kết luận, C5 đã sửa. Kết luận về Q2 (HA không hơn Ord2 ở EXP-0006..0015, tam giác) không đổi.
