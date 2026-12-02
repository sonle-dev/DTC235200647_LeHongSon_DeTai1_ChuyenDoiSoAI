# BÁO CÁO CHUYÊN ĐỀ BÀI 8: ĐO LƯỜNG HIỆU QUẢ VÀ HỌC TẬP LIÊN TỤC TRONG CHUYỂN ĐỔI SỐ

* **Học phần:** Chuyển đổi số – Khoa CNTT, Trường ĐH CNTT & Truyền thông (ICTU)
* **Đề tài nhóm:** Nghiên cứu giải pháp triển khai Trí tuệ Nhân tạo (AI) thúc đẩy chuyển đổi số doanh nghiệp *(Trọng tâm: Tối ưu hóa Sale & Marketing cho SME)*
* **Nhóm thực hiện (7 thành viên – Lớp CNTT K22B):**
  * **Leader:** Lê Hồng Sơn (`DTC235200647`)
  * **Thư ký:** Lưu Thị Khánh Ly (`DTC235200483`)
  * **Uỷ viên:** Vũ Gia Bảo Anh (`DTC235200043`), Đoàn Thị Lệ Duyên (`DTC235200144`), Sầm Duy Khánh (`DTC235200401`), Ngô Thị Sinh (`DTC235200645`), Nguyễn Thanh Tùng (`DTC235200811`)
* **Giảng viên hướng dẫn:** TS. Nguyễn Hải Minh – ThS. Mai Văn Hoàn

---

## 1. HỆ THỐNG CHỈ SỐ ĐO LƯỜNG HIỆU QUẢ CHUYỂN ĐỔI SỐ (KPIS CHUẨN SMART)

### 1.1. Bộ 5 nhóm KPIs áp dụng cho Dự án AI Sale & Marketing
Mọi chỉ số trong dự án đều tuân thủ tiêu chí **SMART** (*Specific – Measurable – Achievable – Relevant – Time-bound*) và được đo lường trực tiếp trên bảng điều khiển hệ thống (`http://127.0.0.1:8000` + Power BI):

| Nhóm KPI (Theo Bài 8.1) | Tên chỉ số cụ thể | Hiện trạng (Trước AI) | Mục tiêu SMART (Sau 30 ngày AI) | Tần suất & Người chịu trách nhiệm |
| :--- | :--- | :---: | :---: | :--- |
| **1. Trải nghiệm Khách hàng (CX)** | - Thời gian phản hồi đầu tiên (FRT)<br>- Chỉ số hài lòng khách hàng (CSAT)<br>- Tỷ lệ chuyển đổi đơn hàng (CR) | 65–70 phút<br>3.4 / 5.0<br>5.0% | **< 2 phút (24/7)**<br>**$\ge$ 4.5 / 5.0**<br>**8.0% – 9.0%** | Hàng ngày / Hàng tuần<br>*(Uỷ viên UX/UI & BA)* |
| **2. Hiệu quả Vận hành** | - Tỷ lệ sót khách (Lead Drop Rate)<br>- Thời gian Sale làm báo cáo tay<br>- Chi phí thu hút 1 đơn (CAC) | 20% – 25%<br>45–60 phút/ngày<br>2.000.000đ/đơn | **0%**<br>**0 phút (Tự động)**<br>**~1.110.000đ/đơn (-44%)** | Hàng tuần<br>*(Leader & Data Engineer)* |
| **3. Năng lực Số (Digital Capability)** | - Tỷ lệ Sale duyệt kịch bản AI (*Acceptance Rate*)<br>- Tỷ lệ dữ liệu Lead sạch chuẩn hóa (ETL)<br>- Thời gian chạy tự động chuỗi Marketing Drip | 0% (Chưa có)<br>Rời rạc trên Excel<br>Gửi thủ công | **$\ge$ 70%**<br>**100% (Khử trùng & Masking)**<br>**100% tự động mỗi 30s** | Thời gian thực trên SQLite<br>*(AI & Cloud Engineer)* |
| **4. Văn hóa & Con người** | - Tỷ lệ Sale/Marketing tham gia đào tạo số<br>- Số phản hồi đóng góp cải tiến Prompt<br>- Mức độ sẵn sàng dùng AI Copilot | Ngại công cụ mới<br>Không có kênh góp ý<br>Phản ứng thụ động | **100% (3/3 buổi 45p)**<br>**$\ge$ 2 góp ý/tuần**<br>**$\ge$ 85% hài lòng** | Hàng tuần (Town Hall)<br>*(Leader & Thư ký)* |
| **5. Tài chính (Financial)** | - Doanh thu tăng thêm (trên 40tr Ads)<br>- Lợi nhuận ròng tăng thêm<br>- Tỷ suất hoàn vốn (ROI) & CLV | 100.000.000đ<br>0đ (Mức cơ sở)<br>Chưa đo CLV | **180.000.000đ (+80tr)**<br>**+75.000.000đ/tháng**<br>**ROI 1.500% (Hoàn vốn tháng 1)** | Hàng tháng<br>*(Leader Lê Hồng Sơn)* |

### 1.2. Thách thức khi đo lường & Cách dự án giải quyết
1. **Khó khăn thu thập dữ liệu sạch:** Giải quyết bằng đường ống **ETL** tự động thu Lead qua Webhooks, khử trùng SĐT và chuẩn hóa vào SQLite (`leads`, `messages`).
2. **Thiếu công cụ phân tích:** Tự xây dựng Dashboard trực quan hiển thị **Báo cáo ngược Marketing (Closed-Loop)** và tính năng xuất báo cáo Excel `.xlsx` 1 chạm.
3. **Quy đổi giá trị phi tài chính thành tài chính:** Quy đổi tốc độ phản hồi nhanh (từ 65 phút xuống < 2 phút) thành số đơn hàng giữ lại được (+16 đơn/tháng = +80 triệu doanh thu) dựa trên nghiên cứu Harvard Business Review.
4. **Kháng cự chia sẻ dữ liệu giữa Marketing và Sale:** Thống nhất một kho dữ liệu duy nhất (*Single Source of Truth*) giúp Marketing biết kênh nào ra đơn thật và Sale có sẵn ngữ cảnh khách hàng.

---

## 2. TIẾP TỤC TRUYỀN THÔNG VÀ VẬN ĐỘNG CHUYỂN ĐỔI SỐ (BÀI 8.2)

Để tránh hội chứng **"Chuyển đổi nửa vời" (*Transformation Fatigue*)** sau tuần đầu hưng phấn:
* **Duy trì tần suất nhất quán:** Bản tin KPI nội bộ hàng tuần công bố công khai số giờ làm việc AI đã tiết kiệm giúp đội Sale và Marketing.
* **Kể chuyện thành công (*Success Stories*):** Phỏng vấn ngắn *Digital Champion* (nhân viên Sale dùng AI chốt đơn tăng nhanh nhất trong 2 tuần Pilot) và chia sẻ video 2 phút lên nhóm nội bộ.
* **Minh bạch tiến độ & Vận động liên tục:**
  * *Lãnh đạo cấp cao (CEO/CCO):* Tham gia trực tiếp Town Hall hàng tháng, khen thưởng bằng KPI tài chính thực tế.
  * *Quản lý cấp trung (Trưởng phòng Sale/Marketing):* Đóng vai trò cầu nối lắng nghe khó khăn hằng ngày.
  * *Đóng vòng lặp phản hồi (Closing the Loop):* Thông báo công khai những điểm Prompt AI đã được đội kỹ thuật sửa theo đúng góp ý của nhân viên trong vòng 24 giờ.

---

## 3. TẠO ĐỘNG LỰC HỌC TẬP LIÊN TỤC CHO NHÂN SỰ (BÀI 8.3)

Công nghệ AI thay đổi theo từng tháng, do đó nhóm thiết kế 5 cơ chế thúc đẩy văn hóa học tập liên tục:
1. **Nền tảng học tập tập trung (Wiki & Knowledge Base):** Kho video hướng dẫn ngắn 3 phút (*Microlearning*) theo từng tác vụ (cách đọc Lead Score, cách gắn nhãn `#ai` / `#stop` trên Zalo, cách cập nhật bảng giá RAG).
2. **Chương trình Upskilling & Reskilling:**
   * *Đội Sale & Marketing:* Đào tạo kỹ năng viết câu lệnh (**Prompt Engineering**) và đọc biểu đồ phân tích phễu khách hàng.
   * *Đội Kỹ thuật IT:* Nâng cao kỹ năng tích hợp LLM API, RAG, WebSocket và bảo mật Zero Trust.
3. **Học qua thực tế (*Learning by Doing*):** Cho nhân viên trực tiếp tham gia chạy thử nghiệm **Pilot 2 tuần** và thi đua tối ưu kịch bản chăm sóc khách Warm/Cold.
4. **Môi trường hỗ trợ học tập:** Áp dụng cơ chế **`Learning Hour`** (dành 45 phút sáng thứ 6 hàng tuần để thực hành công cụ AI mới) và cơ chế ghép cặp **`Mentoring`** (nhân sự rành công nghệ kèm nhân sự lớn tuổi).
5. **Ghi nhận & Khen thưởng:** Gắn mức độ làm chủ công cụ AI và tỷ lệ áp dụng kịch bản vào đánh giá thưởng KPI hàng quý.

---

## 4. QUẢN LÝ VÒNG ĐỜI SÁNG KIẾN: MỞ RỘNG – ĐIỀU CHỈNH – TẠM DỪNG (BÀI 8.4)

Mọi quyết định vận hành sau giai đoạn thử nghiệm Pilot đều dựa hoàn toàn vào dữ liệu KPI cứng:

| Quyết định chiến lược | Dấu hiệu nhận biết từ số liệu thực tế | Hành động triển khai của Nhóm quản trị |
| :--- | :--- | :--- |
| **MỞ RỘNG (SCALE)** | • FRT đạt **< 2 phút** và Lead Drop = **0%** trong 2 tuần liên tiếp.<br>• Tỷ lệ Sale duyệt kịch bản AI (*Acceptance Rate*) **$\ge$ 70%**.<br>• Tỷ lệ chốt đơn (CR) tăng từ 5% lên **$\ge$ 7%**. | • Mở rộng theo từng giai đoạn (*Phased Rollout*) từ 1 nhóm Pilot (3–5 người) sang 100% phòng Sale & Marketing.<br>• Nâng cấp gói hạ tầng PaaS và mở rộng kênh TikTok/Facebook Ads. |
| **ĐIỀU CHỈNH (PIVOT / ADJUST)** | • Tỷ lệ Sale từ chối/sửa kịch bản AI **> 40%** (*Acceptance Rate* < 60%).<br>• Độ chính xác phân loại Lead Score đạt **< 70%**.<br>• Khách hàng phàn nàn câu trả lời AI còn máy móc. | • Tạm dừng mở rộng quy mô, giữ nguyên nhóm Pilot.<br>• Đội AI & Prompt tinh chỉnh lại System Prompt, cập nhật lại bảng từ khóa Lead Scoring và bổ sung dữ liệu vào kho RAG trong 24–48 giờ. |
| **TẠM DỪNG (PAUSE / TERMINATE)** | • Sau 45 ngày thử nghiệm, tỷ lệ chốt đơn không tăng so với nhóm đối chứng thủ công.<br>• Chi phí Token API vượt quá **30%** lợi nhuận tăng thêm.<br>• Rủi ro rò rỉ dữ liệu hoặc vi phạm chính sách nền tảng không khắc phục được. | • Rút lui có kiểm soát để cắt lỗ kịp thời.<br>• Tổ chức họp đúc kết bài học (*Post-mortem*), truyền thông minh bạch với toàn công ty lý do tạm dừng và chuyển sang phương án Bán tự động (*AI Copilot* chỉ gợi ý nháp). |
