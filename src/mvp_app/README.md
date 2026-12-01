# HỆ THỐNG THỰC CHIẾN AI SALE & MARKETING ENGINE (SME)

Phiên bản vận hành thực tế cho **Đề tài số 1 (Lê Hồng Sơn - DTC235200647 - ICTU)**.

## Tính năng thực chiến đã triển khai
1. **Cơ sở dữ liệu SQLite bền vững (`db.py`):** Lưu trữ `leads`, `messages` (chat đa lượt), `knowledge_base` (RAG), `followups` (Marketing Drip), `feedback_logs` và `settings` tại `src/mvp_app/data/sme_ai.db`.
2. **Tích hợp AI đa nhà cung cấp + RAG động (`engine.py`):** Hỗ trợ **Google Gemini API** và **OpenAI-Compatible API** (OpenAI, DeepSeek, Groq, Ollama local) thông qua tab **5. Kết nối Thật** trên giao diện.
3. **Webhook & Widget nhúng thật (`app.py`):**
   - `POST /webhooks/website` & `GET /widget.js`: Nhúng khung chat AI trực tiếp lên bất kỳ Website/Landing Page nào.
   - `POST /webhooks/zalo-oa`: Webhook Zalo OA v3 + tự động gửi tin nhắn phản hồi qua `openapi.zalo.me`.
   - `GET/POST /webhooks/facebook`: Xác thực & phản hồi Messenger qua Meta Graph API.
   - `POST /webhooks/zalo-personal`: Cầu nối nhận tin nhắn thật từ `src/zalo_personal_bot/zalo_live_bridge.js`.
4. **Background Marketing Drip Scheduler & Xuất Excel thật:** Worker chạy ngầm mỗi 30 giây tự động gửi chăm sóc Warm/Cold đến hạn (tự hủy nếu Sale bấm `Chốt đơn`) và hỗ trợ xuất báo cáo `.xlsx` trực tiếp tại `/api/export/excel`.

## Khởi chạy vận hành thực tế
```bash
python src/mvp_app/app.py
```
Truy cập bảng điều khiển tại: `http://127.0.0.1:8000`
