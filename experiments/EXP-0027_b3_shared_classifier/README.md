# EXP-0027 — Nhánh 3 trên bộ phân lớp chung (ADR-0027, hậu kiểm)
UCI HAR (α=0.2) và Mice Protein (α∈{0.1,0.2}), 20 split mỗi tập, bootstrap hai cấp. Mỗi bộ phân lớp (HA, Ord2) dùng chung cho mọi F: entropy phân hoạch HA/Ord2, độ rộng đoạn HA/Ord2, entropy dự đoán.
Kết quả: G1' trượt (không CI nào nằm hẳn trên 0, kể cả F_HA − F_Ord2: HAR −0.002 [−0.005, 0.002], Mice −0.008 [−0.022, 0.006]). G2' trượt: chuẩn hoá bằng F_HA không nhỏ hơn LAC; trên Mice làm tập lớn hơn 1.0–1.4 lớp (CI > 0).
Độ rộng đoạn thay entropy: tập nhỏ hơn entropy khoảng 0.85–1.18 lớp trên Mice (CI loại 0, cả hai bộ phân lớp và cả hai α), gần LAC (+0.03 đến +0.25, CI chứa 0). Ủng hộ giải thích dao động của entropy phân hoạch, không cho thấy F hữu ích hơn LAC.
Giới hạn: một họ độ mờ, hai tập; kết luận không mở rộng ra ngoài HAR và Mice. Số liệu: summary/experiment_summary.json.
