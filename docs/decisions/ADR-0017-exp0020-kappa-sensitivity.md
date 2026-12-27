# ADR-0017 — EXP-0020: độ nhạy κ của Gaussian khóa tâm (khám phá)
- Trạng thái: accepted (user yêu cầu chạy 2026-12-27); thiết kế dưới đây đóng băng trước khi chạy.
- Bối cảnh: EXP-0019 cố định κ=0.5 (ADR-0015) và ghi hạn chế "σ bám khoảng cách có thể quá hẹp". Thiết kế EXP-0019 đã đặt trước một phân tích độ nhạy κ ∈ {0.3, 0.7} chỉ trên pendigits, loại khám phá.
- Thiết kế: `ha_gauss` và `ord2_gauss`, κ ∈ {0.3, 0.7}, tập b2_pendigits, cùng 5 fold × 3 seed, cùng lưới (lr × số luật), cùng nhiễu như EXP-0019; `--no-refs`. Mã: `scripts/run_branch2.py --kappa K --tag kXX`, `scripts/run_exp0020.sh`. Mặc định κ=0.5 không đổi nên EXP-0006..0019 vẫn tái lập.
- So sánh: mô tả (trung bình ± độ lệch chuẩn qua 15 lần chạy) cùng κ=0.5 (EXP-0019) và `ha`, `ord2`, `gauss` (EXP-0014), chỉ số chính accuracy ở nhiễu σ=0.1 và sạch. Không có kiểm định giả thuyết, không Holm, không quyết định Go/Kill: một tập, hai giá trị κ.
- Diễn giải trước (đặt trước để không điều chỉnh sau): nếu κ=0.7 (rộng hơn) cải thiện rõ nhiễu của `ha_gauss`, thì kết luận "Gaussian khóa tâm không giúp" của EXP-0019 chỉ đúng cho κ=0.5 và phải ghi như một hạn chế trong bài; nếu không cải thiện ở cả hai κ, kết luận được củng cố nhưng vẫn chỉ trên một tập.
- Hạn chế: một tập, hai giá trị κ, không chọn κ trên validation. Kết quả không được dùng để chọn κ "tốt nhất" rồi báo như phát hiện.
