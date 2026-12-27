# Sổ đăng ký thí nghiệm

_Tự sinh bởi `arc_project.py` từ các `exp.yaml` — đừng sửa tay; sửa `conclusion` trong `exp.yaml`._

| ID | Slug | Giả thuyết | Trạng thái | Kết luận |
|---|---|---|---|---|
| EXP-0001 | ha_layer_unit | H1.1 | finished | Đạt: cận eps^3 đúng trên lưới 201x201 với 5 giá trị eps (float64), 76/76 test pass, HA 0% đảo thứ tự trên 10 tập (Gaussian tự do 46,8%). Chứng minh giấy: docs/proofs/eps_cubed_bound.md. |
| EXP-0002 | feature_cache | H1.2 | planned |  |
| EXP-0003 | m1_gate_cub_val | H1.2 | finished | PIVOT theo luat dong bang: P2 truot (0.322 vs 0.617), P3 va S1 truot; P1 dat danh nghia, xem README |
| EXP-0004 | diag_linear_head | H1.2 | finished | Kham pha: diffha_l 0.549 vs soft 0.617; dau luat la phan lon cua khoang cach, khong phai toan bo |
| EXP-0005 | diag_controls_linear | H1.2 | finished | Kham pha: ub_l 0.544, ord2_l 0.551, diffha_l 0.549 (khong khac); HA khong hon Ord2; khoang cach voi Soft la do roi rac hoa |
| EXP-0006 | b2_wdbc | H2.1 | finished | Xem ADR-0010: tong hop 10 tap, Q1 dat, Q2 va Q3 truot, M2 = Kill |
| EXP-0007 | b2_diabetes | H2.1 | finished | Xem ADR-0010: tong hop 10 tap, Q1 dat, Q2 va Q3 truot, M2 = Kill |
| EXP-0008 | b2_segment | H2.1 | finished | Xem ADR-0010: tong hop 10 tap, Q1 dat, Q2 va Q3 truot, M2 = Kill |
| EXP-0009 | b2_page_blocks | H2.1 | finished | Xem ADR-0010: tong hop 10 tap, Q1 dat, Q2 va Q3 truot, M2 = Kill |
| EXP-0010 | b2_waveform_5000 | H2.1 | finished | Xem ADR-0010: tong hop 10 tap, Q1 dat, Q2 va Q3 truot, M2 = Kill |
| EXP-0011 | b2_spambase | H2.1 | finished | Xem ADR-0010: tong hop 10 tap, Q1 dat, Q2 va Q3 truot, M2 = Kill |
| EXP-0012 | b2_wall_robot_navigation | H2.1 | finished | Xem ADR-0010: tong hop 10 tap, Q1 dat, Q2 va Q3 truot, M2 = Kill |
| EXP-0013 | b2_satimage | H2.1 | finished | Xem ADR-0010: tong hop 10 tap, Q1 dat, Q2 va Q3 truot, M2 = Kill |
| EXP-0014 | b2_pendigits | H2.1 | finished | Xem ADR-0010: tong hop 10 tap, Q1 dat, Q2 va Q3 truot, M2 = Kill |
| EXP-0015 | b2_magictelescope | H2.1 | finished | Xem ADR-0010: tong hop 10 tap, Q1 dat, Q2 va Q3 truot, M2 = Kill |
| EXP-0016 | b3_uci_har | H3.1 | finished | Xem ADR-0013: M3 = Kill (G1, G2 truot; F entropy cua HA khong them thong tin loi, khong thu nho tap) |
| EXP-0017 | b3_uci_har_alt | H3.1 | finished | Mo ta: alpha 0.1 K=9 tap 4.66 (LAC) so 5.30 (norm_HA), do phu 0.999 (HCP bao thu); alpha 0.2 khong khac LAC. Xem ADR-0013. |
| EXP-0018 | b3_mice_protein | H3.1 | finished | Xem ADR-0013: M3 = Kill (G1, G2 truot; F entropy cua HA khong them thong tin loi, khong thu nho tap) |
| EXP-0019 | b2_ha_gaussian | H2.2 | finished | R1, R2, R3 không đạt (p Holm 1.0, 0.111, 1.0). ha_gauss kém ha 2.6 điểm dưới nhiễu và kém gauss 3.5 điểm; hình dạng tam giác không phải nguyên nhân. HA hơn Ord2 dưới nhiễu +0.9 điểm (p thô 0.019) nhưng không qua Holm. Xem README. |
| EXP-0020 | b2_kappa_sensitivity | H2.2 | finished | Trên pendigits ha_gauss tăng đơn điệu theo κ: noisy 0.1 = 0.678 (κ=0.3), 0.800 (0.5), 0.859 (0.7); ha tam giác 0.846, gauss tự do 0.904. κ=0.5 của EXP-0019 hẹp; ở κ=0.7 ha_gauss ngang/nhỉnh ha nhưng vẫn kém gauss tự do 4.5 điểm; chưa bão hòa ở 0.7. Một tập, khám phá. Xem README và ADR-0018. |
| EXP-0021 | b2_kappa_wide | H2.2 | finished | κ rộng làm ha_gauss không kém ha tam giác ở cả 3 κ (N: p Holm 0.041/0.006/0.006); ha_gauss hơn ord2_gauss ở κ=0.7, 1.0 (p Holm 0.039, 0.041) nhưng không ở κ=1.5 (0.193); chênh ≤1.2 điểm. Kết luận EXP-0019 do σ hẹp. Xem README, ADR-0020. |
| EXP-0022 | b2_equivalence_sensitivity | H2.2 | finished | TOST ±0.5 điểm: HA≈Ord2 trên 10 tập (sạch p Holm 0.004; nhiễu 0.029). Mốc học dịch chuyển trung vị 0.062; Ord2 xấp xỉ mốc HA RMS 0.018 (<0.02, null một phần do thiết kế). Control dương tổng hợp trượt (C1 p 0.997, C2 0.990): audit không chứng minh được độ nhạy. Xem README, ADR-0022. |
| EXP-0023 | positive_control_v2 | H2.2 | finished | V đạt cả hai họ (0.975, 0.976 >= 0.9667). C1: HA hơn Ord2 +8.70 điểm [7.69, 9.56], p Holm 0.002. C2: Ord2 hơn HA +1.77 điểm [1.47, 2.12], p Holm 0.002. Audit nhạy với chênh >= 1.8 điểm trong thế giới tổng hợp D=8, N=4000. |
