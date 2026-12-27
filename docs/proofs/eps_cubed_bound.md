# Mệnh đề 1 — Cận khoảng cách ε³ giữa các mốc SQM

**Thiết lập.** Gia tử tuyến tính đối xứng, H⁻ = {Little}, H⁺ = {Very}, độ sâu k = 1. Đặt θ = fm(c⁻), ρ = 1 − θ = fm(c⁺), α = μ(Little), β = 1 − α = μ(Very). Bảy mốc SQM (`src/diffha/algebra.py::sqm_positions`):

v₀ = θβ², v₁ = θβ, v₂ = θ(β + α²), v₃ = θ, v₄ = θ + ραβ, v₅ = θ + ρα, v₆ = 1 − ρβ².

**Mệnh đề.** Nếu θ, α ∈ [ε, 1−ε] với 0 < ε ≤ 1/2 thì 0 < v₀ < … < v₆ < 1 và mọi khoảng cách kề nhau, kể cả v₀ − 0 và 1 − v₆, đều ≥ ε³. Cận đạt dấu bằng.

**Chứng minh.** Tính trực tiếp các hiệu (dùng α + β = 1):

| Khoảng | Giá trị |
|---|---|
| v₀ − 0 | θβ² |
| v₁ − v₀ | θβ − θβ² = θαβ |
| v₂ − v₁ | θα² |
| v₃ − v₂ | θ(1 − β − α²) = θ(α − α²) = θαβ |
| v₄ − v₃ | ραβ |
| v₅ − v₄ | ρα(1 − β) = ρα² |
| v₆ − v₅ | ρ(1 − β² − α) = ρ(β − β²) = ραβ |
| 1 − v₆ | ρβ² |

Mỗi khoảng là tích của ba thừa số, mỗi thừa số thuộc {θ, ρ} × {α, β} × {α, β}, tức đều thuộc [ε, 1−ε] (vì θ, α ∈ [ε, 1−ε] kéo theo ρ, β ∈ [ε, 1−ε]). Do đó mỗi tích ≥ ε³ > 0. Dấu bằng đạt tại θ = ε, α = ε ở khoảng v₂ − v₁ = θα². ∎

**Hệ quả.** Mốc không thể đảo thứ tự hay trùng nhau với mọi giá trị tham số trong miền; phân hoạch Ruspini tam giác trên các mốc này luôn có hai láng giềng khác nhau. Trong triển khai, θ và α được ép vào [ε, 1−ε] bằng ε + (1 − 2ε)·sigmoid(u) (`HAPositions.theta_alpha`).

**Kiểm chứng số** (EXP-0001): lưới 201×201, ε ∈ {0.01, 0.02, 0.05, 0.1, 0.2}, float64: min_gap/ε³ = 1.0000 ở cả năm giá trị, mốc tăng ngặt ở mọi điểm. Test `tests/test_algebra.py::test_no_order_crossing_and_eps_cubed_gap`, `test_saturated_parameters_stay_ordered_in_float32`.

**Giới hạn.** Chứng minh cho số thực. Ở float32 với ε nhỏ (≤ 1e-3) ε³ ≈ 1e-9 gần độ chính xác máy; dùng ε = 0.05 trong thí nghiệm (ε³ = 1.25e-4).
