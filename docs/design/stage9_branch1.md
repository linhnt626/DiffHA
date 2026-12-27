# Stage 9 — Thiết kế thí nghiệm Nhánh 1 (DiffHA-CBM)

Trạng thái: **ĐÃ DUYỆT gate 9** (2026-12-21, D1-D5 như đề xuất; ADR-0004). Mục 2-7 đóng băng; muốn đổi phải ghi ADR mới. Chưa chạy thí nghiệm nào.
Cơ sở: tài liệu gốc mục 2, literature/synthesis.md, literature/cards/. Chưa đọc: CBM-P1TS, Ho 1990/2007, hai chương của Han.

## 0. Năm điểm cần người duyệt quyết
| # | Câu hỏi | Đề xuất |
|---|---|---|
| D1 | Chân lý mức gia tử lấy ở đâu? | Độ chắc chắn theo ảnh của CUB (mục 3) |
| D2 | Luật Go/Pivot ở M1 | Go khi P2 đạt VÀ (P1 hoặc P3 đạt); claim "nhờ HA" cần thêm S1 (mục 7) |
| D3 | Dữ liệu cho cổng M1 | CUB **val** (test để dành cho bảng cuối); Derm7pt là phụ |
| D4 | CIFAR-100 label-free | Đưa ra khỏi phần lõi, chỉ làm sau M1 nếu còn thời gian |
| D5 | Lý thuyết HA | Dùng HA tuyến tính với W là từ trung tính của phân hoạch; KHÔNG claim fm(W) > 0 cho tới khi đọc Ho 2007 |

## 1. Claim được phép
- Được: ngữ nghĩa HA (độ đo mờ, từ có thứ tự) học end-to-end làm tầng khái niệm và dùng để can thiệp.
- Không: luật mờ khả vi trên concept (DCR, FLARE), concept lượng tử (EQ-CBM), sparsemax, ST estimator, metric leakage.

## 2. Dữ liệu
| Bộ | Vai trò | Split | Ghi chú |
|---|---|---|---|
| CUB-200-2011 | chính | test chính thức 5794; train chính thức 5994 chia train/val 80/20 theo lớp, seed cố định | 112 thuộc tính theo cách lọc của Koh 2020: majority theo lớp, giữ thuộc tính có ở >= 10 lớp (theo trí nhớ; tính từ train, kiểm đủ 112 khi cài) |
| Derm7pt | phụ | split chính thức, kiểm trùng bệnh nhân | chưa tải; cỡ 413/203/395 theo trí nhớ |
| Heart, BCW, Diabetes | kiểm code | 5-fold đã tạo | không có nhãn khái niệm, không dùng cho claim |

Backbone: ResNet-50 ImageNet đóng băng, một center crop, cache feature, dùng chung cho mọi phương pháp. Lưu ý phải ghi:
ImageNet có trùng loài chim với CUB; số tuyệt đối thấp hơn Koh 2020 (bản đó fine-tune). Biến thể fine-tune: phụ lục, chạy HPC.

## 3. Nhãn khái niệm và can thiệp
Hai chế độ huấn luyện: **R-bin** (nhãn nhị phân theo lớp, dùng cho P1, P2) và **R-grad** (nhãn theo ảnh từ certainty,
"not visible" che khỏi loss; dùng cho P3). Báo cáo cả hai cho mọi đại lượng; giả thuyết chính chỉ tính ở chế độ đã nêu.

| Chú giải người (present, certainty) | Từ (K=7) | Giá trị cho mô hình số |
|---|---|---|
| vắng, definitely | Very c- | 0.0 |
| vắng, probably | c- | 0.25 |
| guessing | W | 0.5 |
| có, probably | c+ | 0.75 |
| có, definitely | Very c+ | 1.0 |
| not visible | giữ dự đoán | giữ dự đoán |

- **Concept loss theo mô hình:** mô hình theo từ (HA, UB, Ord2) dùng cross-entropy giữa độ thuộc trên 7 từ và từ đích, nên đích
  đi theo mốc đang học; mô hình số dùng BCE với giá trị ở cột 3. R-bin: đích là Very c- hoặc Very c+ (hoặc 0/1).
- K=3: c-, W, c+. K=5: definitely -> Very, probably -> Little, guessing -> W.
- **Can thiệp** theo nhóm thuộc tính, lượng 1/3/5/10/tất cả, chính sách RAND và UCP (Shin 2023). UCP cho mọi mô hình:
  nhóm có trung bình |s - 0.5| nhỏ nhất trước, s là đầu ra trước lượng tử.
- Hai kiểu: **nhị phân** (mọi mô hình) và **theo mức** (mô hình nhận được mức; Hard-CBM không nhận được nên không tham gia).
- **Hạn chế phải nêu:** certainty là độ tự tin của người gán, không phải cường độ. CUB thu certainty theo nhóm, nên "Very c-"
  của một giá trị không được chọn là suy từ câu trả lời cả nhóm. Phân tích độ nhạy: gộp mọi "vắng" thành một mức.

## 4. Mô hình
Lưới 3 tầng khái niệm x 2 đầu phân loại, tách tác dụng của HA khỏi tác dụng của đầu luật:

| Tầng khái niệm \ Đầu | Linear | Rule head sparsemax |
|---|---|---|
| HA-SQM (2 tham số theta, alpha mỗi concept) | DiffHA-L | **DiffHA-CBM** |
| Uniform binning (7 khoảng bằng nhau) | UB-CBM-L | UB-CBM |
| Ord2 | Ord2-L | Ord2 |

- **Ord2** (có thứ tự, không HA, cùng 2 tham số a, b): v_r = sigmoid(a + softplus(b) z_r), z_r = 7 điểm cách đều trong [-3, 3].
- Đầu ra concept g_psi: một lớp linear 2048 -> 112 + sigmoid, giống nhau ở mọi mô hình. s ngoài [v(Very c-), v(Very c+)] nhận từ gần nhất.
- Baseline ngoài lưới: black-box (linear, MLP), Soft-CBM, Hard-CBM, CEM, **Soft-CBM + L_int** (Zarlenga 2026), Gaussian ANFIS-CBM,
  FLARE nếu chạy được mã gốc. Đối chứng: random concepts; luật ngẫu nhiên chỉ học trọng số; bỏ 50% concept.
- K = 7 (Very, Little; k = 1; thêm W), epsilon = 0.05, theta và alpha trong [epsilon, 1 - epsilon]. Hậu quả luật b_l thuộc R^C.
  L_sparse = trung bình (1 - tổng pi_l^2) (định nghĩa của thiết kế này); bỏ L_HA (tài liệu gốc không định nghĩa).
- Huấn luyện joint cho bảng chính; independent, sequential ở bảng phụ.
- **Tinh chỉnh:** 20 cấu hình ngẫu nhiên mỗi mô hình, 1 seed, trên val. lr log-uniform [1e-4, 1e-2]; lambda_c {0.1, 1, 10};
  lambda_ac {0, 0.01, 0.1}; lambda_sp {0, 1e-3, 1e-2}; số luật {50, 200, 400}; tau {0.5, 1}. Tiêu chí chọn: accuracy val cao nhất
  trong các cấu hình có concept accuracy không thấp hơn mức tốt nhất quá 1 điểm. Leakage không dùng để chọn.

## 5. Đại lượng đo
- Accuracy, macro-F1, concept accuracy.
- **Leakage (OIS và NIS, Zarlenga 2023)** đo hai cách: (a) trên đúng biểu diễn mà đầu phân loại nhận; (b) cùng số chiều: mỗi concept
  một số (mô hình theo từ: v(t); Soft: s), thêm Soft lượng tử thành 7 mức. Probe và nhãn cố định. Phần dư so với
  ground-truth concept: excess = M(mô hình) - M(concept thật). So cả với Hard, UB, Ord2 để biết giảm do lượng tử hay do HA.
- **Can thiệp:** diện tích của mức tăng Delta accuracy (sau can thiệp trừ 0 can thiệp) theo số nhóm.
- Độ gọn luật; tỉ lệ đảo thứ tự (bằng 0 theo cấu tạo: chỉ là kiểm code).

## 6. Giả thuyết và thống kê
Ba giả thuyết chính trên CUB, Holm trên 3 p-value:
- **P1 (leakage, R-bin, cách b):** excess của DiffHA-CBM nhỏ hơn Soft-CBM ít nhất 15% ở CẢ OIS và NIS; p = max(p_OIS, p_NIS),
  t ghép cặp trên 5 seed (CI hiệu tuyệt đối phải loại 0).
- **P2 (accuracy, R-bin):** DiffHA-CBM không kém Soft-CBM quá 3 điểm (một phía, alpha 0.05, bootstrap).
- **P3 (can thiệp, R-grad):** (a) theo mức: diện tích Delta của DiffHA-CBM > UB-CBM; (b) nhị phân: > Hard-CBM. p = max(p_a, p_b),
  theo chính sách RAND; UCP báo cáo kèm.
- **S1 (điều kiện cho claim HA):** DiffHA-CBM hơn Ord2 về diện tích Delta theo mức (CI 95% > 0) mà accuracy không kém quá 1 điểm.
  Không đạt thì không được viết rằng cấu trúc HA tạo ra lợi ích.
H1.1 chuyển thành unit test cộng tiêu chí hội tụ.

- 5 seed (kể cả ở cổng, vì feature đã cache). Accuracy/intervention: trung bình qua seed cho mỗi ảnh, bootstrap ghép cặp theo ảnh
  10000 lần (Derm7pt: theo ca); McNemar từng seed báo kèm. Leakage: thống kê theo seed (bootstrap OIS quá tốn: 112 x 112 probe).
- Cỡ hiệu ứng phát hiện được (xấp xỉ chuẩn, power 0.8, bất đồng 10-20%): CUB test 1.2-1.6 điểm; CUB val (1199 ảnh) khoảng
  2.6-3.6 điểm; Derm7pt test 4.5-6.3 điểm. Công suất không kém 3 điểm ở bất đồng 15%: test ~1.00; val ~0.76.

## 7. Cổng M1 (2027-01-03), trên CUB val
- **Go:** P2 đạt VÀ (P1 đạt HOẶC P3 đạt). **Pivot:** ngược lại, chuyển ưu tiên sang Nhánh 2.
- Go nhưng S1 không đạt: quyết ở Stage 15 có viết tiếp bài không, vì đóng góp "HA" không còn.
- Val cũng dùng để tinh chỉnh (ngân sách bằng nhau), nên số ở cổng lạc quan; CUB test chỉ mở cho bảng cuối.
- Bản gốc: dừng nếu không hơn UB-CBM ở cả accuracy lẫn intervention; pivot nếu accuracy kém Soft-CBM > 3% và leakage giảm < 15%.
  Luật đó cho qua trường hợp kém 5 điểm nhưng leakage giảm 20%.

## 8. Thí nghiệm
| EXP | Nội dung | Nơi chạy |
|---|---|---|
| 0001 | HA layer: gradcheck float64; đảo thứ tự = 0 ở cả biên epsilon; cận khoảng cách epsilon^3 (vét góc + chứng minh giấy); chạy 3 tập bảng | local |
| 0002 | Cache feature CUB; tạo 112 thuộc tính và nhãn certainty | local |
| 0003 | Cổng M1: CUB val, 5 seed, Soft, Hard, UB, DiffHA, Ord2, random concepts | local |
| 0004 | Bảng chính CUB test, 5 seed, đủ lưới và baseline | local |
| 0005 | Ablation: K {3,5,7,9}; học hay cố định theta/alpha; ST-LQ hay soft; anti-collapse; sparse; incomplete | local |
| 0006 | Derm7pt (khi có dữ liệu) | local |
| 0007 | Fine-tune backbone (phụ lục) | HPC |
| 0008 | Định tính: xuất luật, mốc SQM, ca can thiệp | local |

K: 3 = {c-, W, c+}; 5 = {Very c-, Little c-, W, Little c+, Very c+}; 7 thêm c-, c+; 9 cần k = 2 (chọn từ con khi cài).

## 9. Rủi ro
- R-bin làm s dồn về 0/1, các từ ở giữa không được dùng → DiffHA có thể trùng Hard-CBM. R-grad giảm rủi ro này.
- Certainty nhiễu và lệch (nhãn "có" chủ yếu ở mức cao) → báo phân bố từ được dùng.
- CBM-P1TS chưa đọc: có thể phải thu hẹp claim.
- Derm7pt không có mức độ tự nhiên cho mọi tiêu chí (cấu trúc thoái triển không có thứ tự) → chốt ánh xạ riêng khi có dữ liệu.

## 10. Nếu duyệt
Đóng băng mục 2-7 → Stage 10: viết src/diffha + tests (EXP-0001), code-reviewer soát trước khi chạy EXP-0003.
