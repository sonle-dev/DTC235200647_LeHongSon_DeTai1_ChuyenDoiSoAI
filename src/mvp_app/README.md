# MVP DEMO WEB APP: AI COPILOT TỐI ƯU SALE & MARKETING

Ứng dụng demo thực tế cho **Đề tài số 1 (Lê Hồng Sơn - DTC235200647 - ICTU)**.

## Tính năng tích hợp trong bản MVP
1. **Tổng quan & Báo cáo ngược Marketing (Closed-Loop):** Đọc trực tiếp dữ liệu từ `Du_Lieu_Khao_Sat_MockData.xlsx`, thống kê độ trễ cũ và đề xuất tối ưu ngân sách Ads theo từng kênh (Zalo OA, Facebook Ads, Website Form, TikTok).
2. **Sale Copilot & Lead Scoring minh bạch (Chống Black Box):** Chấm điểm `HOT / WARM / COLD` kèm lý do cụ thể từng yếu tố cộng/trừ điểm, sinh kịch bản Sale 1-1 và chuỗi Marketing Automation.
3. **Demo trực tiếp + Bảo mật Zero Trust (Data Masking):** Ẩn danh hóa số điện thoại/email trước khi gửi sang AI API (hỗ trợ cả Google Gemini API thật qua biến môi trường `GEMINI_API_KEY` lẫn chế độ Offline Sandbox).
4. **Tính toán ROI & Vòng lặp phản hồi 24h (Closing the Loop):** Tự động tính lợi nhuận ròng, tỷ suất ROI, ngưỡng `Scale / Pivot / Terminate` và cảnh báo nếu tỷ lệ Sale duyệt kịch bản giảm dưới 60%.

## Cách chạy trên máy tính
```bash
python src/mvp_app/app.py
```
Sau đó mở trình duyệt tại: `http://127.0.0.1:8000`
