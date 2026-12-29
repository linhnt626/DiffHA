# ADR-0030 — Kết quả EXP-0028 (hậu kiểm; sàn phát hiện và đối chứng âm)
- Ngày: 2026-12-28. Thiết kế đóng băng ở ADR-0029. Đóng băng EXP-0028 (722 tệp). Số liệu: experiments/EXP-0028_b2_mde_floor/summary/experiment_summary.json.
- Chân lý Ord2: Ord2 hơn HA 0.27 điểm (CI 0.19-0.36, p 0.002 một phía, HA hơn ở 1/10 tập). d=0.005: Ord2 hơn 0.26; d=0.01: Ord2 hơn 0.14. Chân lý cách đều: HA +0.10 [-0.03, +0.22], p Holm 0.33.
- Không dương giả (g0, g3). Không phát hiện HA>Ord2 ở 0.005 và 0.01 RMS; ngưỡng phát hiện nằm trong (0.01, 0.02] RMS.
- Cận oracle (khối lượng nhãn bất khớp tối thiểu) tăng trơn 0.07 -> 0.28 từ 0.02 tới 0.08 RMS, không giải thích bước nhảy 0.06 -> 0.08; bước nhảy do Ord2 sụp (0.969 -> 0.874) trong khi HA giữ 0.97. Nguyên nhân chưa cô lập.
- Hệ quả: tóm tắt/mục 4 cập nhật; mức "MDE = 0.02" của EXP-0026 đổi thành cận trên, ngưỡng trong (0.01, 0.02].
- Hạn chế: chân lý nội suy không thuộc họ HA đúng; exp.yaml chưa ghi code.commit.
- Bổ sung sau phản biện vòng 2 (reviews/round-6): scripts/exp0028_rms_to_ha.py -> results/exp0028_rms_to_ha.json (mô tả, hậu kiểm). RMS tới HA/Ord2: g0 0.019/0.000; g1 0.014/0.005; g2 0.009/0.010; g3 0.014/0.026. Chân lý g3 (tâm bin cách đều) không thuộc họ HA; gần HA hơn Ord2 mà HA vẫn không phát hiện -> khả năng phát hiện không chỉ do khoảng cách RMS; ngưỡng (0.01,0.02] bỏ, chỉ giữ "mức nhỏ nhất đã phát hiện = 0.02 RMS trong họ EXP-0026".
