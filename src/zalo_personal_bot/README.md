# MODULE KỸ THUẬT: TỰ ĐỘNG HÓA TƯ VẤN ZALO CÁ NHÂN VỚI AI (ZALO AUTOMATION BOT)

> **Mã nguồn giải pháp:** Tích hợp trực tiếp tài khoản Zalo cá nhân của nhân viên Sale với mô hình Trí tuệ Nhân tạo (Gemini / OpenAI API) thông qua giao thức WebSocket & Private API (Reverse Engineering).

---

## 1. NGUYÊN LÝ HOẠT ĐỘNG (ARCHITECTURE)

```
[ Khách hàng nhắn Zalo ] 
          │
          ▼
[ Zalo Chat Protocol (WebSocket) ]
          │
          ▼ (Bắt sự kiện Message qua Cookie/Session)
[ Module zca-js / zalo-bot engine ]
          │
          ├── (1) Ẩn danh hóa số điện thoại, thông tin nhạy cảm (Data Masking)
          ├── (2) Đối chiếu bảng giá & tài liệu chính sách nội bộ (RAG Context)
          ▼
[ Google Gemini / OpenAI LLM API ]
          │
          ▼ (Sinh câu trả lời trúng tâm lý, gợi mở nhu cầu)
[ Bộ tạo độ trễ thông minh (Typing Delay 2 - 4 giây) ]
          │
          ▼ (Giả lập hành vi người thật)
[ Gửi tin nhắn phản hồi tự động lại cho Khách hàng ]
```

---

## 2. TẠI SAO GIẢI PHÁP NÀY ĐẠT ĐƯỢC 8.000 TIN NHẮN / NGÀY MÀ KHÔNG BỊ KHÓA NICK?

1. **Cơ chế Inbound Only (Chỉ phản hồi khách nhắn trước):**  
   Thuật toán kiểm duyệt của Zalo chỉ chặn các hành vi gửi tin nhắn rác hàng loạt (Spam) hoặc gửi kết bạn vô tội vạ. Với khách hàng chủ động nhắn hỏi tư vấn trước, việc tài khoản phản hồi lại được hệ thống đánh giá là **tương tác người dùng tự nhiên (Organic Chat)**.
2. **Bộ mô phỏng hành vi người thật (Human Behavior Simulation):**  
   - Tự động bật trạng thái `typing: true` (Đang soạn tin nhắn...) từ 2 - 4 giây trước khi gửi.
   - Thêm khoảng nghỉ ngẫu nhiên (Jitter delay) giữa các câu trả lời.
3. **Bộ lọc ngôn ngữ tự nhiên:**  
   AI cá nhân hóa câu từ theo từng khách, không gửi tin nhắn rập khuôn hàng loạt giúp vượt qua mọi bộ lọc chống spam tự động của nền tảng.

---

## 3. CẤU TRÚC FILE TRONG MODULE
* `zalo_ai_service.js`: File mã nguồn chính chạy trên môi trường Node.js.
* `config.example.json`: File cấu hình Cookie Zalo, API Key của AI và chính sách bảng giá nội bộ.
* `package.json`: Danh mục thư viện phụ thuộc (`zca-js`, `@google/generative-ai`, `dotenv`).
