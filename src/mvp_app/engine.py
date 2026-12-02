"""
Lõi xử lý AI & Nghiệp vụ Sale/Marketing thực chiến (Production Engine).
- Bảo mật Zero Trust: Ẩn danh hóa SĐT, email trước khi gửi qua API AI (Data Masking)
- Chấm điểm Lead (0-100) kèm giải thích minh bạch (chống Black Box)
- RAG động từ bảng knowledge_base trong SQLite + Lịch sử hội thoại đa lượt
- Hỗ trợ Google Gemini API & OpenAI-Compatible API (hoặc Offline Sandbox Fallback)
- Phân tích vòng lặp khép kín Marketing -> Sale dựa trên đơn chốt thật
"""

from __future__ import annotations

import json
import os
import re
import urllib.request
from typing import Any


DEFAULT_KB_SUMMARY = {
    "package_price_vnd": 5_000_000,
    "price_display": "5.000.000 VNĐ/tháng",
    "payment_policy": "Hỗ trợ chia nhỏ thanh toán làm 2 kỳ linh hoạt, không phụ phí.",
    "guarantee": "Cam kết hoàn tiền 100% nếu không đạt KPI phản hồi dưới 2 phút sau 30 ngày thử nghiệm.",
    "team_discount": "Chiết khấu 15% cho doanh nghiệp đăng ký gói Team từ 3 tài khoản trở lên.",
    "trial_offer": "Tặng 14 ngày dùng thử miễn phí kèm kỹ thuật viên nạp dữ liệu mẫu 1-1.",
}


def mask_pii(text: str, phone: str = "") -> dict[str, str]:
    """Ẩn danh hóa SĐT và email trước khi gửi qua API AI bên thứ ba (Data Masking)."""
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


def score_lead(need: str, channel: str, delay_minutes: float = 0) -> dict[str, Any]:
    """Chấm điểm tiềm năng (0-100) kèm lý do giải thích từng tiêu chí (Explainability)."""
    text = (need or "").lower()
    score = 35
    reasons: list[str] = ["Điểm nền khách hàng chủ động tương tác (+35)"]

    high_intent = [
        ("xin giá", 25, "Hỏi trực tiếp xin giá sản phẩm/dịch vụ (+25)"),
        ("báo giá", 25, "Hỏi trực tiếp báo giá sản phẩm/dịch vụ (+25)"),
        ("bao nhiêu", 20, "Hỏi giá cụ thể (+20)"),
        ("giá", 20, "Quan tâm trực tiếp đến giá bán (+20)"),
        ("doanh nghiệp", 20, "Nhu cầu cấp doanh nghiệp B2B (+20)"),
        ("b2b", 20, "Khách hàng doanh nghiệp B2B (+20)"),
        ("gọi lại", 20, "Yêu cầu gọi lại tư vấn trực tiếp (+20)"),
        ("team", 15, "Quan tâm gói Team / nhiều nhân sự (+15)"),
        ("nhân sự", 15, "Có quy mô đội ngũ cụ thể (+15)"),
        ("công ty", 15, "Đại diện công ty tìm giải pháp (+15)"),
        ("demo", 15, "Muốn trải nghiệm/dùng thử demo (+15)"),
        ("crm", 10, "Tìm đúng giải pháp CRM/Chuyển đổi số (+10)"),
        ("chuyển đổi số", 10, "Đúng từ khóa trọng tâm giải pháp (+10)"),
        ("sản phẩm", 10, "Hỏi thông tin sản phẩm (+10)"),
        ("dịch vụ", 10, "Hỏi thông tin dịch vụ (+10)"),
        ("đăng ký", 25, "Muốn đăng ký sử dụng dịch vụ (+25)"),
        ("tính năng", 15, "Tìm hiểu chi tiết tính năng (+15)"),
        ("dùng thử", 20, "Muốn trải nghiệm dùng thử (+20)"),
        ("gói", 12, "Hỏi thông tin gói dịch vụ (+12)"),
        ("mua", 15, "Có ý định mua hàng rõ rệt (+15)"),
    ]
    warm_intent = [
        ("chi phí", 12, "Đang cân nhắc bài toán chi phí (+12)"),
        ("học phí", 12, "Quan tâm mức phí (+12)"),
        ("trả góp", 12, "Tìm hiểu chính sách thanh toán linh hoạt (+12)"),
        ("lộ trình", 10, "Cần tư vấn lộ trình phù hợp (+10)"),
        ("ưu đãi", 10, "Quan tâm chương trình ưu đãi (+10)"),
        ("tư vấn", 10, "Chủ động yêu cầu tư vấn (+10)"),
    ]
    cold_intent = [
        ("tài liệu", -10, "Mới ở bước xin tài liệu tham khảo (-10)"),
        ("miễn phí", -10, "Đang tìm nội dung miễn phí (-10)"),
        ("hội thảo", -5, "Quan tâm sự kiện cộng đồng (-5)"),
    ]

    for kw, pts, reason in high_intent:
        if kw in text:
            score += pts
            reasons.append(reason)
    for kw, pts, reason in warm_intent:
        if kw in text:
            score += pts
            reasons.append(reason)
    for kw, pts, reason in cold_intent:
        if kw in text:
            score += pts
            reasons.append(reason)

    ch = (channel or "").lower()
    if "zalo" in ch:
        score += 12
        reasons.append("Kênh Zalo tương tác trực tiếp độ tin cậy cao (+12)")
    elif "website" in ch:
        score += 8
        reasons.append("Chủ động điền form/chat trên Website (+8)")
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
        "delay_risk": "Cao (Nguy cơ mất khách)" if float(delay_minutes or 0) >= 60 else "Thấp",
    }


def retrieve_relevant_kb(query: str, kb_items: list[dict[str, Any]] | None) -> str:
    """Truy xuất tri thức nội bộ (RAG) từ SQLite knowledge_base khớp với câu hỏi khách hàng."""
    if not kb_items:
        return json.dumps(DEFAULT_KB_SUMMARY, ensure_ascii=False)

    q_words = set(re.findall(r"\w+", (query or "").lower()))
    scored = []
    for item in kb_items:
        text_blob = f"{item.get('title', '')} {item.get('category', '')} {item.get('content', '')}".lower()
        item_words = set(re.findall(r"\w+", text_blob))
        overlap = len(q_words & item_words)
        scored.append((overlap, item))

    scored.sort(key=lambda x: x[0], reverse=True)
    top_items = [x[1] for x in scored[:5]]
    lines = []
    for it in top_items:
        price_str = f" | Giá: {it['price_vnd']:,} VNĐ" if it.get("price_vnd") else ""
        lines.append(f"- [{it.get('category', 'SP')}] {it.get('title')}{price_str}: {it.get('content')}")
    return "\n".join(lines)


def _call_llm(prompt: str, settings: dict[str, str] | None = None) -> tuple[str | None, str]:
    """Gọi LLM thật (Gemini hoặc OpenAI-compatible). Trả về (text, provider_label_or_error)."""
    cfg = settings or {}
    provider = (cfg.get("ai_provider") or "gemini").lower()
    model = (cfg.get("ai_model") or "gemini-2.0-flash").strip()

    gemini_key = (cfg.get("gemini_api_key") or os.getenv("GEMINI_API_KEY") or "").strip()
    openai_key = (cfg.get("openai_api_key") or os.getenv("OPENAI_API_KEY") or "").strip()
    openai_base = (cfg.get("openai_base_url") or os.getenv("OPENAI_BASE_URL") or "https://api.openai.com/v1").rstrip("/")
    last_err = ""

    if provider == "gemini" and gemini_key:
        deprecated_models = {"gemini-2.0-flash", "gemini-2.5-flash", "gemini-2.5-flash-lite"}
        if model in deprecated_models or not model:
            candidate_models = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]
        else:
            candidate_models = list(dict.fromkeys([model, "gemini-3.5-flash-lite", "gemini-3.8-flash"]))

        for m in candidate_models:
            # Ưu tiên Google Generative Language API (hỗ trợ cả AIzaSy... lẫn khóa AQ.*)
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
            payload = json.dumps({
                "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.45},
            }).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=payload,
                headers={"Content-Type": "application/json", "x-goog-api-key": gemini_key},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    txt = (
                        data.get("candidates", [{}])[0]
                        .get("content", {})
                        .get("parts", [{}])[0]
                        .get("text", "")
                        .strip()
                    )
                    if txt:
                        return txt, f"Google Gemini API ({m} • LIVE RAG)"
            except Exception as err:
                last_err = str(err)
                print(f"[LLM GEMINI ERROR ({m})] {err}")

        if gemini_key.startswith("AQ."):
            # Dự phòng Vertex AI Express Mode nếu key thuộc Vertex Express thuần
            for m in candidate_models:
                url = f"https://aiplatform.googleapis.com/v1/publishers/google/models/{m}:generateContent?key={gemini_key}"
                payload = json.dumps({"contents": [{"role": "user", "parts": [{"text": prompt}]}]}).encode("utf-8")
                req = urllib.request.Request(
                    url,
                    data=payload,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                try:
                    with urllib.request.urlopen(req, timeout=15) as resp:
                        data = json.loads(resp.read().decode("utf-8"))
                        txt = (
                            data.get("candidates", [{}])[0]
                            .get("content", {})
                            .get("parts", [{}])[0]
                            .get("text", "")
                            .strip()
                        )
                        if txt:
                            return txt, f"Google Gemini Express API ({m} • LIVE RAG)"
                except Exception as err:
                    last_err = str(err)
                    print(f"[LLM GEMINI EXPRESS ERROR ({m})] {err}")

    if openai_key:
        use_model = model if provider != "gemini" else "gpt-4o-mini"
        url = f"{openai_base}/chat/completions"
        payload = json.dumps({
            "model": use_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.4,
        }).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {openai_key}"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                txt = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
                if txt:
                    return txt, f"OpenAI-Compatible API ({use_model} • LIVE RAG)"
        except Exception as err:
            last_err = str(err)
            print(f"[LLM OPENAI ERROR] {err}")

    if last_err:
        return None, f"Offline Fallback (Lỗi LLM: {last_err})"
    return None, "AI Rule & RAG Engine (Chưa có API Key - Chế độ Offline)"


def generate_sale_and_marketing_scripts(
    customer_name: str,
    masked_need: str,
    channel: str,
    scoring: dict[str, Any],
    kb_items: list[dict[str, Any]] | None = None,
    history: list[dict[str, Any]] | None = None,
    settings: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Sinh kịch bản phản hồi đa lượt dựa trên RAG nội bộ và lịch sử hội thoại."""
    tier = scoring["tier"]
    rag_text = retrieve_relevant_kb(masked_need, kb_items)
    history_lines = ""
    if history:
        recent = history[-6:]
        history_lines = "\nLịch sử hội thoại gần đây:\n" + "\n".join(
            f"- {m['sender']}: {mask_pii(m['content'])['masked_text']}" for m in recent
        )

    prompt = (
        "Bạn là Chuyên viên Tư vấn Bán hàng (AI Sales Copilot) của doanh nghiệp.\n"
        "QUY TẮC BẮT BUỘC (RAG): Chỉ sử dụng đúng thông tin sản phẩm, giá cả và chính sách trong kho tri thức dưới đây. "
        "Tuyệt đối không tự bịa thêm giá hoặc khuyến mãi ngoài danh sách.\n"
        f"KHO TRI THỨC NỘI BỘ:\n{rag_text}\n"
        f"{history_lines}\n\n"
        f"Thông tin khách hàng hiện tại: Tên={customer_name}, Kênh={channel}, Phân loại={scoring['tier_label']}.\n"
        f"Tin nhắn mới nhất (đã ẩn danh PII): \"{masked_need}\"\n"
        "Hãy viết 1 tin nhắn phản hồi tự nhiên theo đúng ngữ cảnh cuộc trò chuyện bằng tiếng Việt (2-4 câu, xưng em/bên em, gọi anh/chị). "
        "Nếu đã trò chuyện trước đó thì đi thẳng vào giải đáp câu hỏi mới nhất, không lặp lại lời chào rập khuôn. "
        "QUAN TRỌNG: Nếu tin nhắn mới nhất chỉ là câu tán gẫu hoặc hỏi thăm việc riêng hoàn toàn không liên quan tới sản phẩm/dịch vụ (VD: rủ đi học, đi chơi, kêu mệt), hãy đáp lại lịch sự, thân thiện 1-2 câu đúng ngữ cảnh câu nói đó, KHÔNG gượng ép lái sang dùng thử hay bán hàng."
    )

    llm_reply, ai_source = _call_llm(prompt, settings=settings)

    if llm_reply:
        sale_script = llm_reply
    else:
        need_lower = masked_need.lower()
        best_item = None
        if kb_items:
            q_words = set(re.findall(r"\w+", need_lower))
            best_score = -1
            for item in kb_items:
                blob = f"{item.get('title', '')} {item.get('category', '')} {item.get('content', '')}".lower()
                overlap = len(q_words & set(re.findall(r"\w+", blob)))
                if overlap > best_score:
                    best_score = overlap
                    best_item = item

        price_hint = "5.000.000 VNĐ/tháng"
        if kb_items:
            priced = [x for x in kb_items if x.get("price_vnd", 0) > 0]
            target = best_item if (best_item and best_item.get("price_vnd", 0) > 0) else (priced[0] if priced else None)
            if target:
                price_hint = f"{target['title']} ({target['price_vnd']:,} VNĐ)"

        if any(k in need_lower for k in ("dễ sử dụng", "dễ dùng", "khó không", "sử dụng", "giao diện")):
            sale_script = (
                f"Dạ rất dễ sử dụng ạ {customer_name}! Giao diện hoàn toàn bằng tiếng Việt trực quan, thao tác chỉ 1-2 nút bấm và bên em có kỹ thuật viên kèm hướng dẫn 1-1 cho đến khi bên mình dùng thành thạo."
            )
        elif any(k in need_lower for k in ("hỗ trợ cài", "cài đặt", "setup", "nạp dữ liệu", "bảo trì")):
            sale_script = (
                f"Dạ có hỗ trợ cài đặt trọn gói từ A-Z ạ! Kỹ thuật viên bên em sẽ cấu hình sẵn kịch bản, nạp dữ liệu sản phẩm mẫu 1-1 và bàn giao hoàn chỉnh trong ngày để bên {customer_name} chỉ việc chạy luôn."
            )
        elif any(k in need_lower for k in ("chính sách", "hoàn tiền", "thanh toán", "trả góp", "bảo hành")):
            policy_detail = best_item["content"] if (best_item and best_item.get("content")) else "Hỗ trợ chia nhỏ thanh toán làm 2 kỳ linh hoạt (0% lãi suất) và cam kết hoàn tiền 100% nếu không đạt KPI sau 30 ngày."
            sale_script = (
                f"Dạ bên em áp dụng chính sách rất rõ ràng cho {customer_name}: {policy_detail} Anh/chị cần em gửi thêm thông tin gói nào để cân nhắc không ạ?"
            )
        elif any(k in need_lower for k in ("dùng thử", "trải nghiệm", "test")):
            sale_script = (
                f"Dạ em chào {customer_name}! Bên em hỗ trợ tặng 14 ngày dùng thử miễn phí kèm kỹ thuật viên nạp dữ liệu mẫu 1-1 qua {channel}. "
                f"Anh/chị đang muốn dùng thử cho lĩnh vực hay quy mô mấy nhân sự để em kích hoạt tài khoản ngay ạ?"
            )
        elif any(k in need_lower for k in ("tính năng", "chức năng", "làm được gì", "công dụng")):
            kb_note = f"{best_item['title']}: {best_item['content']}" if best_item else "đồng bộ đa kênh Web/Facebook/Zalo, chấm điểm Lead tự động và AI gợi ý kịch bản"
            sale_script = (
                f"Dạ em chào {customer_name}! Hệ thống bên em nổi bật với {kb_note}. "
                f"Anh/chị muốn xem demo trực tiếp tính năng nào trước để em gửi chi tiết ạ?"
            )
        elif any(k in need_lower for k in ("đăng ký", "mua", "chốt", "kích hoạt", "triển khai")):
            sale_script = (
                f"Dạ em chào {customer_name}! Để đăng ký {price_hint}, anh/chị chỉ cần chọn gói phù hợp; bên em hỗ trợ chia 2 kỳ thanh toán 0% lãi suất và cam kết hoàn tiền 100% nếu không đạt KPI sau 30 ngày. "
                f"Anh/chị cho em xin số lượng tài khoản cần dùng để em lên đơn kích hoạt ngay nhé ạ!"
            )
        elif tier == "HOT":
            if any(k in need_lower for k in ("team", "nhân sự", "doanh nghiệp", "công ty")):
                sale_script = (
                    f"Dạ em chào {customer_name}! Em đã tiếp nhận nhu cầu triển khai cho đội ngũ bên mình qua {channel}. "
                    f"Hiện bên em có {price_hint} kèm ưu đãi chiết khấu 15% cho gói Team từ 3 người và dùng thử 14 ngày. "
                    f"Em xin phép gọi nhanh 3 phút để tư vấn lộ trình phù hợp nhất cho mình nhé ạ!"
                )
            else:
                sale_script = (
                    f"Dạ em chào {customer_name}! Bên em gửi mình báo giá {price_hint} "
                    f"(hỗ trợ thanh toán 2 kỳ và cam kết hoàn tiền 100% nếu không hiệu quả sau 30 ngày). "
                    f"Anh/chị đang muốn áp dụng cho quy mô bao nhiêu người để em tư vấn gói tối ưu nhất ạ?"
                )
        elif tier == "WARM":
            sale_script = (
                f"Dạ em chào {customer_name}, em gửi mình tham khảo {price_hint}. "
                f"Bên em có chính sách chia nhỏ thanh toán làm 2 kỳ linh hoạt (0% lãi suất) và tặng 14 ngày dùng thử miễn phí kèm hỗ trợ 1-1 ạ."
            )
        elif need_lower.strip() in ("hello", "hi", "alo", "xin chào", "chào bạn", "chào shop"):
            sale_script = (
                f"Dạ em chào {customer_name}! Rất vui được hỗ trợ mình qua {channel}. Anh/chị đang muốn tìm hiểu sản phẩm, bảng giá hay chính sách dùng thử bên em ạ?"
            )
        else:
            kb_ref = f" ({best_item['title']}: {best_item['content']})" if best_item else ""
            sale_script = (
                f"Dạ em đã ghi nhận câu hỏi \"{masked_need}\" của {customer_name}{kb_ref}. "
                f"Anh/chị cho em biết thêm nhu cầu cụ thể để em tư vấn chính xác nhất ạ!"
            )

    if tier == "HOT":
        marketing_sequence = [
            "Đẩy thông báo khẩn cho Sale gọi điện chốt lịch Demo trong 3 phút.",
            "Nếu chưa nghe máy (+4 giờ): Zalo OA tự động gửi Case Study 2 trang cùng ngành.",
            "Gửi mã dùng thử 14 ngày có kỹ thuật hỗ trợ nạp data mẫu.",
        ]
    elif tier == "WARM":
        marketing_sequence = [
            "Zalo OA tự động gửi bằng chứng thực tế (Social Proof) doanh nghiệp SME tương tự.",
            "Gửi ưu đãi dùng thử 14 ngày kèm chính sách thanh toán 2 kỳ.",
            "Mời tham gia Webinar trực tuyến chia sẻ kinh nghiệm thực chiến.",
        ]
    else:
        marketing_sequence = [
            "Bot tự động gửi Ebook + hướng dẫn đọc nhanh chương trọng tâm.",
            "Gửi mẫu Google Sheet quản lý khách hàng miễn phí (Value-First).",
            "Mời tham gia Workshop miễn phí để chuyển dịch từ Cold sang Warm.",
        ]

    return {
        "ai_source": ai_source,
        "sale_script": sale_script,
        "marketing_sequence": marketing_sequence,
    }


def compute_marketing_closed_loop(leads: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Phân tích hiệu quả từng kênh quảng cáo (tính cả tỷ lệ Hot Lead lẫn doanh thu chốt thật)."""
    channels: dict[str, dict[str, Any]] = {}
    for lead in leads:
        ch = lead["channel"]
        if ch not in channels:
            channels[ch] = {
                "channel": ch,
                "total_leads": 0,
                "hot_count": 0,
                "warm_count": 0,
                "cold_count": 0,
                "converted_count": 0,
                "real_revenue_vnd": 0,
                "total_delay": 0.0,
                "dropped_or_lost": 0,
            }
        b = channels[ch]
        b["total_leads"] += 1
        b["total_delay"] += float(lead.get("do_tre_phut") or 0)
        if lead["ai_tier"] == "HOT":
            b["hot_count"] += 1
        elif lead["ai_tier"] == "WARM":
            b["warm_count"] += 1
        else:
            b["cold_count"] += 1

        if lead.get("status") == "CONVERTED":
            b["converted_count"] += 1
            b["real_revenue_vnd"] += int(lead.get("deal_value") or 0)

        old_status = (str(lead.get("trang_thai_cu", "")) + " " + str(lead.get("diem_nghen", ""))).lower()
        if any(k in old_status for k in ("mất", "sót", "thất thoát", "không phản hồi", "không dùng thử")):
            b["dropped_or_lost"] += 1

    result = []
    for ch, b in channels.items():
        n = b["total_leads"]
        hot_rate = round((b["hot_count"] / n) * 100, 1) if n else 0.0
        avg_delay = round(b["total_delay"] / n, 1) if n else 0.0
        if b["converted_count"] >= 1 and hot_rate >= 30:
            recommendation = "Tăng ngân sách Ads (+25%) – Kênh ra đơn thật & khách nóng cao"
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

    return sorted(result, key=lambda x: (x["real_revenue_vnd"], x["hot_rate_pct"]), reverse=True)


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
