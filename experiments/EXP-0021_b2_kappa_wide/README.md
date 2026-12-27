# EXP-0021 — quét κ rộng cho ha_gauss / ord2_gauss (ADR-0019)
Thiết kế đóng băng: docs/design/stage9_exp0021_kappa_wide.md mục 1–2 (sha256 trong ADR-0019). 10 tập Nhánh 2, κ ∈ {0.7, 1.0, 1.5}, 5 fold × 3 seed, cùng lưới/nhiễu như EXP-0019. Hậu kiểm có đặt trước giả thuyết (thiết kế sau khi thấy EXP-0019/0020).
Kiểm tra tái lập: pendigits κ=0.7 trùng EXP-0020 tuyệt đối (sai lệch tối đa 0.0).
## Kết quả (accuracy nhiễu σ=0.1, trung bình qua 10 tập)
| | κ=0.5 (EXP-0019) | 0.7 | 1.0 | 1.5 |
|---|---|---|---|---|
| ha_gauss | 0.816 | 0.838 | 0.852 | 0.860 |
| ord2_gauss | 0.807 | 0.826 | 0.843 | 0.857 |
Tham chiếu: ha 0.842, ord2 0.841, gauss tự do 0.851. Accuracy sạch ≈ 0.915–0.918 ở mọi biến thể. Đảo thứ tự = 0 ở mọi κ.
## Kiểm định đặt trước (Wilcoxon, 10 tập, Holm trên 6)
- N(κ) ha_gauss không kém ha (biên 1.5 điểm): đạt ở cả ba κ (p Holm 0.041; 0.006; 0.006). Chênh trung bình −0.46, +0.97, +1.78 điểm.
- S(κ) ha_gauss hơn ord2_gauss: đạt ở κ=0.7 (p Holm 0.039) và κ=1.0 (0.041), **không đạt** ở κ=1.5 (0.193). Chênh trung bình +1.16, +0.94, +0.35 điểm.
## Đọc kết quả (theo nguyên tắc đặt trước)
Hình dạng hẹp của Gaussian ở κ=0.5 là nguyên nhân chính khiến EXP-0019 trượt: khi σ rộng, ha_gauss không kém HA tam giác. Lợi thế của HA so với Ord2 dưới nhiễu có mặt ở κ trung bình nhưng nhỏ (≤ 1.2 điểm), p Holm sát ngưỡng và biến mất ở κ=1.5. Accuracy nhiễu của ha_gauss chưa bão hoà ở κ=1.5. Không chọn "κ tốt nhất".
Hạn chế: N là không-kém (biên 1.5), không phải ưu thế; việc ha_gauss ở κ=1.5 nhỉnh hơn ha và gauss tự do về trung bình là mô tả, không có kiểm định đặt trước. Mức tăng tập trung ở vài tập (segment, pendigits, satimage). S dùng quy ước p của EXP-0019 (2·min của p nhiễu và p sạch, mỗi p một phía).
