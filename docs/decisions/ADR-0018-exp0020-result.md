# ADR-0018 — Kết quả EXP-0020 (độ nhạy κ, pendigits)
- Trạng thái: accepted. Nguồn: `experiments/EXP-0020_b2_kappa_sensitivity/summary/experiment_summary.json` (đóng băng), thiết kế ADR-0017.
- Kết quả: noisy σ=0.1 của `ha_gauss` = 0.678 / 0.800 / 0.859 ứng với κ = 0.3 / 0.5 / 0.7 (ha tam giác 0.846; gauss tự do 0.904). Chưa bão hòa ở 0.7.
- Hệ quả:
  1. Kết luận EXP-0019 giới hạn lại: "Gaussian khóa tâm κ=0.5 kém tam giác dưới nhiễu"; không còn được phát biểu là "hình dạng/Gaussian khóa tâm không giúp".
  2. Bản thảo bài 1: sửa tóm tắt, mục EXP-0019, nguyên tắc G4 và hạn chế; mọi số lấy từ summary qua `numbers.tex`.
  3. Không thêm giả thuyết mới từ kết quả này. Nếu muốn khẳng định ha_gauss (κ lớn) ngang tam giác trên nhiều tập thì cần EXP mới với κ đặt trước (ví dụ κ ∈ {0.7, 1.0, 1.5} trên 10 tập, ADR mới), không dùng EXP-0020 làm bằng chứng xác nhận.
- Ràng buộc: EXP-0019 (κ=0.5, đã đóng băng) không sửa; R1–R3 vẫn là kết quả đã đăng ký trước.
- Đính chính: README của EXP-0020 (đã đóng băng, không sửa) ghi khoảng cách tới gauss tự do là "4.5 điểm" tính từ số làm tròn; số chính xác từ summary là 4.4 điểm (bản thảo dùng 4.4 qua `numbers.tex`).
