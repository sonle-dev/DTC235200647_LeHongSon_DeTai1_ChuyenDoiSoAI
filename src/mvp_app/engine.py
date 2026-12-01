"""
Lõi xử lý nghiệp vụ AI Sale & Marketing cho Doanh nghiệp SME.
Bao gồm:
- ETL đọc & chuẩn hóa dữ liệu từ Excel khảo sát
- Bảo mật Zero Trust: Ẩn danh hóa thông tin cá nhân (Data Masking)
- Chấm điểm Lead (Lead Scoring) kèm giải thích minh bạch (chống Black Box)
- Sinh kịch bản Sale 1-1 & Chuỗi Marketing Automation dựa trên kho tri thức RAG
- Phân tích vòng lặp khép kín Marketing -> Sale -> Tối ưu ngân sách Ads
"""

from __future__ import annotations

import json
import os
import re
import urllib.request
from pathlib import Path
from typing import Any

import openpyxl

ROOT_DIR = Path(__file__).resolve().parents[2]
EXCEL_PATH = ROOT_DIR / "Du_Lieu_Khao_Sat_MockData.xlsx"

RAG_KNOWLEDGE_BASE = {
    "company_name": "Giải pháp Chuyển đổi số SME",
    "package_price_vnd": 5_000_000,
    "price_display": "5.000.000 VNĐ/tháng",
    "payment_policy": "Hỗ trợ chia nhỏ thanh toán làm 2 kỳ linh hoạt, không phụ phí.",
    "guarantee": "Cam kết hoàn tiền 100% nếu không đạt KPI phản hồi dưới 2 phút sau 30 ngày thử nghiệm.",
    "team_discount": "Chiết khấu 15% cho doanh nghiệp đăng ký gói Team từ 3 tài khoản trở lên.",
    "trial_offer": "Tặng 14 ngày dùng thử miễn phí kèm kỹ thuật viên nạp dữ liệu mẫu 1-1.",
}


def mask_pii(text: str, phone: str = "") -> dict[str, str]:
    """Ẩn danh hóa SĐT và dữ liệu nhạy cảm trước khi gửi qua AI API (Data Masking)."""
    masked_text = re.sub(r"(0|\+84)\d{8,10}", "[SĐT_ĐÃ_CHE]", text or "")
    masked_text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "[EMAIL_ĐÃ_CHE]", masked_text)
    clean_phone = re.sub(r"\D", "", phone or "")
    if len(clean_phone) >= 7:
        masked_phone = f"{clean_phone[:4]}***{clean_phone[-3:]}"
    elif clean_phone:
        masked_phone = "***"
    else:
        masked_phone = "N/A"
    return {"masked_text": masked_text, "masked_phone": masked_phone}


def score_lead(need: str, channel: str, delay_minutes: int | float = 0) -> dict[str, Any]:
    """
    Chấm điểm tiềm năng (0-100) kèm danh sách lý do giải thích (Explainability chống Black Box).
    """
    text = (need or "").lower()
    score = 35
    reasons: list[str] = ["Điểm nền khách hàng chủ động để lại thông tin (+35)"]

    high_intent_keywords = [
        ("báo giá", 25, "Hỏi trực tiếp báo giá sản phẩm/dịch vụ (+25)"),
        ("doanh nghiệp", 20, "Nhu cầu cấp doanh nghiệp B2B quy mô lớn (+20)"),
        ("b2b", 20, "Khách hàng doanh nghiệp B2B (+20)"),
        ("gọi lại", 20, "Yêu cầu gọi lại tư vấn trực tiếp (+20)"),
        ("team", 15, "Quan tâm gói Team / nhiều nhân sự (+15)"),
        ("nhân sự", 15, "Có quy mô đội ngũ cụ thể (+15)"),
        ("công ty", 15, "Đại diện công ty tìm giải pháp (+15)"),
        ("demo", 15, "Muốn trải nghiệm/dùng thử demo (+15)"),
        ("crm", 10, "Tìm đúng giải pháp CRM/Chuyển đổi số (+10)"),
        ("chuyển đổi số", 10, "Đúng từ khóa trọng tâm giải pháp (+10)"),
    ]
    warm_keywords = [
        ("chi phí", 12, "Đang cân nhắc bài toán chi phí (+12)"),
        ("học phí", 12, "Quan tâm mức phí triển khai/đào tạo (+12)"),
        ("trả góp", 12, "Tìm hiểu chính sách thanh toán linh hoạt (+12)"),
        ("lộ trình", 10, "Cần tư vấn lộ trình phù hợp (+10)"),
        ("ưu đãi", 10, "Quan tâm chương trình ưu đãi (+10)"),
        ("tư vấn", 10, "Chủ động yêu cầu tư vấn (+10)"),
    ]
    cold_keywords = [
        ("tài liệu", -10, "Mới ở bước xin tài liệu tham khảo (-10)"),
        ("miễn phí", -10, "Đang tìm nội dung miễn phí (-10)"),
        ("hội thảo", -5, "Quan tâm sự kiện cộng đồng (-5)"),
    ]

    for kw, pts, reason in high_intent_keywords:
        if kw in text:
            score += pts
            reasons.append(reason)

    for kw, pts, reason in warm_keywords:
        if kw in text:
            score += pts
            reasons.append(reason)

    for kw, pts, reason in cold_keywords:
        if kw in text:
            score += pts
            reasons.append(reason)

    ch = (channel or "").lower()
    if "zalo" in ch:
        score += 12
        reasons.append("Kênh Zalo tương tác trực tiếp độ tin cậy cao (+12)")
    elif "website" in ch:
        score += 8
        reasons.append("Chủ động điền form trên Website (+8)")
    elif "facebook" in ch or "tiktok" in ch:
        score += 5
        reasons.append("Tiếp cận từ chiến dịch quảng cáo Social (+5)")

    score = max(10, min(98, score))

    if score >= 80:
        tier = "HOT"
        tier_label = "HOT LEAD (Ưu tiên gọi ngay < 3 phút)"
        action_channel = "Gọi điện + Zalo 1-1 ngay"
    elif score >= 55:
        tier = "WARM"
        tier_label = "WARM LEAD (Tư vấn + Nuôi dưỡng)"
        action_channel = "Zalo OA + Chuỗi Marketing 48h"
    else:
        tier = "COLD"
        tier_label = "COLD LEAD (Marketing Automation tự động)"
        action_channel = "Email / Zalo OA gửi Ebook tự động"

    return {
        "score": score,
        "tier": tier,
        "tier_label": tier_label,
        "action_channel": action_channel,
        "explainability": reasons,
        "delay_risk": "Cao (Nguy cơ mất khách)" if float(delay_minutes or 0) >= 60 else "Trung bình",
    }


def _call_gemini_if_configured(prompt: str) -> str | None:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
    payload = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return (
                data.get("candidates", [{}])[0]
                .get("content", {})
                .get("parts", [{}])[0]
                .get("text", "")
                .strip()
            ) or None
    except Exception:
        return None


def generate_sale_and_marketing_scripts(
    customer_name: str,
    masked_need: str,
    channel: str,
    scoring: dict[str, Any],
) -> dict[str, Any]:
    """
    Sinh kịch bản Sale 1-1 và chuỗi Marketing Automation dựa trên tri thức RAG nội bộ.
    Ưu tiên gọi Gemini API nếu có GEMINI_API_KEY; mặc định dùng bộ sinh chuẩn RAG để đảm bảo hoạt động offline.
    """
    tier = scoring["tier"]
    rag_context = json.dumps(RAG_KNOWLEDGE_BASE, ensure_ascii=False)

    prompt = (
        f"Bạn là Trợ lý AI Sale & Marketing. Chỉ dùng thông tin từ kho tri thức sau (RAG): {rag_context}.\n"
        f"Khách hàng: {customer_name}, kênh: {channel}, phân loại: {scoring['tier_label']}, "
        f"nhu cầu (đã ẩn danh): '{masked_need}'.\n"
        "Viết ngắn gọn 1 tin nhắn Zalo 2-3 câu đúng trọng tâm để chốt hẹn hoặc giải đáp thắc mắc."
    )
    llm_reply = _call_gemini_if_configured(prompt)

    if llm_reply:
        sale_script = llm_reply
        ai_source = "Google Gemini API (Live RAG)"
    else:
        ai_source = "AI Rule & RAG Engine (Offline Sandbox)"
        need_lower = masked_need.lower()
        if tier == "HOT":
            if "team" in need_lower or "nhân sự" in need_lower or "doanh nghiệp" in need_lower or "công ty" in need_lower:
                sale_script = (
                    f"Dạ em chào {customer_name}! Em đã tiếp nhận nhu cầu triển khai giải pháp cho đội ngũ bên mình. "
                    f"Hiện gói chuẩn là {RAG_KNOWLEDGE_BASE['price_display']} và đang có chính sách {RAG_KNOWLEDGE_BASE['team_discount']} "
                    f"Em xin phép gọi 3 phút gửi Case Study thực tế và mở tài khoản demo ngay cho mình nhé ạ!"
                )
            else:
                sale_script = (
                    f"Dạ em chào {customer_name}! Bên em gửi mình thông tin gói giải pháp {RAG_KNOWLEDGE_BASE['price_display']} "
                    f"({RAG_KNOWLEDGE_BASE['guarantee']}). Em xin phép gửi link dùng thử 14 ngày kèm hướng dẫn qua đây để mình trải nghiệm ngay nhé ạ!"
                )
        elif tier == "WARM":
            sale_script = (
                f"Dạ em chào {customer_name}, em hiểu mình đang cân nhắc kỹ về chi phí và lộ trình phù hợp. "
                f"Bên em có gói {RAG_KNOWLEDGE_BASE['price_display']} kèm chính sách: {RAG_KNOWLEDGE_BASE['payment_policy']} "
                f"Ngoài ra mình được {RAG_KNOWLEDGE_BASE['trial_offer']} trước khi quyết định ạ."
            )
        else:
            sale_script = (
                f"Chào {customer_name}, hệ thống đã gửi bộ tài liệu hướng dẫn chuẩn hóa quy trình qua {channel}. "
                f"Bạn có thể xem trước mục Case Study tối ưu chi phí Sale & Marketing bên trong nhé!"
            )

    # Chuỗi Marketing Automation cho nhóm chưa chốt ngay (Warm/Cold)
    if tier == "HOT":
        marketing_sequence = [
            "Ngay lập tức (0 phút): Đẩy thông báo khẩn cho Sale gọi điện chốt lịch Demo.",
            "Nếu chưa nghe máy (+4 giờ): Zalo OA tự động gửi Case Study 2 trang cùng ngành.",
            "Ngày 2: Gửi mã dùng thử 14 ngày giới hạn trong tuần.",
        ]
    elif tier == "WARM":
        marketing_sequence = [
            "Ngày 2 (48h): Zalo OA tự động gửi bằng chứng thực tế (Social Proof) doanh nghiệp SME tương tự.",
            "Ngày 5: Gửi ưu đãi dùng thử 14 ngày kèm hỗ trợ cài đặt dữ liệu mẫu 1-1.",
            "Ngày 10: Mời tham gia Webinar trực tuyến chia sẻ kinh nghiệm thực chiến.",
        ]
    else:
        marketing_sequence = [
            "0 phút: Bot gửi tự động Ebook + hướng dẫn đọc nhanh chương trọng tâm.",
            "Ngày 3: Gửi mẫu Google Sheet quản lý khách hàng miễn phí (Value-First).",
            "Ngày 7: Mời tham gia Workshop miễn phí để chuyển dịch từ Cold sang Warm.",
        ]

    return {
        "ai_source": ai_source,
        "sale_script": sale_script,
        "marketing_sequence": marketing_sequence,
    }


def load_survey_leads() -> list[dict[str, Any]]:
    """Đọc 20 khách hàng khảo sát từ Du_Lieu_Khao_Sat_MockData.xlsx và chạy qua lõi AI."""
    if not EXCEL_PATH.exists():
        return []

    wb = openpyxl.load_workbook(EXCEL_PATH, data_only=True)
    ws = wb["KhaoSat_HienTrang"]
    leads: list[dict[str, Any]] = []

    for row in ws.iter_rows(min_row=5, values_only=True):
        if not row or row[0] is None or not isinstance(row[0], (int, float)):
            continue
        stt, ma_kh, kenh, nhu_cau, gio_gui, gio_rep, do_tre, trang_thai, diem_nghen = row[:9]
        delay_val = float(do_tre or 0)
        masked = mask_pii(str(nhu_cau or ""))
        scoring = score_lead(masked["masked_text"], str(kenh or ""), delay_val)
        scripts = generate_sale_and_marketing_scripts(str(ma_kh), masked["masked_text"], str(kenh or ""), scoring)

        leads.append({
            "stt": int(stt),
            "ma_kh": str(ma_kh),
            "kenh": str(kenh),
            "nhu_cau": str(nhu_cau),
            "gio_gui": str(gio_gui),
            "gio_rep": str(gio_rep),
            "do_tre_phut": int(delay_val),
            "trang_thai_cu": str(trang_thai),
            "diem_nghen": str(diem_nghen),
            "ai_score": scoring["score"],
            "ai_tier": scoring["tier"],
            "ai_tier_label": scoring["tier_label"],
            "explainability": scoring["explainability"],
            "action_channel": scoring["action_channel"],
            "sale_script": scripts["sale_script"],
            "marketing_sequence": scripts["marketing_sequence"],
        })
    return leads


def compute_marketing_closed_loop(leads: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Phân tích hiệu quả từng kênh quảng cáo để báo ngược về cho Marketing (Closed-loop)."""
    channels: dict[str, dict[str, Any]] = {}
    for lead in leads:
        ch = lead["kenh"]
        if ch not in channels:
            channels[ch] = {
                "channel": ch,
                "total_leads": 0,
                "hot_count": 0,
                "warm_count": 0,
                "cold_count": 0,
                "total_delay": 0,
                "dropped_or_lost": 0,
            }
        bucket = channels[ch]
        bucket["total_leads"] += 1
        bucket["total_delay"] += lead["do_tre_phut"]
        if lead["ai_tier"] == "HOT":
            bucket["hot_count"] += 1
        elif lead["ai_tier"] == "WARM":
            bucket["warm_count"] += 1
        else:
            bucket["cold_count"] += 1

        old_status = (lead["trang_thai_cu"] + " " + lead["diem_nghen"]).lower()
        if any(k in old_status for k in ("mất", "sót", "thất thoát", "không phản hồi", "không dùng thử")):
            bucket["dropped_or_lost"] += 1

    result = []
    for ch, b in channels.items():
        n = b["total_leads"]
        hot_rate = round((b["hot_count"] / n) * 100, 1) if n else 0.0
        avg_delay = round(b["total_delay"] / n, 1) if n else 0.0
        if hot_rate >= 50:
            recommendation = "Tăng ngân sách Ads (+25%) – Kênh ra khách nóng chất lượng cao"
        elif b["dropped_or_lost"] >= 2:
            recommendation = "Ưu tiên gắn Webhook/Bot ngay – Kênh có Lead tốt nhưng đang bị bỏ sót"
        else:
            recommendation = "Giữ ngân sách & bật chuỗi Marketing Automation nuôi dưỡng Warm/Cold"
        result.append({
            **b,
            "hot_rate_pct": hot_rate,
            "avg_delay_min": avg_delay,
            "marketing_recommendation": recommendation,
        })

    return sorted(result, key=lambda x: x["hot_rate_pct"], reverse=True)


def compute_roi(
    ad_budget: float = 40_000_000,
    cpl: float = 100_000,
    cr_old_pct: float = 5.0,
    cr_new_pct: float = 9.0,
    deal_value: float = 5_000_000,
    tech_cost: float = 5_000_000,
    contingency_pct: float = 15.0,
) -> dict[str, Any]:
    """Tính toán bài toán tài chính ROI và ngưỡng Scale/Pivot/Terminate."""
    leads_count = int(ad_budget // max(1, cpl))
    deals_old = round(leads_count * (cr_old_pct / 100.0))
    deals_new = round(leads_count * (cr_new_pct / 100.0))
    rev_old = deals_old * deal_value
    rev_new = deals_new * deal_value
    rev_delta = rev_new - rev_old
    net_profit = rev_delta - tech_cost
    roi_pct = round((net_profit / max(1, tech_cost)) * 100, 1)
    cac_old = round(ad_budget / max(1, deals_old))
    cac_new = round(ad_budget / max(1, deals_new))
    contingency_fund = round(tech_cost * (contingency_pct / 100.0))

    if roi_pct >= 200 and (cr_new_pct - cr_old_pct) >= 2.0:
        lifecycle_gate = "SCALE (Mở rộng toàn phòng Sale & Marketing)"
    elif net_profit > 0:
        lifecycle_gate = "PIVOT (Điều chỉnh Prompt & trọng số Lead Score)"
    else:
        lifecycle_gate = "TERMINATE (Tạm dừng cắt lỗ có kiểm soát)"

    return {
        "leads_count": leads_count,
        "deals_old": deals_old,
        "deals_new": deals_new,
        "extra_deals": deals_new - deals_old,
        "rev_old": rev_old,
        "rev_new": rev_new,
        "rev_delta": rev_delta,
        "tech_cost": tech_cost,
        "contingency_fund": contingency_fund,
        "net_profit": net_profit,
        "roi_pct": roi_pct,
        "cac_old": cac_old,
        "cac_new": cac_new,
        "lifecycle_gate": lifecycle_gate,
    }
