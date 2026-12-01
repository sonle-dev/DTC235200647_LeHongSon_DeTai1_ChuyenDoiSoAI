# ZALO PERSONAL LIVE BRIDGE (`zca-js` -> AI ENGINE)

Module cầu nối thời gian thực kết nối tài khoản **Zalo Cá nhân** của nhân viên Sale trực tiếp với hệ thống AI Backend tại `http://127.0.0.1:8000/webhooks/zalo-personal`.

## Cách chạy thực chiến (3 bước)
1. Cài đặt thư viện (đã cài sẵn `zca-js`):
   ```bash
   cd src/zalo_personal_bot
   npm install
   ```
2. Tạo file cấu hình phiên đăng nhập:
   - Sao chép `zalo_session.example.json` thành `zalo_session.json` (file này đã được `.gitignore` để bảo mật tài khoản).
   - Đăng nhập `chat.zalo.me` trên trình duyệt, lấy `imei`, `userAgent` và `cookie` (hoặc xuất JSON bằng J2TEAM Cookies) điền vào `zalo_session.json`.
3. Chạy song song 2 cửa sổ:
   - Cửa sổ 1 (Backend AI & Dashboard): `python src/mvp_app/app.py`
   - Cửa sổ 2 (Zalo Live Bridge): `node src/zalo_personal_bot/zalo_live_bridge.js`

Khi khách nhắn tin 1-1 vào Zalo của bạn, Bridge tự động chuyển sang AI phân loại, lưu lịch sử vào SQLite, tạo độ trễ người thật 2,2–4 giây và gửi câu trả lời RAG qua Zalo.
