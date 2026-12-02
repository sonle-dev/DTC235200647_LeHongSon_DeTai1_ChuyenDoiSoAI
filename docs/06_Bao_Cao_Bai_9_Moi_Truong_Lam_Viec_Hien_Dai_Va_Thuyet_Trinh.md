# BÁO CÁO CHUYÊN ĐỀ BÀI 9: BIẾN ĐỔI MÔI TRƯỜNG LÀM VIỆC HIỆN ĐẠI & ĐỀ CƯƠNG THUYẾT TRÌNH DỰ ÁN

* **Học phần:** Chuyển đổi số – Khoa CNTT, Trường ĐH CNTT & Truyền thông (ICTU)
* **Đề tài nhóm:** Nghiên cứu giải pháp triển khai Trí tuệ Nhân tạo (AI) thúc đẩy chuyển đổi số doanh nghiệp *(Trọng tâm: Tối ưu hóa Sale & Marketing cho SME)*
* **Nhóm thực hiện (7 thành viên – Lớp CNTT K22B):**
  * **Leader:** Lê Hồng Sơn (`DTC235200647`)
  * **Thư ký:** Lưu Thị Khánh Ly (`DTC235200483`)
  * **Uỷ viên:** Vũ Gia Bảo Anh (`DTC235200043`), Đoàn Thị Lệ Duyên (`DTC235200144`), Sầm Duy Khánh (`DTC235200401`), Ngô Thị Sinh (`DTC235200645`), Nguyễn Thanh Tùng (`DTC235200811`)
* **Giảng viên hướng dẫn:** TS. Nguyễn Hải Minh – ThS. Mai Văn Hoàn

---

## 1. CÔNG CỤ CỘNG TÁC SỐ & QUẢN LÝ TRI THỨC TRONG DỰ ÁN (BÀI 9.1 – 9.2)

Thay vì làm việc rời rạc gửi file qua lại, nhóm 7 thành viên và doanh nghiệp SME mục tiêu áp dụng chuẩn môi trường làm việc số hiện đại:

1. **Git & GitHub (Quản lý mã nguồn & tài liệu kỹ thuật phân tán):**
   * Toàn bộ mã nguồn (`src/mvp_app`, `src/zalo_personal_bot`), dữ liệu mẫu và hệ thống tài liệu Markdown (`docs/`) được quản lý phiên bản tập trung tại:  
     `https://github.com/sonle-dev/DTC235200647_LeHongSon_DeTai1_ChuyenDoiSoAI`
   * **Lợi ích thực tế:** Kiểm soát lịch sử thay đổi từng phiên bản (*commit history*), tránh ghi đè mất bài, phân quyền truy cập rõ ràng và dễ dàng kiểm thử tự động (*pytest* đạt 4/4 test cases).
2. **Kho tri thức nội bộ (Wiki / Confluence & RAG Knowledge Base):**
   * Tri thức bán hàng (bảng giá, chính sách trả góp, ưu đãi gói Team, cam kết hoàn tiền) không nằm rải rác trong trí nhớ nhân viên mà được số hóa thành **Kho tri thức RAG tập trung** trong SQLite để cả nhân viên Sale mới lẫn AI đều tra cứu thống nhất.
3. **Kết hợp hệ sinh thái số Việt Nam:**
   * Tận dụng **Zalo OA** và **Zalo Cá nhân** làm điểm chạm khách hàng cốt lõi tại thị trường Việt Nam, kết nối trực tiếp về hệ thống quản trị trung tâm.

---

## 2. MÔ HÌNH HỌP HYBRID: HỌP VIDEO VS HỌP TRỰC TIẾP (BÀI 9.3)

Nhóm áp dụng linh hoạt 2 hình thức họp để tối ưu hiệu suất làm việc:

| Hình thức | Khi nào nhóm & doanh nghiệp sử dụng? | Lợi ích mang lại | Cách khắc phục hạn chế |
| :--- | :--- | :--- | :--- |
| **Họp Video (Google Meet / Zoom / Teams)** | • Cập nhật tiến độ nhanh 15 phút (*Daily/Weekly Stand-up*).<br>• Rà soát KPI tuần giữa Marketing, Sale và Kỹ thuật.<br>• Phỏng vấn kiểm chứng nhanh. | Tiết kiệm thời gian di chuyển, dễ chia sẻ màn hình Demo app/Dashboard và ghi lại biên bản. | Quy định bật camera, gửi trước Agenda 3 gạch đầu dòng và dùng AI tóm tắt biên bản họp. |
| **Họp Trực tiếp (Offline tại lớp / văn phòng)** | • Phiên động não (*Brainstorming*) chọn hướng giải pháp.<br>• Xử lý mâu thuẫn dữ liệu giữa Marketing và Sale.<br>• Chạy thử (*Rehearsal*) trước buổi bảo vệ chính thức. | Đọc được ngôn ngữ cơ thể, tăng gắn kết đội ngũ 7 thành viên và giải quyết vấn đề phức tạp nhanh hơn. | Lên lịch cố định trước 48 giờ, chốt rõ biên bản phân công hành động sau buổi họp. |

---

## 3. ỨNG DỤNG AI TRONG MÔI TRƯỜNG LÀM VIỆC & 5 THÁCH THỨC CỐT LÕI (BÀI 9.4)

### 3.1. Công cụ AI tích hợp vào vận hành doanh nghiệp
* **AI hỗ trợ giao tiếp & bán hàng (*AI Copilot*):** Tự động đọc tin nhắn khách hàng đa lượt, soạn sẵn câu trả lời văn phong chuẩn mực trong 2 giây, hỗ trợ nhân viên Sale mới làm việc hiệu quả như nhân sự lâu năm.
* **AI trong Quản lý dự án & Dữ liệu:** Tự động hóa báo cáo phễu Marketing–Sale (*Closed-Loop*), phát hiện kênh quảng cáo lãng phí, tự động chạy chuỗi chăm sóc Marketing Drip và cảnh báo sớm khi tỷ lệ Sale duyệt kịch bản giảm dưới 60%.

### 3.2. Giải pháp xử lý 5 Thách thức & Cân nhắc khi dùng AI (Bài 9.4.3)

| Thách thức từ giáo trình | Nguy cơ thực tế trong Dự án Sale & Marketing | Biện pháp kỹ thuật đã lập trình để khắc phục |
| :--- | :--- | :--- |
| **1. Đạo đức & Quyền riêng tư** | Lộ SĐT/email khách hàng lên máy chủ AI; bot trả lời nhầm vào tin nhắn riêng tư của bạn bè/gia đình. | • **Data Masking:** Tự động che SĐT (`0912***678`) và email trước khi gọi API LLM.<br>• **Chế độ Gắn nhãn `TAGGED_ONLY` (`#ai` / `#stop`):** Chỉ trả lời tài khoản được chủ nick gắn nhãn khách hàng. |
| **2. Độ chính xác của AI (Hallucination)** | AI tự bịa giá bán hoặc hứa hẹn khuyến mãi không có thật làm doanh nghiệp chịu thiệt hại. | • **Kho tri thức RAG động:** Ép AI chỉ được trả lời dựa trên bảng `knowledge_base` đã phê duyệt trong SQLite. |
| **3. "Hộp đen" (*Black Box*) của AI** | Nhân viên Sale không hiểu vì sao AI lại chấm khách này là HOT 92 điểm, khách kia là COLD 40 điểm. | • **Cơ chế Explainability:** Mỗi điểm số luôn đi kèm danh sách lý do cộng/trừ điểm cụ thể (VD: *+25đ hỏi báo giá, +15đ gói Team*). |
| **4. Tính minh bạch** | Khách hàng hoặc quản lý không biết nội dung nào do AI sinh tự động, nội dung nào do người gửi. | • Gắn nhãn rõ nguồn gửi (`AI`, `SALE`, `Marketing Drip Tự động`) trong lịch sử chat và hiển thị trạng thái `LIVE RAG` vs `Offline Sandbox`. |
| **5. Yêu cầu kỹ năng mới (*Prompt Engineering*)** | Nhân viên Sale và Marketing không biết cách ra lệnh hoặc tinh chỉnh câu trả lời của AI. | • Tổ chức đào tạo *Micro-training* 3 buổi x 45 phút + cơ chế **Báo sửa** để kỹ thuật tinh chỉnh Prompt trong 24 giờ. |

---

## 4. KỊCH BẢN THUYẾT TRÌNH ĐỀ CƯƠNG DỰ ÁN NHÓM (BÀI 9.5 — 10 PHÚT + 5 PHÚT Q&A)

Phân bổ thời lượng thuyết trình chuẩn 9 phần theo đúng barem Bài 9.5 cho 7 thành viên:

| Thời gian | Phần thuyết trình (Theo Mục 9.5) | Người trình bày | Trọng tâm cần nói để ăn điểm |
| :---: | :--- | :--- | :--- |
| **0:00 – 1:30** | **1. Giới thiệu Doanh nghiệp & 2. Điểm đau** | **Lê Hồng Sơn** *(Leader)* & **Đoàn Thị Lệ Duyên** *(BA)* | Mở đầu kiểu doanh nhân: SME đang mất 25% khách vì phản hồi trễ 65 phút (khảo sát 20 khách + HBR), Marketing và Sale đứt gãy dữ liệu. |
| **1:30 – 2:30** | **3. Mục tiêu CĐS & Bộ KPIs SMART** | **Đoàn Thị Lệ Duyên** | Chốt bộ KPI cho cả Sale (FRT < 2p, CR 5% $\rightarrow$ 9%) và Marketing (giảm 44% CAC, tăng MQL $\rightarrow$ SQL lên 65%). |
| **2:30 – 4:30** | **4. Giải pháp số & Kiến trúc 4 tầng + Demo MVP** | **Nguyễn Thanh Tùng**, **Lưu Thị Khánh Ly**, **Vũ Gia Bảo Anh** | Chiếu Web App thật (`http://127.0.0.1:8000`): Demo gửi tin nhắn có SĐT $\rightarrow$ che SĐT (Masking) $\rightarrow$ chấm điểm kèm lý do $\rightarrow$ sinh kịch bản Sale & Marketing Closed-Loop. |
| **4:30 – 5:45** | **5. Lộ trình Agile 8 tuần & Vòng đời Scale/Pivot** | **Lê Hồng Sơn** | Phân kỳ 4 chặng (Think Big, Start Small, Scale Fast), ngân sách 5tr/tháng + 15% quỹ dự phòng, tiêu chí Scale/Pivot/Terminate. |
| **5:45 – 7:00** | **6. Truyền thông WIIFM, Đào tạo & Phản hồi 24h** | **Ngô Thị Sinh** *(UX/UI)* | Thông điệp WIIFM 5 nhóm đối tượng, Digital Champions, Micro-training 45p và nút "Báo sửa" Closing the Loop 24h. |
| **7:00 – 8:15** | **7. Rủi ro & Bảo mật Zero Trust / Chống Black Box** | **Sầm Duy Khánh** *(Security)* | Data Masking, RAG chống bịa giá, giải trình chống Black Box và gắn nhãn `#ai` chống spam người thân trên Zalo. |
| **8:15 – 10:00** | **8. Bài toán ROI 1.500% & Tầm nhìn 3 năm** | **Lê Hồng Sơn** | Bỏ 5 triệu công nghệ $\rightarrow$ thêm 16 đơn = +75 triệu lãi ròng/tháng (hoàn vốn tháng 1) + Lộ trình 2026–2028. |
| **10:00 – 15:00** | **9. Câu hỏi & Trả lời phản biện (Q&A)** | **Cả 7 thành viên** | Trả lời đúng vai trò phụ trách (dựa theo [04_Cam_Nang_Van_Dap_Va_Can_Cu_Khoa_Hoc.md](file:///d:/LinhTinhNe/DTC235200647_LeHongSon_DeTai1_ChuyenDoiSoAI/docs/04_Cam_Nang_Van_Dap_Va_Can_Cu_Khoa_Hoc.md)). |
