# DỰ ÁN CHUYỂN ĐỔI SỐ DOANH NGHIỆP: HỆ THỐNG TRÍ TUỆ NHÂN TẠO (AI) TỐI ƯU HÓA SALE & MARKETING

> **Học phần:** Chuyển đổi số (Digital Transformation) - Khoa CNTT, Đại học CNTT & Truyền thông (ICTU)  
> **Đề tài số 1:** Nghiên cứu giải pháp triển khai Trí tuệ Nhân tạo (AI) thúc đẩy chuyển đổi số doanh nghiệp  
> **Chủ nhiệm đề tài (Leader):** Lê Hồng Sơn – MSV: DTC235200647 – Lớp: CNTT K22B  
> **Giảng viên hướng dẫn:** TS. Nguyễn Hải Minh – ThS. Mai Văn Hoàn  

---

## 📌 TỔNG QUAN DỰ ÁN (EXECUTIVE SUMMARY)

Dự án tập trung giải quyết bài toán cốt lõi của các **Doanh nghiệp vừa và nhỏ (SME)** tại Việt Nam: **Ngăn chặn tình trạng rò rỉ dòng tiền từ chi phí tiếp thị (Marketing Ad Waste) và giải phóng năng suất lao động của đội ngũ bán hàng (Sale)** bằng cách triển khai Trợ lý AI phân tích dữ liệu nội bộ và tự động hóa quy trình tiếp cận khách hàng.

### 🎯 3 Kết quả đột phá định lượng:
1. **Rút ngắn thời gian phản hồi (First Response Time):** Từ trung bình **65 phút xuống dưới 2 phút (24/7)**.
2. **Triệt tiêu thất thoát khách (Lead Drop Rate):** Từ **25% về 0%**.
3. **Hiệu quả đầu tư (Financial ROI):** Chi phí công nghệ **5.000.000 VNĐ/tháng**, tạo thêm **16 hợp đồng**, mang về **75.000.000 VNĐ tiền lãi ròng/tháng** $\rightarrow$ **ROI đạt 1.500%**, hoàn vốn ngay trong tháng đầu tiên.

---

## 🏗️ KIẾN TRÚC GIẢI PHÁP 4 TẦNG (SYSTEM ARCHITECTURE)

```
[ TẦNG 1: THU THẬP ĐA KÊNH ] (Omnichannel Ingestion)
  ├── Website Form / Landing Page (Webhooks)
  ├── Facebook Fanpage / Ads Lead Form (Graph API)
  └── Zalo OA / Zalo Cá nhân (Zalo API)
             │
             ▼
[ TẦNG 2: QUẢN TRỊ DỮ LIỆU TẬP TRUNG ] (Data Pipeline & Governance)
  ├── ETL Pipeline: Khử trùng số điện thoại, làm sạch dữ liệu rác
  ├── PostgreSQL / NoSQL Database (Single Source of Truth)
  └── Bảo mật Zero Trust & Ẩn danh hóa dữ liệu (Data Masking)
             │
             ▼
[ TẦNG 3: LÕI PHÂN TÍCH TRÍ TUỆ NHÂN TẠO ] (AI Core Engine)
  ├── Supervised Learning: Thuật toán Chấm điểm Lead (Hot / Warm / Cold)
  ├── LLM & Generative AI: Động cơ sinh kịch bản tư vấn theo ngữ cảnh
  └── RAG (Retrieval-Augmented Generation): Khóa tri thức nội bộ chống ảo giác
             │
             ▼
[ TẦNG 4: TÁC NGHIỆP & RA QUYẾT ĐỊNH ] (Application & Analytics)
  ├── AI Copilot cho Sale: Gợi ý câu trả lời sẵn trong 10 giây
  ├── Marketing Automation: Chuỗi tin nhắn tự động nuôi dưỡng khách Warm/Cold
  └── Executive Real-time Dashboard: Giám sát doanh thu và dòng tiền (Power BI)
```

---

## 🚀 TẦM NHÌN CHIẾN LƯỢC 3 NĂM (2026 - 2028)

* **Giai đoạn 1 (2026) - Số hóa & Tối ưu hóa (Efficiency & Recovery):** Khắc phục điểm nghẽn phản hồi chậm, chống rơi rụng khách, chuẩn hóa kho dữ liệu, tạo Quick Wins với ROI 1.500%.
* **Giai đoạn 2 (2027) - Trí tuệ Dự đoán (Predictive Intelligence):** Ứng dụng Machine Learning dự báo dòng tiền 30 ngày (sai số < 5%), phân tích nguy cơ khách rời bỏ (Churn Prediction) và tối ưu giá trị trọn đời (CLV).
* **Giai đoạn 3 (2028) - Doanh nghiệp Tự chủ (Autonomous Enterprise):** Nâng cấp Voice AI Agent (gọi điện thoại tự nhiên như người thật) và đóng gói giải pháp thành phần mềm SaaS thương mại hóa cho các SME khác.

---

## 👥 CƠ CẤU VAI TRÒ NHÓM 7 THÀNH VIÊN

| STT | Họ và Tên | Mã Sinh Viên | Vị trí phân công | Vai trò chuyên môn trong dự án |
| :---: | :--- | :---: | :---: | :--- |
| 1 | **Lê Hồng Sơn** | DTC235200647 | **Leader** | Quản lý dự án (Project Manager) & Kiến trúc giải pháp, Phân tích tài chính ROI |
| 2 | **Lưu Thị Khánh Ly** | DTC235200483 | **Thư ký** | Kỹ sư Quản trị Dữ liệu (Data Engineer), quản lý bộ dữ liệu & biên tập báo cáo |
| 3 | **Đoàn Thị Lệ Duyên** | DTC235200144 | **Ủy viên** | Chuyên viên BA (Khảo sát hiện trạng, phân tích 4 điểm nghẽn, vẽ quy trình mới) |
| 4 | **Vũ Gia Bảo Anh** | DTC235200043 | **Ủy viên** | Kỹ sư AI & Prompting (mô hình Lead Scoring, kịch bản tư vấn, kỹ thuật RAG) |
| 5 | **Nguyễn Thanh Tùng** | DTC235200811 | **Ủy viên** | Kỹ sư Cloud & Tích hợp API (kiến trúc Microservices 4 tầng, tối ưu chi phí PaaS) |
| 6 | **Sầm Duy Khánh** | DTC235200401 | **Ủy viên** | Chuyên viên Bảo mật thông tin (mô hình Zero Trust, Data Masking, kiểm soát rủi ro) |
| 7 | **Ngô Thị Sinh** | DTC235200645 | **Uỷ viên** | Thiết kế Trải nghiệm (UI/UX), hoàn thiện Slide thuyết trình Business Pitching |

---

## 📂 CẤU TRÚC THƯ MỤC DỰ ÁN

```
├── README.md                                          # Tổng quan điều hành dự án
├── docs/
│   ├── 00_Ho_So_Chinh_Thuc_Nhom.md                    # Hồ sơ gốc: Đề tài, SWOT & 7 thành viên trên Sheet
│   ├── 01_De_Cuong_Du_An_Chuyen_Doi_So.md             # Toàn văn báo cáo 8 phần chuẩn ICTU
│   ├── 02_Tam_Nhin_Va_Lo_Trinh_3_Nam_2026_2028.md     # Chiến lược chuyển đổi số dài hạn
│   ├── 03_Bo_Kich_Ban_Sale_Va_Marketing_Tu_Dong.md    # Kịch bản tư vấn & nuôi dưỡng Lead của AI
│   ├── 04_Cam_Nang_Van_Dap_Va_Can_Cu_Khoa_Hoc.md      # Hướng dẫn bảo vệ & tra cứu nguồn số liệu
│   ├── 05_Bao_Cao_Bai_8_Do_Luong_Va_HocTapLienTuc.md  # Báo cáo chuyên đề Bài 8 áp dụng cho dự án
│   └── 06_Bao_Cao_Bai_9_Moi_Truong_Lam_Viec_Hien_Dai_Va_Thuyet_Trinh.md # Báo cáo Bài 9 & Kịch bản 10 phút
├── BaoCao_ChinhThuc_Nhom_LeHongSon_DTC235200647.docx     # File Word đề cương tổng hợp 8 phần
├── BaoCao_Bai8_DoLuong_Va_HocTapLienTuc_Nhom7Nguoi.docx  # File Word báo cáo riêng cho Bài 8
├── BaoCao_Bai9_MoiTruongLamViecHienDai_Nhom7Nguoi.docx   # File Word báo cáo riêng cho Bài 9
├── Slide_ThuyetTrinh_DeTai1_SaleMarketingAI.pptx         # Bộ 11 Slide thuyết trình Business Pitching (10 phút)
├── Du_Lieu_Khao_Sat_MockData.xlsx                        # File Excel dữ liệu đối chứng thực tế
└── src/
    ├── mvp_app/                                       # Hệ thống thực chiến AI Sale & Marketing (FastAPI + SQLite)
    │   ├── app.py                                     # REST API, Webhooks (Zalo/FB/Web) & Drip Scheduler
    │   ├── db.py                                      # Tầng lưu trữ SQLite & Gắn nhãn tài khoản AI
    │   ├── engine.py                                  # Lõi Data Masking, Lead Scoring, RAG & ROI
    │   ├── static/index.html                          # Bảng điều khiển 5 tab trực quan
    │   └── tests/test_mvp.py                          # Kiểm thử tự động (4/4 passed)
    └── zalo_personal_bot/                             # Cầu nối Zalo Cá nhân WebSocket (zca-js)
        ├── zalo_live_bridge.js                        # Bridge 24/7 hỗ trợ gắn nhãn #ai / #stop
        ├── zalo_session.example.json                  # Cấu hình imei + cookie mẫu
        ├── zalo_ai_service.js                         # Sandbox module mẫu
        ├── package.json                               # Định nghĩa module
        └── README.md                                  # Hướng dẫn kết nối Zalo Cá nhân
```
