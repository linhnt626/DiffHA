# EXP-0020 — độ nhạy κ của Gaussian khóa tâm, pendigits (khám phá)
Thiết kế: ADR-0017 (đóng băng trước khi chạy). `ha_gauss` và `ord2_gauss`, κ ∈ {0.3, 0.7}, 5 fold × 3 seed, cùng lưới và nhiễu với EXP-0019 (κ=0.5). Không kiểm định, không Holm, không Go/Kill. Số liệu: `summary/experiment_summary.json` (trung bình ± độ lệch chuẩn qua 15 lần chạy).

| Mô hình | κ | Acc. sạch | Acc. nhiễu σ=0.1 |
|---|---|---|---|
| ha_gauss | 0.3 | 0.936 | 0.678 |
| ha_gauss | 0.5 (EXP-0019) | 0.976 | 0.800 |
| ha_gauss | 0.7 | 0.984 | 0.859 |
| ord2_gauss | 0.3 / 0.5 / 0.7 | 0.921 / 0.976 / 0.983 | 0.656 / 0.782 / 0.845 |
| ha tam giác (EXP-0014) | — | 0.979 | 0.846 |
| ord2 tam giác (EXP-0014) | — | 0.979 | 0.844 |
| gauss tự do (EXP-0014) | — | 0.986 | 0.904 |

Đọc kết quả:
- Độ chính xác dưới nhiễu của `ha_gauss` **tăng đều theo κ** (0.678 → 0.800 → 0.859) và chưa bão hòa ở 0.7. Kết luận "Gaussian khóa tâm không giúp" của EXP-0019 chỉ đúng với κ=0.5 (σ hẹp). Đúng như diễn giải đã đặt trước ở ADR-0017: phải ghi như hạn chế.
- Ở κ=0.7, `ha_gauss` ngang/nhỉnh `ha` tam giác (nhiễu +1.3 điểm, sạch +0.5 điểm) nhưng vẫn **kém gauss tự do 4.5 điểm**: một phần khoảng cách còn lại nằm ở độ rộng/tâm tự do, không chỉ hình dạng.
- `ha_gauss` hơn `ord2_gauss` ở cả ba κ (nhiễu +2.2, +1.8, +1.4 điểm) cùng hướng với EXP-0019; không kiểm định.
- Không có đảo thứ tự ở mọi κ.
Hạn chế: một tập; κ chưa tối ưu và không chọn trên validation; xu hướng tăng ở 0.7 gợi ý κ lớn hơn chưa được thử (cần EXP mới với ADR mới, không phải sửa EXP này). Không dùng kết quả này để chọn "κ tốt nhất" rồi báo như phát hiện.
