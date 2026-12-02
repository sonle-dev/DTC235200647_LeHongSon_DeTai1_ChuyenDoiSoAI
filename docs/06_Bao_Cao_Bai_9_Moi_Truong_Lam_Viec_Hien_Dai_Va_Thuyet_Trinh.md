# BÁO CÁO TRÌNH BAN GIÁM ĐỐC (CHUYÊN ĐỀ BÀI 9): MÔI TRƯỜNG LÀM VIỆC SỐ & KỊCH BẢN TRÌNH BÀY DỰ ÁN

* **Kính gửi:** Ban Giám đốc Doanh nghiệp / Hội đồng Thẩm định Dự án (GVHD: TS. Nguyễn Hải Minh – ThS. Mai Văn Hoàn)
* **Đơn vị đề xuất:** Nhóm Dự án Chuyển đổi số Sale & Marketing (7 thành viên – Lớp CNTT K22B)
* **Đại diện trình bày (Leader):** Lê Hồng Sơn (`DTC235200647`)
* **Thành viên cùng thực hiện:** Lưu Thị Khánh Ly (Thư ký - `DTC235200483`), Vũ Gia Bảo Anh (`DTC235200043`), Đoàn Thị Lệ Duyên (`DTC235200144`), Sầm Duy Khánh (`DTC235200401`), Ngô Thị Sinh (`DTC235200645`), Nguyễn Thanh Tùng (`DTC235200811`)

---

## TÓM TẮT ĐIỀU HÀNH (CHUYỂN ĐỔI CÁCH LÀM VIỆC CỦA ĐỘI NGŨ)

Thưa Sếp, ngoài việc tăng doanh số, dự án này thay đổi tận gốc cách nhân viên Sale, Marketing và Kỹ thuật phối hợp với nhau hàng ngày: **không còn thất lạc bảng giá trên máy cá nhân, không họp hành lê thê mất giờ bán hàng, và kiểm soát chặt rủi ro khi dùng trí tuệ nhân tạo.**

---

## 1. CHUẨN HÓA KHO TÀI SẢN SỐ & CÁCH PHỐI HỢP NỘI BỘ

Thay vì nhân viên giữ dữ liệu rải rác dẫn đến nghỉ việc là mất khách, toàn bộ tài sản số của dự án được tập trung vào 3 trục:

1. **Một "Tủ hồ sơ bảng giá chuẩn" duy nhất (Wiki / Kho tri thức nội bộ):**
   * Toàn bộ giá bán, chiết khấu gói Team 15%, chính sách trả góp 2 kỳ và cam kết hoàn tiền được lưu tập trung một chỗ. Nhân viên mới vào làm ngày đầu hay Trợ lý AI đều lấy chung từ nguồn này, **tuyệt đối không có chuyện mỗi Sale báo một giá**.
2. **Lưu trữ & kiểm soát phiên bản công việc trên GitHub (Chuẩn kỹ thuật Bài 9):**
   * Toàn bộ tài liệu dự án, dữ liệu kiểm chứng và phần mềm chạy thử được quản lý tập trung tại kho lưu trữ nhóm (`github.com/sonle-dev/DTC235200647_LeHongSon_DeTai1_ChuyenDoiSoAI`), giúp kiểm soát lịch sử sửa đổi rõ ràng và chạy kiểm thử tự động trước khi bàn giao.
3. **Bám sát kênh giao tiếp quen thuộc tại Việt Nam (Zalo OA & Zalo Cá nhân):**
   * Không bắt khách hàng tải app mới; tận dụng chính Zalo – nơi khách Việt Nam nhắn tin mua hàng nhiều nhất – để kết nối về hệ thống quản lý của Sếp.

---

## 2. QUY TẮC HỌP THÔNG MINH: TIẾT KIỆM GIỜ VÀNG CHO ĐỘI BÁN HÀNG

Nhân viên Sale cần thời gian chốt khách chứ không phải ngồi họp. Nhóm phân tách rõ **khi nào họp Online, khi nào họp Trực tiếp**:

| Hình thức họp | Dùng cho việc gì? | Lợi ích cho Công ty | Kỷ luật thực thi |
| :--- | :--- | :--- | :--- |
| **Họp Online nhanh (15 phút)** | • Điểm tin sáng giữa Sale & Marketing.<br>• Rà soát số liệu phễu khách hàng tuần.<br>• Trình diễn sửa lỗi từ xa. | Không tốn tiền và thời gian đi lại; nhìn thẳng vào màn hình số liệu để ra quyết định ngay. | Gửi trước 3 đầu việc cần chốt; kết thúc đúng 15 phút để Sale quay lại gọi khách. |
| **Họp Trực tiếp (Offline)** | • Bàn chiến lược chiến dịch lớn.<br>• Giải quyết khúc mắc giữa Sale & Marketing.<br>• Tổng duyệt trước khi ra mắt khách/hội đồng. | Nhìn rõ thái độ, tâm lý nhân viên để tháo gỡ dứt điểm bất đồng và tăng tinh thần đồng đội. | Chỉ họp khi thật sự cần bàn sâu, chốt ngay người chịu trách nhiệm và hạn chót. |

---

## 3. KIỂM SOÁT 5 RỦI RO KHI ĐƯA AI VÀO PHÒNG KINH DOANH (BÁO CÁO AN TOÀN CHO SẾP)

Sếp dùng AI thường lo nhất 5 rủi ro: *Lộ số khách hàng, AI nói bậy sai giá, AI chấm điểm mù mờ, Khách hiểu nhầm, và Nhân viên không biết dùng*. Hệ thống của chúng em đã lắp sẵn 5 "van an toàn" sau:

| Nỗi lo của Ban Giám đốc | Cam kết & Giải pháp kiểm soát thực tế của Nhóm |
| :--- | :--- |
| **1. Sợ lộ số điện thoại khách hàng & nhắn nhầm bạn bè/người thân** | • Hệ thống **tự động che kín số điện thoại và email** của khách trước khi gửi nội dung cho AI xử lý.<br>• Với Zalo cá nhân, bật chế độ **Gắn nhãn `#ai`**: Bot chỉ trả lời đúng những khách hàng được nhân viên gắn nhãn cho phép; **100% tin nhắn gia đình, bạn bè, đối tác riêng tư được giữ nguyên không đụng tới.** |
| **2. Sợ AI tự bịa giá bán hoặc hứa hão khuyến mãi** | • AI bị khóa cứng chỉ được phép trả lời dựa trên **Kho bảng giá & chính sách nội bộ** do chính công ty duyệt đưa lên. |
| **3. Sợ AI phân loại khách kiểu "hộp đen", Sale không phục** | • Hệ thống luôn hiển thị **lý do rõ ràng bằng tiếng Việt** bên cạnh điểm số (VD: *Khách Nóng 90 điểm vì hỏi trực tiếp báo giá gói Team và yêu cầu gọi lại ngay*) để Sale và Quản lý kiểm chứng được. |
| **4. Sợ mập mờ giữa tin nhắn máy và tin nhắn người** | • Trên phần mềm quản trị phân biệt rạch ròi từng dòng chat: đâu là tin tự động của hệ thống, đâu là tin Sale trực tiếp tư vấn. |
| **5. Sợ nhân viên lớn tuổi không biết cách dùng AI** | • Thiết kế giao diện tiếng Việt 1 nút bấm (*Duyệt gửi / Báo sửa*), đào tạo cầm tay chỉ việc 45 phút và hỗ trợ sửa câu chữ AI trong 24 giờ. |

---

## 4. KỊCH BẢN TRÌNH BÀY DỰ ÁN TRƯỚC HỘI ĐỒNG / BAN GIÁM ĐỐC (10 PHÚT + 5 PHÚT HỎI ĐÁP)

Để thuyết phục Ban Giám đốc duyệt ngân sách triển khai ngay, bài thuyết trình 10 phút được dàn dựng theo đúng **mạch tư duy của người làm kinh doanh**:

| Thời lượng | Nội dung trình bày (Chuẩn 9 mục Bài 9.5) | Người phụ trách | Thông điệp cốt lõi nói với Sếp / Hội đồng |
| :---: | :--- | :--- | :--- |
| **0:00 – 1:30** | **1. Bối cảnh & 2. Nỗi đau mất tiền của SME** | **Lê Hồng Sơn** *(Leader)* & **Đoàn Thị Lệ Duyên** *(BA)* | Doanh nghiệp chi 40tr quảng cáo nhưng mất 25% khách vì trả lời trễ 65 phút (số liệu khảo sát + nghiên cứu Harvard); Sale và Marketing đứt gãy thông tin. |
| **1:30 – 2:30** | **3. Cam kết mục tiêu đo bằng số liệu (KPIs)** | **Đoàn Thị Lệ Duyên** | Phản hồi < 2 phút (24/7), không sót khách, tăng tỷ lệ chốt từ 5% lên 9%, giảm 44% chi phí thu hút mỗi đơn hàng cho Marketing. |
| **2:30 – 4:30** | **4. Giải pháp & Bật phần mềm chạy thật (Demo)** | **Nguyễn Thanh Tùng**, **Lưu Thị Khánh Ly**, **Vũ Gia Bảo Anh** | Mở hệ thống thật (`127.0.0.1:8000`): Khách nhắn tin có SĐT $\rightarrow$ Hệ thống tự che SĐT $\rightarrow$ Chấm điểm kèm lý do $\rightarrow$ Viết sẵn lời tư vấn & báo ngược kênh Ads hiệu quả về cho Marketing. |
| **4:30 – 5:45** | **5. Lộ trình 8 tuần & Cơ chế cắt lỗ an toàn** | **Lê Hồng Sơn** | Làm từng bước nhỏ 8 tuần (chi phí 5tr/tháng + 15% dự phòng); ra tiền thật mới mở rộng, không hiệu quả sau 45 ngày là dừng cắt lỗ ngay. |
| **5:45 – 7:00** | **6. Cách thuyết phục nhân viên hào hứng dùng** | **Ngô Thị Sinh** *(Uỷ viên)* | Không ép buộc hành chính; chứng minh AI giúp Sale chốt nhanh tăng hoa hồng, đào tạo 45p gọn nhẹ và sửa lỗi góp ý trong 24h. |
| **7:00 – 8:15** | **7. 5 Van an toàn bảo mật & Chống sai giá** | **Sầm Duy Khánh** *(Uỷ viên)* | Che thông tin khách, khóa bảng giá nội bộ, minh bạch lý do chấm điểm và chế độ gắn nhãn `#ai` chống trả lời nhầm người thân. |
| **8:15 – 10:00** | **8. Bài toán Lãi ròng 75 triệu & Tầm nhìn 3 năm** | **Lê Hồng Sơn** | Bỏ 5 triệu công nghệ thu về **+75 triệu lãi ròng/tháng (ROI 1.500%)**, hoàn vốn ngay tháng 1; vạch sẵn đường mở rộng 2026–2028. |
| **10:00 – 15:00** | **9. Hỏi đáp & Phản biện trực tiếp (Q&A)** | **Cả 7 thành viên** | Trả lời ngắn gọn, trúng trọng tâm theo đúng vai trò từng bạn đã đảm nhiệm. |
