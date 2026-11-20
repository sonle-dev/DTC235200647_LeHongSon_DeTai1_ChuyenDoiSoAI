# BÁO CÁO ĐỀ CƯƠNG DỰ ÁN CHUYỂN ĐỔI SỐ DOANH NGHIỆP

**ĐỀ TÀI:** NGHIÊN CỨU GIẢI PHÁP TRIỂN KHAI TRÍ TUỆ NHÂN TẠO (AI) THÚC ĐẨY CHUYỂN ĐỔI SỐ DOANH NGHIỆP  
**Chủ nhiệm đề tài:** Lê Hồng Sơn – MSV: DTC235200647 – Lớp: CNTT K22B  
**Giảng viên hướng dẫn:** TS. Nguyễn Hải Minh – ThS. Mai Văn Hoàn  

---

## 1. GIỚI THIỆU BỐI CẢNH DOANH NGHIỆP & CĂN CỨ XÁC THỰC
- **Mô hình doanh nghiệp:** Doanh nghiệp vừa và nhỏ (SME) trong lĩnh vực đào tạo trực tuyến, tư vấn dịch vụ và giải pháp B2B tại Việt Nam (quy mô từ 20 đến 80 nhân sự, với đội ngũ Sale/Telesale trực tiếp từ 8 đến 12 người).
- **Thực trạng vận hành số:** Đã trang bị hạ tầng số cơ bản gồm Website, Fanpage Facebook, Zalo OA, kênh TikTok và chạy các chiến dịch tiếp thị trả phí đa kênh (Omnichannel). Số lượng khách hàng tiềm năng (Lead) phát sinh trung bình từ 1.000 đến 3.000 khách mỗi tháng.
- **Căn cứ xác thực số liệu:**
  1. *Báo cáo Thường niên Chuyển đổi số Doanh nghiệp (Bộ Kế hoạch & Đầu tư phối hợp USAID công bố):* 48,8% doanh nghiệp SME Việt Nam đã ứng dụng giải pháp số nhưng mang tính chất rời rạc, thiếu liên thông và trên 70% doanh nghiệp vẫn quản lý dữ liệu khách hàng phụ thuộc vào bảng tính Excel.
  2. *Khung đánh giá Mức độ trưởng thành số (Quyết định 1970/QĐ-BTTTT của Bộ Thông tin & Truyền thông):* Doanh nghiệp nghiên cứu được định vị ở Mức 1 (Khởi động) / Mức 2 (Bắt đầu - Siloed).
  3. *Nghiên cứu kinh điển của Harvard Business Review (HBR) & InsideSales ("The Short Life of Online Sales Leads"):* Khách hàng được phản hồi trong vòng 5 phút đầu tiên có tỷ lệ chuyển đổi cao gấp 7 lần so với sau 1 giờ. Sau 60 phút, khả năng kết nối thành công giảm sút 391%.

---

## 2. PHÂN TÍCH THỰC TRẠNG VÀ CÁC ĐIỂM NGHẼN (PAIN POINTS)
1. **Dữ liệu phân mảnh (Data Silos):** Thông tin khách hàng nằm phân tán trên file Excel cá nhân, Zalo riêng của từng nhân viên Sale. Thiếu kho lưu trữ tập trung (Single Source of Truth), dẫn tới mất dữ liệu khi nhân sự nghỉ việc.
2. **Phản hồi cảm tính, thiếu chuẩn hóa:** Nhân viên Sale tiếp cận và tư vấn theo cảm tính, trực giác cá nhân. Thiếu công cụ định lượng độ tiềm năng (Lead Scoring), dẫn tới lãng phí thời gian vào nhóm khách không có nhu cầu trong khi bỏ quên khách hàng đang cần mua gấp.
3. **Độ trễ phản hồi lớn gây thất thoát khách hàng:** Khảo sát thực tế 20 khách hàng đối chứng cho thấy thời gian phản hồi đầu tiên (First Response Time) trung bình lên tới 65 - 70 phút trong giờ làm việc và hơn 12 giờ ngoài giờ hành chính.
4. **Lãng phí thời gian và quỹ lương:** Theo báo cáo State of Sales của Salesforce, nhân sự kinh doanh chỉ dành khoảng 28% - 33% thời gian thực sự để bán hàng, phần lớn thời lượng còn lại bị tiêu tốn vào các tác vụ lặp đi lặp lại: gõ tin nhắn trùng lặp, tìm kiếm lịch sử chat và làm báo cáo thủ công.

---

## 3. MỤC TIÊU CHUYỂN ĐỔI SỐ VÀ HỆ THỐNG KPIS
* **Thời gian phản hồi đầu tiên (FRT):** Từ 45 - 65 phút xuống dưới 2 phút (24/7).
* **Tỷ lệ thất thoát khách (Lead Drop):** Từ 20% - 25% về 0% (Không bỏ sót).
* **Tỷ lệ chuyển đổi thành đơn (CR):** Từ 5.0% lên 8.0% - 9.0%.
* **Thời gian làm báo cáo của Sale:** Từ 45 - 60 phút/ngày về 0 phút (Dashboard tự động).
* **Chỉ số hài lòng khách hàng (CSAT):** Từ 3.4/5.0 lên trên 4.5/5.0.

---

## 4. GIẢI PHÁP CÔNG NGHỆ VÀ QUY TRÌNH NGHIỆP VỤ MỚI
* **Tầng 1 - Thu thập đa kênh (Omnichannel & Zalo Automation Protocol):**
  * Tích hợp Webhooks & RESTful API chính thức từ Website, Fanpage Facebook, Zalo OA.
  * **Đột phá kỹ thuật Zalo cá nhân (Private WebSocket Protocol):** Tích hợp trực tiếp tài khoản Zalo cá nhân của nhân viên Sale qua giao thức mô phỏng người dùng (Reverse Engineering), áp dụng cơ chế tạo trễ giả lập gõ phím (Human Delay 2-4s) cho phép tự động phản hồi an toàn hàng nghìn tin nhắn/ngày mà không bị khóa tài khoản.
* **Tầng 2 - Quản trị dữ liệu:** Quy trình ETL làm sạch, khử trùng số điện thoại, lưu trữ tập trung NoSQL/PostgreSQL.
* **Tầng 3 - Lõi phân tích AI:**
  * Supervised Learning thực hiện Chấm điểm tiềm năng (Lead Scoring).
  * LLM (Generative AI) tự động sinh kịch bản tư vấn theo ngữ cảnh cá nhân hóa.
  * Kỹ thuật RAG khóa tri thức nội bộ chống ảo giác.
* **Tầng 4 - Tác nghiệp người dùng:** Giao diện trợ lý ảo (Copilot) cho nhân viên Sale và Dashboard điều hành thời gian thực (Power BI) cho Ban Giám đốc.

---

## 5. LỘ TRÌNH TRIỂN KHAI PHÂN KỲ (AGILE/SCRUM)
* **Giai đoạn 1 (Tuần 1 - 2):** Chuẩn hóa kho dữ liệu nội bộ (ETL), xây dựng quy tắc phân loại khách hàng.
* **Giai đoạn 2 (Tuần 3 - 4):** Phát triển bản mẫu MVP, kết nối API mô hình AI và kiểm thử kịch bản.
* **Giai đoạn 3 (Tuần 5 - 6):** Thí điểm diện hẹp (Pilot) trên 01 nhóm kinh doanh (3-5 nhân sự), đo lường đối chứng A/B Testing.
* **Giai đoạn 4 (Tuần 7 - 8):** Đánh giá các chỉ số KPI, bàn giao Dashboard giám sát và mở rộng ra toàn bộ doanh nghiệp.

---

## 6. KẾ HOẠCH TRUYỀN THÔNG, ĐÀO TẠO & CƠ CHẾ PHẢN HỒI (BÀI 7)
* **Chiến lược truyền thông theo đối tượng (Thông điệp WIIFM):**
  * *Ban Giám đốc (CEO/CCO):* Tối ưu hóa dòng tiền, triệt tiêu 20% lãng phí ngân sách Marketing, bảo toàn tài sản dữ liệu.
  * *Nhân viên Sale:* "AI không cướp việc của bạn, AI là trợ lý cá nhân giúp bạn chốt đơn nhanh gấp đôi và tăng thu nhập."
* **Đào tạo Micro-training:** 3 buổi ngắn (45 phút/buổi) ngay đầu giờ làm việc.
* **Mô hình Digital Champions:** Chọn 01 nhân viên Sale giỏi nhất làm hạt nhân lan tỏa văn hóa số.
* **Cơ chế phản hồi đa chiều (Closing the Loop trong 24h):** Kênh chính thức (khảo sát ẩn danh), Kênh không chính thức (chat 1-1), Kênh dữ liệu (đo tỷ lệ Sale chấp nhận kịch bản AI - Acceptance Rate). Tinh chỉnh Prompt ngay trong 24h.

---

## 7. QUẢN TRỊ RỦI RO & BẢO MẬT ZERO TRUST
* **Bảo mật dữ liệu:** Áp dụng mô hình Zero Trust, phân quyền IAM, Ẩn danh hóa thông tin cá nhân (Data Masking) trước khi gọi AI API.
* **Chống ảo giác (AI Hallucination):** Giới hạn tri thức AI bằng kỹ thuật RAG trong phạm vi bảng giá và chính sách nội bộ.
* **Tránh quá tải tổ chức (Transformation Overload):** Triển khai từng bước nhỏ (Start Small).
* **Tránh khóa nhà cung cấp (Vendor Lock-in):** Kiến trúc API mở cho phép linh hoạt đổi giữa OpenAI, Gemini, Meta Llama.

---

## 8. PHÂN TÍCH TÀI CHÍNH & HOÀN VỐN ĐẦU TƯ (ROI)
* Ngân sách quảng cáo Marketing: **40.000.000 VNĐ/tháng** (Giữ nguyên).
* Số lượng Lead phát sinh: **400 Leads** (Chi phí 100.000đ/Lead).
* Tỷ lệ chốt hợp đồng: Tăng từ **5.0% (20 hợp đồng)** lên **9.0% (36 hợp đồng)** $\rightarrow$ Tăng thêm **16 hợp đồng**.
* Doanh thu mang về: Tăng từ **100.000.000 VNĐ** lên **180.000.000 VNĐ** $\rightarrow$ Doanh thu tăng thêm: **+80.000.000 VNĐ/tháng**.
* Chi phí công nghệ AI & Cloud: **5.000.000 VNĐ/tháng**.
* **Lợi nhuận ròng tăng thêm mỗi tháng: +75.000.000 VNĐ/tháng**.
* **Tỷ suất hoàn vốn đầu tư (ROI): 1.500%**, hoàn vốn ngay trong tháng đầu tiên.
