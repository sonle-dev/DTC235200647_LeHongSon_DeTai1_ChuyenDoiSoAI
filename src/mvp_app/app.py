"""
Web Server (FastAPI) cho hệ thống MVP AI Sale & Marketing Doanh nghiệp SME.
Chạy trực tiếp: python src/mvp_app/app.py -> Mở http://127.0.0.1:8000
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

try:
    from .engine import (
        RAG_KNOWLEDGE_BASE,
        compute_marketing_closed_loop,
        compute_roi,
        generate_sale_and_marketing_scripts,
        load_survey_leads,
        mask_pii,
        score_lead,
    )
except ImportError:
    from engine import (  # type: ignore
        RAG_KNOWLEDGE_BASE,
        compute_marketing_closed_loop,
        compute_roi,
        generate_sale_and_marketing_scripts,
        load_survey_leads,
        mask_pii,
        score_lead,
    )

APP_DIR = Path(__file__).resolve().parent
STATIC_INDEX = APP_DIR / "static" / "index.html"

app = FastAPI(
    title="AI Sale & Marketing Transformation MVP",
    description="Hệ thống demo Đề tài 1: Ứng dụng AI tối ưu Sale & Marketing (Lê Hồng Sơn - ICTU)",
    version="1.0.0",
)

# Kho lưu trạng thái phiên chạy (In-memory store cho bản demo MVP)
STATE: dict[str, Any] = {
    "leads": load_survey_leads(),
    "feedback_logs": [
        {
            "timestamp": "09:15",
            "ma_kh": "KH-008",
            "action": "ACCEPT",
            "note": "Kịch bản trả góp 2 kỳ giải quyết đúng lý do khách chê giá cao.",
        },
        {
            "timestamp": "10:40",
            "ma_kh": "KH-018",
            "action": "REJECT",
            "note": "Tin nhắn gợi ý hơi dài, cần rút gọn còn 2 câu cho khách mới.",
        },
        {
            "timestamp": "11:05",
            "ma_kh": "KH-002",
            "action": "ACCEPT",
            "note": "Gửi bảng giá CRM kèm link dùng thử, khách hẹn demo lúc 14h.",
        },
    ],
}


class LeadAnalyzeRequest(BaseModel):
    customer_name: str = "Khách hàng mới"
    phone: str = "0987654321"
    channel: str = "Zalo OA"
    message: str


class FeedbackRequest(BaseModel):
    ma_kh: str
    action: str  # ACCEPT or REJECT
    note: str = ""


class RoiRequest(BaseModel):
    ad_budget: float = 40_000_000
    cpl: float = 100_000
    cr_old_pct: float = 5.0
    cr_new_pct: float = 9.0
    deal_value: float = 5_000_000
    tech_cost: float = 5_000_000
    contingency_pct: float = 15.0


@app.get("/", response_class=HTMLResponse)
def serve_home() -> str:
    return STATIC_INDEX.read_text(encoding="utf-8")


@app.get("/api/overview")
def get_overview() -> dict[str, Any]:
    leads = STATE["leads"]
    total = len(leads)
    hot = sum(1 for x in leads if x["ai_tier"] == "HOT")
    warm = sum(1 for x in leads if x["ai_tier"] == "WARM")
    cold = sum(1 for x in leads if x["ai_tier"] == "COLD")

    workday_delays = [x["do_tre_phut"] for x in leads if x["do_tre_phut"] <= 240]
    avg_delay_workday = round(sum(workday_delays) / max(1, len(workday_delays)), 1)

    logs = STATE["feedback_logs"]
    accepts = sum(1 for l in logs if l["action"] == "ACCEPT")
    acceptance_rate = round((accepts / max(1, len(logs))) * 100, 1)

    return {
        "total_leads": total,
        "tier_breakdown": {"HOT": hot, "WARM": warm, "COLD": cold},
        "avg_old_delay_min": avg_delay_workday,
        "ai_target_delay_min": 1.5,
        "closed_loop_channels": compute_marketing_closed_loop(leads),
        "roi_default": compute_roi(),
        "acceptance_rate_pct": acceptance_rate,
        "feedback_alert": acceptance_rate < 60.0,
        "rag_kb": RAG_KNOWLEDGE_BASE,
    }


@app.get("/api/leads")
def get_leads() -> dict[str, Any]:
    return {"leads": STATE["leads"]}


@app.post("/api/analyze")
def analyze_live_lead(req: LeadAnalyzeRequest) -> dict[str, Any]:
    """Xử lý tin nhắn khách hàng mới theo thời gian thực: Data Masking -> Lead Scoring -> RAG Script."""
    masked = mask_pii(req.message, req.phone)
    scoring = score_lead(masked["masked_text"], req.channel, delay_minutes=1)
    scripts = generate_sale_and_marketing_scripts(
        req.customer_name or "Anh/Chị",
        masked["masked_text"],
        req.channel,
        scoring,
    )

    new_id = f"KH-{len(STATE['leads']) + 1:03d}"
    new_record = {
        "stt": len(STATE["leads"]) + 1,
        "ma_kh": new_id,
        "kenh": req.channel,
        "nhu_cau": masked["masked_text"],
        "gio_gui": datetime.now().strftime("%H:%M"),
        "gio_rep": datetime.now().strftime("%H:%M") + " (AI < 2p)",
        "do_tre_phut": 1,
        "trang_thai_cu": "Tiếp nhận Real-time",
        "diem_nghen": "Không có (AI xử lý tự động)",
        "ai_score": scoring["score"],
        "ai_tier": scoring["tier"],
        "ai_tier_label": scoring["tier_label"],
        "explainability": scoring["explainability"],
        "action_channel": scoring["action_channel"],
        "sale_script": scripts["sale_script"],
        "marketing_sequence": scripts["marketing_sequence"],
    }
    STATE["leads"].insert(0, new_record)

    return {
        "lead_id": new_id,
        "zero_trust_masking": {
            "original_phone": req.phone,
            "masked_phone": masked["masked_phone"],
            "masked_message_sent_to_ai": masked["masked_text"],
        },
        "scoring": scoring,
        "scripts": scripts,
        "simulated_human_delay_ms": 2850,
    }


@app.get("/api/feedback")
def list_feedback() -> dict[str, Any]:
    logs = STATE["feedback_logs"]
    accepts = sum(1 for l in logs if l["action"] == "ACCEPT")
    rate = round((accepts / max(1, len(logs))) * 100, 1)
    return {
        "logs": logs,
        "acceptance_rate_pct": rate,
        "closing_loop_alert": rate < 60.0,
    }


@app.post("/api/feedback")
def submit_feedback(req: FeedbackRequest) -> dict[str, Any]:
    action_norm = "ACCEPT" if req.action.upper() == "ACCEPT" else "REJECT"
    entry = {
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "ma_kh": req.ma_kh,
        "action": action_norm,
        "note": req.note or ("Sale đã duyệt gửi kịch bản AI" if action_norm == "ACCEPT" else "Cần tinh chỉnh lại Prompt trong 24h"),
    }
    STATE["feedback_logs"].insert(0, entry)
    logs = STATE["feedback_logs"]
    accepts = sum(1 for l in logs if l["action"] == "ACCEPT")
    rate = round((accepts / max(1, len(logs))) * 100, 1)
    return {
        "entry": entry,
        "acceptance_rate_pct": rate,
        "closing_loop_alert": rate < 60.0,
    }


@app.post("/api/roi")
def calculate_roi(req: RoiRequest) -> dict[str, Any]:
    return compute_roi(
        ad_budget=req.ad_budget,
        cpl=req.cpl,
        cr_old_pct=req.cr_old_pct,
        cr_new_pct=req.cr_new_pct,
        deal_value=req.deal_value,
        tech_cost=req.tech_cost,
        contingency_pct=req.contingency_pct,
    )


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
