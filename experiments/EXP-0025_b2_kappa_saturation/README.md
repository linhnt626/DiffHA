# EXP-0025 — quét κ đến bão hoà (ADR-0027, hậu kiểm)
ha_gauss và ord2_gauss, κ ∈ {2.0, 2.5, 3.0}, 10 tập OpenML, scaler quantile, giao thức EXP-0021 (nối κ = 0.7, 1.0, 1.5).
Kết quả: accuracy nhiễu σ=0.1 của ha_gauss: 83.77, 85.21, 86.02, 86.39, 86.67, 86.74 ở κ = 0.7…3.0. Chênh 3.0 − 2.0 = +0.35 điểm (> 0.3) và còn tăng ⇒ chưa bão hoà. Accuracy sạch phẳng (~91.8). κ* theo validation = 3.0 (biên lưới).
Tại κ*: ha_gauss − gauss tự do = +1.65 [0.81, 2.70] điểm, p Holm 0.004; ha_gauss − ord2_gauss = 0.00 [−0.29, 0.30], p Holm 0.85.
Diễn giải: Gaussian rộng khoá thứ tự giúp độ bền nhiễu, nhưng không phân biệt được HA với Ord2. Không gọi là phương pháp mới.
Giới hạn: lưới dừng ở 3.0; đỉnh chưa thấy. Số liệu: summary/experiment_summary.json.
