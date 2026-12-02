# BÁO CÁO CHUYÊN ĐỀ BÀI 9: CHUYỂN ĐỔI MÔI TRƯỜNG LÀM VIỆC SỐ & KỊCH BẢN TRÌNH BÀY DỰ ÁN

* **Đơn vị thẩm định:** Ban Giám đốc Doanh nghiệp / Hội đồng Đánh giá Học phần Chuyển đổi số (GVHD: TS. Nguyễn Hải Minh – ThS. Mai Văn Hoàn)
* **Đơn vị thực hiện:** Nhóm Dự án Chuyển đổi số Sale & Marketing (7 thành viên – Lớp CNTT K22B)
* **Trưởng nhóm điều phối (Leader):** Lê Hồng Sơn (`DTC235200647`)
* **Thành viên tham gia:** Lưu Thị Khánh Ly (Thư ký - `DTC235200483`), Vũ Gia Bảo Anh (`DTC235200043`), Đoàn Thị Lệ Duyên (`DTC235200144`), Sầm Duy Khánh (`DTC235200401`), Ngô Thị Sinh (`DTC235200645`), Nguyễn Thanh Tùng (`DTC235200811`)

---

## TÓM TẮT ĐIỀU HÀNH (EXECUTIVE SUMMARY)

Song song với mục tiêu tăng trưởng doanh thu, giải pháp chuyển đổi số tác động trực tiếp đến phương thức làm việc hằng ngày của đội ngũ Sale, Marketing và Kỹ thuật: **tập trung hóa kho tri thức bán hàng, chuẩn hóa kỷ luật hội họp để bảo vệ thời gian tư vấn khách hàng và thiết lập 5 cơ chế kiểm soát rủi ro khi ứng dụng trí tuệ nhân tạo.**

---

## 1. CHUẨN HÓA TÀI SẢN TRI THỨC & QUY TRÌNH CỘNG TÁC SỐ (BÀI 9.1 – 9.2)

Để chấm dứt tình trạng dữ liệu nằm phân tán trên máy tính cá nhân của nhân viên, hệ thống thiết lập 3 trụ cột cộng tác số:

1. **Kho tri thức bán hàng thống nhất (Single Knowledge Base):**
   * Toàn bộ bảng giá, chiết khấu gói Team 15%, chính sách thanh toán 2 kỳ và cam kết hoàn tiền được số hóa tại một nguồn duy nhất. Nhân sự mới và hệ thống AI cùng khai thác chung dữ liệu này, đảm bảo tính nhất quán tuyệt đối trong mọi thông tin gửi tới khách hàng.
2. **Quản lý phiên bản và tài liệu tập trung (Git & GitHub):**
   * Toàn bộ tài liệu đề cương, dữ liệu đối chứng và mã nguồn phần mềm thử nghiệm của 7 thành viên được quản lý phiên bản tập trung tại `github.com/sonle-dev/DTC235200647_LeHongSon_DeTai1_ChuyenDoiSoAI`, đảm bảo tính minh bạch, truy vết được lịch sử chỉnh sửa và kiểm thử chất lượng tự động.
3. **Khai thác hệ sinh thái giao tiếp phổ biến tại Việt Nam:**
   * Tích hợp trực tiếp **Zalo OA** và **Zalo Cá nhân** – hai kênh phát sinh tỷ lệ tương tác khách hàng cao nhất của doanh nghiệp SME – để đưa toàn bộ luồng trao đổi về hệ thống điều hành chung.

---

## 2. KỶ LUẬT HỘI HỌP HYBRID: TỐI ƯU THỜI GIAN CHO ĐỘI KINH DOANH (BÀI 9.3)

Thời gian của đội ngũ bán hàng là nguồn lực tạo ra doanh thu trực tiếp. Dự án chuẩn hóa việc kết hợp linh hoạt giữa họp trực tuyến và họp trực tiếp:

| Hình thức họp | Phạm vi áp dụng | Giá trị mang lại cho Doanh nghiệp | Nguyên tắc vận hành |
| :--- | :--- | :--- | :--- |
| **Họp Trực tuyến nhanh (15 phút)** | • Giao ban đầu ngày giữa Sale & Marketing.<br>• Rà soát chỉ số phễu khách hàng hằng tuần.<br>• Kiểm tra kết quả chạy thử tính năng mới. | Loại bỏ chi phí và thời gian di chuyển; tập trung trực tiếp vào màn hình số liệu để ra quyết định tức thì. | Gửi trước 3 đầu mục cần chốt; kết thúc đúng 15 phút để đội Sale quay lại xử lý khách hàng. |
| **Họp Trực tiếp (Offline)** | • Hoạch định chiến dịch trọng điểm.<br>• Tháo gỡ vướng mắc phối hợp giữa Sale và Marketing.<br>• Tổng duyệt trước khi trình bày Hội đồng. | Nắm bắt trọn vẹn phản ứng, tâm lý đội ngũ để giải quyết dứt điểm bất đồng và gia tăng sự đồng thuận. | Tổ chức theo lịch cố định, có biên bản phân công đầu việc và thời hạn hoàn thành rõ ràng. |

---

## 3. KIỂM SOÁT 5 RỦI RO KHI ỨNG DỤNG AI TRONG KINH DOANH (BÀI 9.4)

Đối với doanh nghiệp, việc đưa AI vào vận hành đặt ra 5 bài toán kiểm soát bắt buộc về bảo mật, tính chính xác và quản trị con người:

| Rủi ro nghiệp vụ | Giải pháp kiểm soát đã được tích hợp trong Hệ thống |
| :--- | :--- |
| **1. Nguy cơ rò rỉ dữ liệu khách hàng & gửi nhầm tin nhắn cá nhân** | • **Che giấu thông tin nhạy cảm (*Data Masking*):** Hệ thống tự động ẩn số điện thoại và email của khách trước khi gửi nội dung qua API phân tích.<br>• **Cơ chế gắn nhãn `#ai` (`TAGGED_ONLY`):** Trên tài khoản Zalo cá nhân, AI chỉ xử lý đúng những khách hàng được nhân viên chủ động gắn nhãn; toàn bộ tin nhắn gia đình, bạn bè, đối tác riêng tư hoàn toàn không bị can thiệp. |
| **2. Nguy cơ AI báo sai giá hoặc cam kết ngoài chính sách** | • **Khóa tri thức nội bộ (RAG):** AI chỉ được phép trích xuất thông tin từ bảng giá và chính sách đã được Ban Giám đốc phê duyệt đưa vào hệ thống. |
| **3. Rủi ro "Hộp đen" (*Black Box*) khiến nhân viên thiếu tin tưởng** | • **Giải trình minh bạch (*Explainability*):** Mọi điểm số đánh giá khách hàng (Nóng/Ấm/Lạnh) đều đi kèm danh sách lý do cụ thể bằng tiếng Việt để bộ phận Sale kiểm chứng ngay lập tức. |
| **4. Thiếu minh bạch giữa phản hồi tự động và tư vấn viên** | • Hệ thống phân tách rõ nhãn người gửi (tự động hay nhân viên trực tiếp) trong từng dòng lịch sử trò chuyện để dễ dàng kiểm toán chất lượng chăm sóc khách hàng. |
| **5. Rào cản kỹ năng làm việc với AI (*Prompt Engineering*)** | • Thiết kế giao diện tối giản với nút **Duyệt gửi / Báo sửa**, kết hợp đào tạo 45 phút cầm tay chỉ việc và quy trình tinh chỉnh câu chữ trong 24 giờ. |

---

## 4. KỊCH BẢN TRÌNH BÀY ĐỀ CƯƠNG DỰ ÁN (BÀI 9.5 — 10 PHÚT + 5 PHÚT PHẢN BIỆN)

Cấu trúc trình bày 9 phần chuẩn hóa theo mạch tư duy kinh doanh (từ Nỗi đau dòng tiền $\rightarrow$ Giải pháp kiểm chứng $\rightarrow$ Hiệu quả hoàn vốn), phân bổ cho 7 thành viên:

| Thời lượng | Nội dung trình bày (Chuẩn 9.5) | Thành viên phụ trách | Luận điểm kinh doanh trọng tâm |
| :---: | :--- | :--- | :--- |
| **0:00 – 1:30** | **1. Bối cảnh SME & 2. Điểm nghẽn thất thoát** | **Lê Hồng Sơn** *(Leader)* & **Đoàn Thị Lệ Duyên** *(Uỷ viên)* | Doanh nghiệp chi 40 triệu quảng cáo nhưng thất thoát 25% khách do phản hồi trễ 65 phút (khảo sát thực tế + nghiên cứu Harvard); Sale và Marketing thiếu liên thông dữ liệu. |
| **1:30 – 2:30** | **3. Mục tiêu & Thước đo hiệu quả (KPIs)** | **Đoàn Thị Lệ Duyên** | Rút ngắn phản hồi < 2 phút (24/7), không sót khách, nâng tỷ lệ chốt đơn từ 5% lên 9%, giảm 44% chi phí thu hút mỗi đơn hàng cho Marketing. |
| **2:30 – 4:30** | **4. Giải pháp & Chạy thử phần mềm thực tế** | **Nguyễn Thanh Tùng**, **Lưu Thị Khánh Ly**, **Vũ Gia Bảo Anh** | Trình diễn trực tiếp trên hệ thống (`127.0.0.1:8000`): Khách gửi tin $\rightarrow$ che SĐT tự động $\rightarrow$ chấm điểm kèm lý do $\rightarrow$ gợi ý kịch bản & báo ngược hiệu quả quảng cáo. |
| **4:30 – 5:45** | **5. Lộ trình 8 tuần & Nguyên tắc cắt lỗ** | **Lê Hồng Sơn** | Triển khai gọn 8 tuần (chi phí 5 triệu/tháng + 15% dự phòng); đạt hiệu quả mới mở rộng, sau 45 ngày không đạt KPI sẽ dừng cắt lỗ. |
| **5:45 – 7:00** | **6. Truyền thông nội bộ & Phản hồi 24h** | **Ngô Thị Sinh** *(Uỷ viên)* | Thuyết phục Sale bằng lợi ích tăng hoa hồng, đào tạo 45 phút ngắn gọn, dùng nhân sự tiên phong làm gương và sửa góp ý trong 24 giờ. |
| **7:00 – 8:15** | **7. Kiểm soát 5 rủi ro an toàn AI** | **Sầm Duy Khánh** *(Uỷ viên)* | Che thông tin cá nhân, khóa bảng giá chuẩn, hiển thị lý do chấm điểm và gắn nhãn `#ai` chống phản hồi nhầm người quen. |
| **8:15 – 10:00** | **8. Bài toán ROI 1.500% & Tầm nhìn 3 năm** | **Lê Hồng Sơn** | Đầu tư 5 triệu/tháng thu về **+75 triệu lãi ròng/tháng**, hoàn vốn ngay tháng đầu tiên; định hướng mở rộng 2026–2028. |
| **10:00 – 15:00** | **9. Hỏi đáp & Phản biện (Q&A)** | **Cả 7 thành viên** | Trả lời thẳng vào số liệu, tính khả thi kinh doanh và vai trò phụ trách của từng thành viên. |
