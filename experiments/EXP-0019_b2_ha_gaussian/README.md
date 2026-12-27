# EXP-0019 — Gaussian khoá tâm HA (ablation khép kín Nhánh 2; 2026-12-27)

Thiết kế: docs/design/stage9_exp0019_ha_gaussian.md (mục 1-2 đóng băng, ADR-0015). Số liệu: `summary/experiment_summary.json`. Chạy: `scripts/run_exp0019.sh`, phân tích: `scripts/analyze_exp0019.py`. `ha`, `ord2`, `gauss` lấy từ EXP-0006..0015, ghép cặp theo (tập, seed, fold); đã kiểm n_test khớp và tái lập đúng một lần chạy của `ha`.
Đây là hậu kiểm: thiết kế sau khi đã thấy kết quả M2.

| Giả thuyết | Kết quả | p thô | p Holm | Đạt |
|---|---|---|---|---|
| R1 ha_gauss hơn ha (nhiễu 0.1) | −2.64 điểm | 0.997 | 1.000 | không |
| R2 ha_gauss hơn ord2_gauss (min của nhiễu/sạch, p = 2·min) | nhiễu +0.91 điểm (p 0.019); sạch +0.09 điểm (p 0.19) | 0.037 | 0.111 | không |
| R3 ha_gauss không kém gauss quá 1.5 điểm (nhiễu 0.1) | −3.48 điểm | 0.920 | 1.000 | không |
| Bảo vệ: sạch ha_gauss − ha ≥ −1.5 điểm | −0.34 điểm | 0.002 (không kém) | — | đạt |

Trung bình qua 10 tập (sạch / nhiễu 0.1): ha 0.9160 / 0.8424; ha_gauss 0.9126 / 0.8160; ord2_gauss 0.9117 / 0.8069; gauss 0.9180 / 0.8508. Đảo thứ tự: 0% ở cả hai biến thể mới. Độ ổn định luật mạnh nhất dưới nhiễu: ha_gauss 0.341, ord2_gauss 0.308 (ha 0.518).

## Đọc kết quả
- Gaussian khoá tâm **không** cứu HA dưới nhiễu: nó tệ hơn tam giác 2.6 điểm, và pendigits không đóng được khoảng cách (ha_gauss 0.800 so với gauss 0.904; ha 0.846). Giả thuyết "thua Gaussian tự do dưới nhiễu là do hình dạng tam giác" bị bác bỏ ở dạng này. Lợi thế của Gaussian tự do nhiều khả năng đến từ độ rộng và tâm tự do (14 tham số), không từ dạng hàm.
- R2: HA vẫn nhỉnh hơn Ord2 dưới nhiễu (+0.9 điểm, p thô 0.019) nhưng không qua Holm (0.111). Hướng nhất quán với Q2 của EXP-0006..0015 (0.19 điểm, p 0.065) và vẫn không đạt ngưỡng. Không coi là bằng chứng cho lợi ích của HA; báo cáo như dấu hiệu yếu cần dữ liệu nhiều hơn.
- Không có quyết định Go/Kill; kết luận M1-M3 không đổi.

## Hạn chế
κ = 0.5 cố định, không dò (phân tích độ nhạy κ trên pendigits trong thiết kế chưa chạy; ghi là khám phá nếu làm). σ tied nên hẹp khi hai mốc sát nhau, làm hàm thuộc nhọn và nhạy nhiễu: có thể là nguyên nhân kém hơn tam giác. Hậu kiểm, 10 tập.
