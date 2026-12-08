"""
Production FastAPI Server cho Hệ thống AI Sale & Marketing SME.
- Lưu trữ bền vững SQLite (data/sme_ai.db)
- Webhook thật cho Website Widget, Zalo OA, Facebook Messenger & Zalo Cá nhân (zca-js bridge)
- Scheduler nền tự động chạy chuỗi Marketing Automation (Drip Follow-up)
- Xuất báo cáo Excel thật trực tiếp từ dữ liệu vận hành
"""

from __future__ import annotations

import asyncio
import io
import json
import os
import urllib.request
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import openpyxl
import uvicorn
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, PlainTextResponse, StreamingResponse
from pydantic import BaseModel

try:
    from .db import (
        add_kb_item,
        clear_sample_leads,
        delete_kb_item,
        delete_tagged_account,
        get_conn,
        get_kb_items,
        get_settings,
        hash_phone,
        init_db,
        is_account_tagged,
        list_leads,
        list_tagged_accounts,
        row_to_lead_dict,
        update_settings,
        upsert_tagged_account,
    )
    from .engine import (
        compute_marketing_closed_loop,
        compute_roi,
        generate_sale_and_marketing_scripts,
        mask_pii,
        score_lead,
    )
except ImportError:
    from db import (  # type: ignore
        add_kb_item,
        clear_sample_leads,
        delete_kb_item,
        delete_tagged_account,
        get_conn,
        get_kb_items,
        get_settings,
        hash_phone,
        init_db,
        is_account_tagged,
        list_leads,
        list_tagged_accounts,
        row_to_lead_dict,
        update_settings,
        upsert_tagged_account,
    )
    from engine import (  # type: ignore
        compute_marketing_closed_loop,
        compute_roi,
        generate_sale_and_marketing_scripts,
        mask_pii,
        score_lead,
    )

APP_DIR = Path(__file__).resolve().parent
ROOT_DIR = APP_DIR.parents[1]
STATIC_INDEX = APP_DIR / "static" / "index.html"
STATIC_LANDING = APP_DIR / "static" / "landing.html"


def _load_local_env() -> None:
    """Nạp biến môi trường từ file .env cục bộ (nếu có) để tách riêng khóa bí mật."""
    env_file = ROOT_DIR / ".env"
    if not env_file.exists():
        return
    for raw in env_file.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


_load_local_env()


def _dispatch_zalo_oa_message(user_id: str, text: str, access_token: str) -> bool:
    if not access_token or not user_id:
        return False
    url = "https://openapi.zalo.me/v3.0/oa/message/cs"
    payload = json.dumps({
        "recipient": {"user_id": user_id},
        "message": {"text": text},
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json", "access_token": access_token},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            return resp.status == 200
    except Exception:
        return False


def _dispatch_fb_message(psid: str, text: str, page_token: str) -> bool:
    if not page_token or not psid:
        return False
    url = f"https://graph.facebook.com/v19.0/me/messages?access_token={page_token}"
    payload = json.dumps({
        "recipient": {"id": psid},
        "message": {"text": text},
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            return resp.status == 200
    except Exception:
        return False


async def _drip_scheduler_loop() -> None:
    """Worker nền kiểm tra các lịch chăm sóc Marketing đến hạn để tự động gửi."""
    while True:
        try:
            conn = get_conn()
            now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            due_rows = conn.execute(
                """
                SELECT f.id, f.lead_id, f.content, f.channel, l.external_user_id, l.status
                FROM followups f
                JOIN leads l ON f.lead_id = l.id
                WHERE f.status = 'PENDING' AND f.due_at <= ?
                """,
                (now_iso,),
            ).fetchall()
            cfg = get_settings(conn=conn)
            for row in due_rows:
                if row["status"] in ("CONVERTED", "LOST"):
                    conn.execute("UPDATE followups SET status = 'CANCELLED' WHERE id = ?", (row["id"],))
                    continue
                ch_low = row["channel"].lower()
                if ("zalo cá nhân" in ch_low or "zalo ca nhan" in ch_low or "nhóm zalo" in ch_low or "nhom zalo" in ch_low) and row["external_user_id"]:
                    t_type = 1 if ("nhóm zalo" in ch_low or "nhom zalo" in ch_low) else 0
                    conn.execute(
                        "INSERT INTO zalo_outbox (zalo_id, content, thread_type, status, created_at) VALUES (?, ?, ?, 'PENDING', ?)",
                        (row["external_user_id"], row["content"], t_type, now_iso),
                    )
                elif "zalo oa" in ch_low and cfg.get("zalo_oa_access_token"):
                    _dispatch_zalo_oa_message(row["external_user_id"], row["content"], cfg["zalo_oa_access_token"])
                elif "facebook" in ch_low and cfg.get("fb_page_access_token"):
                    _dispatch_fb_message(row["external_user_id"], row["content"], cfg["fb_page_access_token"])
                conn.execute(
                    "UPDATE followups SET status = 'SENT', sent_at = ? WHERE id = ?",
                    (now_iso, row["id"]),
                )
                conn.execute(
                    "INSERT INTO messages (lead_id, sender, channel, content, created_at) VALUES (?, 'AI', ?, ?, ?)",
                    (row["lead_id"], row["channel"], f"[Marketing Drip Tự động] {row['content']}", now_iso),
                )
            conn.commit()
            conn.close()
        except Exception:
            pass
        await asyncio.sleep(30)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db(seed_mock=True)
    task = asyncio.create_task(_drip_scheduler_loop())
    try:
        yield
    finally:
        task.cancel()


app = FastAPI(
    title="AI Sale & Marketing Transformation Engine",
    description="Hệ thống thực chiến tối ưu hóa Sale & Marketing SME (Đề tài 1 - Lê Hồng Sơn - ICTU)",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==============================================================================
# PYDANTIC SCHEMAS
# ==============================================================================
class LeadAnalyzeRequest(BaseModel):
    customer_name: str = "Khách hàng mới"
    phone: str = ""
    channel: str = "Website Form"
    campaign_utm: str = "direct"
    external_user_id: str = ""
    message: str


class StatusUpdateRequest(BaseModel):
    status: str  # NEW, CONTACTED, CONVERTED, LOST
    deal_value: int = 0


class ReplyRequest(BaseModel):
    content: str
    sender: str = "SALE"


class FeedbackRequest(BaseModel):
    ma_kh: str
    action: str
    note: str = ""


class KbCreateRequest(BaseModel):
    title: str
    category: str = "Sản phẩm"
    content: str
    price_vnd: int = 0


class SettingsUpdateRequest(BaseModel):
    ai_provider: str | None = None
    ai_model: str | None = None
    gemini_api_key: str | None = None
    openai_api_key: str | None = None
    openai_base_url: str | None = None
    zalo_oa_access_token: str | None = None
    fb_page_access_token: str | None = None
    fb_verify_token: str | None = None
    auto_reply_zalo_personal: str | None = None
    zalo_personal_filter_mode: str | None = None
    zalo_personal_keywords: str | None = None
    zalo_personal_blacklist: str | None = None
    auto_reply_zalo_oa: str | None = None
    auto_reply_website: str | None = None


class RoiRequest(BaseModel):
    ad_budget: float = 40_000_000
    cpl: float = 100_000
    cr_old_pct: float = 5.0
    cr_new_pct: float = 9.0
    deal_value: float = 5_000_000
    tech_cost: float = 5_000_000
    contingency_pct: float = 15.0


# ==============================================================================
# CORE INBOUND PROCESSING PIPELINE
# ==============================================================================
def process_inbound_message(
    customer_name: str,
    phone: str,
    channel: str,
    message: str,
    campaign_utm: str = "direct",
    external_user_id: str = "",
) -> dict[str, Any]:
    conn = get_conn()
    cfg = get_settings(conn=conn)
    kb_items = get_kb_items(conn=conn)
    now_dt = datetime.now()
    now_iso = now_dt.strftime("%Y-%m-%d %H:%M:%S")
    now_hhmm = now_dt.strftime("%H:%M")

    masked = mask_pii(message, phone)
    p_hash = hash_phone(phone)

    # Tìm lead trùng theo external_user_id hoặc phone_hash để hỗ trợ chat đa lượt (multi-turn)
    existing = None
    if external_user_id:
        existing = conn.execute(
            "SELECT * FROM leads WHERE external_user_id = ? AND channel = ? ORDER BY id DESC LIMIT 1",
            (external_user_id, channel),
        ).fetchone()
    if not existing and p_hash:
        existing = conn.execute(
            "SELECT * FROM leads WHERE phone_hash = ? ORDER BY id DESC LIMIT 1",
            (p_hash,),
        ).fetchone()

    history: list[dict[str, Any]] = []
    if existing:
        lead_id = existing["id"]
        ma_kh = existing["ma_kh"]
        rows = conn.execute(
            "SELECT sender, content, created_at FROM messages WHERE lead_id = ? ORDER BY id ASC",
            (lead_id,),
        ).fetchall()
        history = [dict(r) for r in rows]
        conn.execute(
            "INSERT INTO messages (lead_id, sender, channel, content, created_at) VALUES (?, 'CUSTOMER', ?, ?, ?)",
            (lead_id, channel, masked["masked_text"], now_iso),
        )
    else:
        max_id = conn.execute("SELECT COALESCE(MAX(id), 0) FROM leads").fetchone()[0]
        ma_kh = f"KH-{max_id + 1:03d}"
        cur = conn.execute(
            """
            INSERT INTO leads (
                ma_kh, customer_name, masked_phone, phone_hash, external_user_id,
                channel, campaign_utm, nhu_cau, status, deal_value,
                do_tre_phut, gio_gui, gio_rep, trang_thai_cu, diem_nghen, is_sample, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'NEW', 0, 1, ?, ?, 'Tiếp nhận Real-time', 'Không có (AI xử lý tức thì)', 0, ?)
            """,
            (
                ma_kh,
                customer_name or "Khách hàng",
                masked["masked_phone"],
                p_hash,
                external_user_id,
                channel,
                campaign_utm,
                masked["masked_text"],
                now_hhmm,
                f"{now_hhmm} (AI < 2p)",
                now_iso,
            ),
        )
        lead_id = cur.lastrowid
        conn.execute(
            "INSERT INTO messages (lead_id, sender, channel, content, created_at) VALUES (?, 'CUSTOMER', ?, ?, ?)",
            (lead_id, channel, masked["masked_text"], now_iso),
        )

    scoring = score_lead(masked["masked_text"], channel, delay_minutes=1)
    scripts = generate_sale_and_marketing_scripts(
        customer_name or ma_kh,
        masked["masked_text"],
        channel,
        scoring,
        kb_items=kb_items,
        history=history,
        settings=cfg,
    )

    conn.execute(
        """
        UPDATE leads
        SET ai_score = ?, ai_tier = ?, ai_tier_label = ?, explainability_json = ?,
            sale_script = ?, action_channel = ?, nhu_cau = ?
        WHERE id = ?
        """,
        (
            scoring["score"],
            scoring["tier"],
            scoring["tier_label"],
            json.dumps(scoring["explainability"], ensure_ascii=False),
            scripts["sale_script"],
            scoring["action_channel"],
            masked["masked_text"],
            lead_id,
        ),
    )

    # Ghi nhận phản hồi AI vào lịch sử chat
    conn.execute(
        "INSERT INTO messages (lead_id, sender, channel, content, created_at) VALUES (?, 'AI', ?, ?, ?)",
        (lead_id, channel, scripts["sale_script"], now_iso),
    )

    # Nếu chưa có lịch chăm sóc Marketing tự động thì tạo chuỗi 3 mốc (Ngày 2, 5, 10)
    has_fup = conn.execute("SELECT COUNT(*) FROM followups WHERE lead_id = ?", (lead_id,)).fetchone()[0]
    if has_fup == 0:
        for idx, day in enumerate((2, 5, 10)):
            due = (now_dt + timedelta(days=day)).strftime("%Y-%m-%d %H:%M:%S")
            msg_step = scripts["marketing_sequence"][min(idx, len(scripts["marketing_sequence"]) - 1)]
            conn.execute(
                "INSERT INTO followups (lead_id, step_day, channel, content, due_at, status) VALUES (?, ?, ?, ?, ?, 'PENDING')",
                (lead_id, day, channel, msg_step, due),
            )

    conn.commit()
    conn.close()

    return {
        "lead_id": ma_kh,
        "zero_trust_masking": {
            "original_phone": phone,
            "masked_phone": masked["masked_phone"],
            "masked_message_sent_to_ai": masked["masked_text"],
        },
        "scoring": scoring,
        "scripts": scripts,
        "simulated_human_delay_ms": 2650,
    }


# ==============================================================================
# UI & MANAGEMENT API ROUTES
# ==============================================================================
@app.get("/", response_class=HTMLResponse)
def serve_home() -> str:
    return STATIC_INDEX.read_text(encoding="utf-8")


@app.get("/landing", response_class=HTMLResponse)
def serve_landing_demo() -> str:
    return STATIC_LANDING.read_text(encoding="utf-8")


@app.get("/api/overview")
def get_overview() -> dict[str, Any]:
    leads = list_leads()
    cfg = get_settings()
    kb_items = get_kb_items()

    total = len(leads)
    hot = sum(1 for x in leads if x["ai_tier"] == "HOT")
    warm = sum(1 for x in leads if x["ai_tier"] == "WARM")
    cold = sum(1 for x in leads if x["ai_tier"] == "COLD")
    converted = [x for x in leads if x["status"] == "CONVERTED"]
    real_rev = sum(int(x.get("deal_value") or 0) for x in converted)

    workday_delays = [x["do_tre_phut"] for x in leads if float(x["do_tre_phut"] or 0) <= 240]
    avg_delay = round(sum(workday_delays) / max(1, len(workday_delays)), 1) if workday_delays else 1.5

    conn = get_conn()
    logs = [dict(r) for r in conn.execute("SELECT * FROM feedback_logs ORDER BY id DESC").fetchall()]
    pending_followups = conn.execute("SELECT COUNT(*) FROM followups WHERE status = 'PENDING'").fetchone()[0]
    conn.close()

    accepts = sum(1 for l in logs if l["action"] == "ACCEPT")
    acceptance_rate = round((accepts / max(1, len(logs))) * 100, 1)

    has_live_ai = bool(
        (cfg.get("gemini_api_key") or os.getenv("GEMINI_API_KEY") or "").strip()
        or (cfg.get("openai_api_key") or os.getenv("OPENAI_API_KEY") or "").strip()
    )

    return {
        "total_leads": total,
        "tier_breakdown": {"HOT": hot, "WARM": warm, "COLD": cold},
        "converted_count": len(converted),
        "real_revenue_vnd": real_rev,
        "avg_old_delay_min": avg_delay,
        "ai_target_delay_min": 1.5,
        "closed_loop_channels": compute_marketing_closed_loop(leads),
        "roi_default": compute_roi(),
        "acceptance_rate_pct": acceptance_rate,
        "feedback_alert": acceptance_rate < 60.0,
        "pending_followups": pending_followups,
        "ai_mode": "LIVE_LLM" if has_live_ai else "OFFLINE_SANDBOX",
        "kb_count": len(kb_items),
    }


@app.get("/api/leads")
def api_list_leads() -> dict[str, Any]:
    return {"leads": list_leads()}


@app.delete("/api/leads/{ma_kh}")
def api_delete_lead(ma_kh: str) -> dict[str, Any]:
    conn = get_conn()
    lead = conn.execute("SELECT id FROM leads WHERE ma_kh = ?", (ma_kh,)).fetchone()
    if not lead:
        conn.close()
        raise HTTPException(status_code=404, detail="Không tìm thấy khách hàng")
    conn.execute("DELETE FROM followups WHERE lead_id = ?", (lead["id"],))
    conn.execute("DELETE FROM messages WHERE lead_id = ?", (lead["id"],))
    conn.execute("DELETE FROM leads WHERE id = ?", (lead["id"],))
    conn.commit()
    conn.close()
    return {"deleted": True, "ma_kh": ma_kh}


@app.post("/api/leads/reset-to-live")
def api_reset_to_live() -> dict[str, Any]:
    """Xóa 20 dòng dữ liệu mẫu để doanh nghiệp bắt đầu chạy dữ liệu khách hàng thật 100%."""
    removed = clear_sample_leads()
    return {"removed_sample_leads": removed, "remaining_leads": len(list_leads())}


@app.post("/api/leads/{ma_kh}/status")
def api_update_lead_status(ma_kh: str, req: StatusUpdateRequest) -> dict[str, Any]:
    valid = {"NEW", "CONTACTED", "CONVERTED", "LOST"}
    st = req.status.upper()
    if st not in valid:
        raise HTTPException(status_code=400, detail="Trạng thái không hợp lệ")
    conn = get_conn()
    cur = conn.execute("UPDATE leads SET status = ?, deal_value = ? WHERE ma_kh = ?", (st, int(req.deal_value or 0), ma_kh))
    if cur.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Không tìm thấy khách hàng")
    if st in ("CONVERTED", "LOST"):
        conn.execute(
            "UPDATE followups SET status = 'CANCELLED' WHERE lead_id = (SELECT id FROM leads WHERE ma_kh = ?) AND status = 'PENDING'",
            (ma_kh,),
        )
    conn.commit()
    row = row_to_lead_dict(conn.execute("SELECT * FROM leads WHERE ma_kh = ?", (ma_kh,)).fetchone())
    conn.close()
    return {"lead": row}


@app.get("/api/leads/{ma_kh}/messages")
def api_get_lead_messages(ma_kh: str) -> dict[str, Any]:
    conn = get_conn()
    lead = conn.execute("SELECT id FROM leads WHERE ma_kh = ?", (ma_kh,)).fetchone()
    if not lead:
        conn.close()
        raise HTTPException(status_code=404, detail="Không tìm thấy khách hàng")
    msgs = [
        dict(r)
        for r in conn.execute(
            "SELECT sender, channel, content, created_at FROM messages WHERE lead_id = ? ORDER BY id ASC",
            (lead["id"],),
        ).fetchall()
    ]
    conn.close()
    return {"ma_kh": ma_kh, "messages": msgs}


@app.post("/api/leads/{ma_kh}/reply")
def api_send_lead_reply(ma_kh: str, req: ReplyRequest) -> dict[str, Any]:
    conn = get_conn()
    lead = conn.execute("SELECT * FROM leads WHERE ma_kh = ?", (ma_kh,)).fetchone()
    if not lead:
        conn.close()
        raise HTTPException(status_code=404, detail="Không tìm thấy khách hàng")
    cfg = get_settings(conn=conn)
    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute(
        "INSERT INTO messages (lead_id, sender, channel, content, created_at) VALUES (?, ?, ?, ?, ?)",
        (lead["id"], req.sender, lead["channel"], req.content, now_iso),
    )
    if lead["status"] == "NEW":
        conn.execute("UPDATE leads SET status = 'CONTACTED' WHERE id = ?", (lead["id"],))
    conn.commit()
    conn.close()

    dispatched = False
    if lead["external_user_id"]:
        ch_low = lead["channel"].lower()
        if "zalo cá nhân" in ch_low or "zalo ca nhan" in ch_low or "nhóm zalo" in ch_low or "nhom zalo" in ch_low:
            t_type = 1 if ("nhóm zalo" in ch_low or "nhom zalo" in ch_low) else 0
            conn2 = get_conn()
            conn2.execute(
                "INSERT INTO zalo_outbox (zalo_id, content, thread_type, status, created_at) VALUES (?, ?, ?, 'PENDING', ?)",
                (lead["external_user_id"], req.content, t_type, now_iso),
            )
            conn2.commit()
            conn2.close()
            dispatched = True
        elif "zalo oa" in ch_low and cfg.get("zalo_oa_access_token"):
            dispatched = _dispatch_zalo_oa_message(lead["external_user_id"], req.content, cfg["zalo_oa_access_token"])
        elif "facebook" in ch_low and cfg.get("fb_page_access_token"):
            dispatched = _dispatch_fb_message(lead["external_user_id"], req.content, cfg["fb_page_access_token"])

    return {"ok": True, "dispatched_external": dispatched}


@app.post("/api/analyze")
def api_analyze_live_lead(req: LeadAnalyzeRequest) -> dict[str, Any]:
    return process_inbound_message(
        customer_name=req.customer_name,
        phone=req.phone,
        channel=req.channel,
        message=req.message,
        campaign_utm=req.campaign_utm,
        external_user_id=req.external_user_id,
    )


@app.get("/api/followups")
def api_list_followups() -> dict[str, Any]:
    conn = get_conn()
    rows = [
        dict(r)
        for r in conn.execute(
            """
            SELECT f.id, l.ma_kh, l.customer_name, f.step_day, f.channel, f.content, f.due_at, f.status, f.sent_at
            FROM followups f JOIN leads l ON f.lead_id = l.id
            ORDER BY f.id DESC LIMIT 60
            """
        ).fetchall()
    ]
    conn.close()
    return {"followups": rows}


@app.get("/api/kb")
def api_list_kb() -> dict[str, Any]:
    return {"items": get_kb_items()}


@app.post("/api/kb")
def api_create_kb(req: KbCreateRequest) -> dict[str, Any]:
    title = req.title.strip()
    content = req.content.strip()
    if not title or not content:
        raise HTTPException(status_code=400, detail="Vui lòng nhập đầy đủ Tên sản phẩm/chính sách và Nội dung chi tiết.")
    if req.price_vnd < 0 or req.price_vnd > 1_000_000_000_000:
        raise HTTPException(status_code=400, detail="Giá bán phải từ 0 đến tối đa 1.000 tỷ VNĐ.")
    item = add_kb_item(title, req.category, content, req.price_vnd)
    return {"item": item}


@app.delete("/api/kb/{item_id}")
def api_remove_kb(item_id: int) -> dict[str, Any]:
    if not delete_kb_item(item_id):
        raise HTTPException(status_code=404, detail="Không tìm thấy mục tri thức")
    return {"deleted": True}


@app.get("/api/feedback")
def api_list_feedback() -> dict[str, Any]:
    conn = get_conn()
    logs = [dict(r) for r in conn.execute("SELECT * FROM feedback_logs ORDER BY id DESC").fetchall()]
    conn.close()
    accepts = sum(1 for l in logs if l["action"] == "ACCEPT")
    rate = round((accepts / max(1, len(logs))) * 100, 1)
    return {"logs": logs, "acceptance_rate_pct": rate, "closing_loop_alert": rate < 60.0}


@app.post("/api/feedback")
def api_submit_feedback(req: FeedbackRequest) -> dict[str, Any]:
    action_norm = "ACCEPT" if req.action.upper() == "ACCEPT" else "REJECT"
    ts = datetime.now().strftime("%H:%M:%S")
    note = req.note or ("Sale đã duyệt gửi kịch bản AI" if action_norm == "ACCEPT" else "Cần tinh chỉnh Prompt trong 24h")
    conn = get_conn()
    conn.execute("INSERT INTO feedback_logs (timestamp, ma_kh, action, note) VALUES (?, ?, ?, ?)", (ts, req.ma_kh, action_norm, note))
    conn.commit()
    logs = [dict(r) for r in conn.execute("SELECT * FROM feedback_logs ORDER BY id DESC").fetchall()]
    conn.close()
    accepts = sum(1 for l in logs if l["action"] == "ACCEPT")
    rate = round((accepts / max(1, len(logs))) * 100, 1)
    return {"entry": {"timestamp": ts, "ma_kh": req.ma_kh, "action": action_norm, "note": note}, "acceptance_rate_pct": rate, "closing_loop_alert": rate < 60.0}


SECRET_SETTING_KEYS = {
    "gemini_api_key",
    "openai_api_key",
    "zalo_oa_access_token",
    "fb_page_access_token",
}


@app.get("/api/settings")
def api_get_settings() -> dict[str, Any]:
    cfg = get_settings()
    masked_cfg: dict[str, Any] = {}
    for k, v in cfg.items():
        if k in SECRET_SETTING_KEYS and v:
            masked_cfg[k] = "********"
            masked_cfg[f"has_{k}"] = True
        else:
            masked_cfg[k] = v
    if os.getenv("GEMINI_API_KEY", "").strip():
        masked_cfg["has_gemini_api_key"] = True
    if os.getenv("OPENAI_API_KEY", "").strip():
        masked_cfg["has_openai_api_key"] = True
    return {"settings": masked_cfg}


@app.post("/api/settings")
def api_save_settings(req: SettingsUpdateRequest) -> dict[str, Any]:
    updates = {k: v for k, v in req.model_dump().items() if v is not None and "****" not in str(v)}
    update_settings(updates)
    return api_get_settings()


@app.post("/api/settings/test-ai")
def api_test_ai_connection() -> dict[str, Any]:
    """Kiểm tra trực tiếp xem Gemini/OpenAI API Key đã lưu có hoạt động thật không."""
    try:
        from .engine import _call_llm
    except ImportError:
        from engine import _call_llm  # type: ignore
    cfg = get_settings()
    txt, source = _call_llm("Trả lời đúng 1 câu ngắn gọn tiếng Việt: Kết nối AI thành công!", settings=cfg)
    return {
        "ok": txt is not None,
        "source": source,
        "sample_reply": txt or "",
    }


@app.post("/api/roi")
def api_calc_roi(req: RoiRequest) -> dict[str, Any]:
    return compute_roi(**req.model_dump())


@app.get("/api/export/excel")
def api_export_excel() -> StreamingResponse:
    """Xuất báo cáo Excel tổng hợp trực tiếp từ cơ sở dữ liệu SQLite thực tế."""
    leads = list_leads()
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Leads_AI_ThucChien"
    ws.append([
        "Mã KH", "Tên khách", "SĐT đã che", "Kênh", "Chiến dịch UTM",
        "Nhu cầu", "Điểm AI", "Nhóm Lead", "Trạng thái", "Giá trị chốt (VNĐ)", "Kịch bản gợi ý", "Ngày tạo",
    ])
    for l in leads:
        ws.append([
            l["ma_kh"], l["customer_name"], l["masked_phone"], l["channel"], l["campaign_utm"],
            l["nhu_cau"], l["ai_score"], l["ai_tier"], l["status"], l["deal_value"], l["sale_script"], l["created_at"],
        ])
    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=BaoCao_Leads_AI_ThucChien.xlsx"},
    )


# ==============================================================================
# PRODUCTION WEBHOOKS (WEBSITE, ZALO OA, FACEBOOK, ZALO PERSONAL BRIDGE)
# ==============================================================================
@app.post("/webhooks/website")
def webhook_website(req: LeadAnalyzeRequest) -> dict[str, Any]:
    return process_inbound_message(
        customer_name=req.customer_name,
        phone=req.phone,
        channel="Website Form",
        message=req.message,
        campaign_utm=req.campaign_utm or "website_widget",
        external_user_id=req.external_user_id,
    )


class TagRequest(BaseModel):
    zalo_id: str
    display_name: str = ""
    tag_label: str = "KHACH_HANG_AI"
    enabled: bool = True


@app.get("/api/tags")
def api_list_tags() -> dict[str, Any]:
    return {"tags": list_tagged_accounts()}


@app.post("/api/tags")
def api_upsert_tag(req: TagRequest) -> dict[str, Any]:
    row = upsert_tagged_account(req.zalo_id, req.display_name, req.tag_label, req.enabled)
    return {"tag": row}


@app.delete("/api/tags/{tag_id}")
def api_delete_tag(tag_id: int) -> dict[str, Any]:
    if not delete_tagged_account(tag_id):
        raise HTTPException(status_code=404, detail="Không tìm thấy nhãn")
    return {"deleted": True}


@app.post("/webhooks/zalo-personal")
def webhook_zalo_personal(payload: dict[str, Any]) -> dict[str, Any]:
    """
    Endpoint nhận sự kiện trực tiếp từ Zalo Personal WebSocket Bridge (zalo_live_bridge.js).
    Hỗ trợ cả chat 1-1 lẫn Nhóm Zalo (GroupMessage) và 4 chế độ kiểm soát.
    """
    sender_id = str(payload.get("senderId") or payload.get("sender_id") or "")
    sender_name = str(payload.get("senderName") or payload.get("sender_name") or "Khách Zalo")
    is_group = bool(payload.get("isGroup") or False)
    group_id = str(payload.get("groupId") or (sender_id if is_group else ""))
    group_name = str(payload.get("groupName") or "").strip()
    content = str(payload.get("content") or payload.get("message") or "").strip()
    if not content:
        raise HTTPException(status_code=400, detail="Thiếu nội dung tin nhắn")

    thread_id = group_id if is_group else sender_id
    channel_label = "Nhóm Zalo" if is_group else "Zalo Cá nhân"
    cfg = get_settings()

    # Lớp 1: Chặn danh sách người thân / bạn bè / nhóm chặn (Blacklist)
    blacklist_raw = cfg.get("zalo_personal_blacklist", "")
    blacklist = [x.strip().lower() for x in blacklist_raw.split(",") if x.strip()]
    name_low = sender_name.lower()
    id_low = thread_id.lower()
    gname_low = group_name.lower()
    if any(b in name_low or (gname_low and b in gname_low) or b == id_low for b in blacklist):
        return {
            "auto_reply_enabled": False,
            "skipped": True,
            "reason": "BLACKLIST_MATCH",
            "reply_text": "",
        }

    # Kiểm tra xem người/nhóm này đã từng nằm trong phễu CRM chưa
    conn = get_conn()
    existing_lead = conn.execute(
        "SELECT id FROM leads WHERE external_user_id = ? AND channel = ? LIMIT 1",
        (thread_id, channel_label),
    ).fetchone()
    conn.close()

    # Lớp 2: Lọc theo chế độ (tài khoản/nhóm đã gắn nhãn #ai luôn được ưu tiên thông qua)
    is_tagged = is_account_tagged(thread_id, group_name if is_group else sender_name) or is_account_tagged(sender_id, sender_name)
    filter_mode = (cfg.get("zalo_personal_filter_mode") or "SMART_INTENT").upper()
    if filter_mode == "TAGGED_ONLY" and not is_tagged:
        return {
            "auto_reply_enabled": False,
            "skipped": True,
            "reason": "NOT_TAGGED_FOR_AI",
            "reply_text": "",
        }

    if filter_mode == "WHITELIST_ONLY" and not existing_lead and not is_tagged:
        return {
            "auto_reply_enabled": False,
            "skipped": True,
            "reason": "NOT_IN_CRM_WHITELIST",
            "reply_text": "",
        }

    if filter_mode == "SMART_INTENT" and not existing_lead and not is_tagged:
        kws = [k.strip().lower() for k in cfg.get("zalo_personal_keywords", "").split(",") if k.strip()]
        msg_low = content.lower()
        if not any(kw in msg_low for kw in kws):
            return {
                "auto_reply_enabled": False,
                "skipped": True,
                "reason": "CASUAL_CHAT_IGNORED",
                "reply_text": "",
            }

    lead_display_name = (f"Nhóm: {group_name}" if group_name else f"Nhóm {thread_id[-4:]}") if is_group else sender_name
    inbound_text = f"{sender_name}: {content}" if is_group else content

    res = process_inbound_message(
        customer_name=lead_display_name,
        phone="",
        channel=channel_label,
        message=inbound_text,
        campaign_utm="zalo_group_organic" if is_group else "zalo_personal_organic",
        external_user_id=thread_id,
    )
    return {
        "auto_reply_enabled": cfg.get("auto_reply_zalo_personal", "true") == "true",
        "skipped": False,
        "reason": "BUSINESS_LEAD_MATCHED",
        "reply_text": res["scripts"]["sale_script"],
        "lead_id": res["lead_id"],
        "scoring": res["scoring"],
    }


@app.get("/api/zalo-personal/outbox")
def api_zalo_personal_outbox() -> dict[str, Any]:
    conn = get_conn()
    rows = conn.execute(
        "SELECT id, zalo_id, content, thread_type, created_at FROM zalo_outbox WHERE status = 'PENDING' ORDER BY id ASC LIMIT 20"
    ).fetchall()
    conn.close()
    return {"items": [dict(r) for r in rows]}


@app.post("/api/zalo-personal/outbox/{outbox_id}/ack")
def api_zalo_personal_outbox_ack(outbox_id: int) -> dict[str, Any]:
    conn = get_conn()
    cur = conn.execute("UPDATE zalo_outbox SET status = 'SENT' WHERE id = ?", (outbox_id,))
    conn.commit()
    ok = cur.rowcount > 0
    conn.close()
    return {"ok": ok}


@app.post("/webhooks/zalo-oa")
def webhook_zalo_oa(payload: dict[str, Any]) -> dict[str, Any]:
    """Webhook chuẩn Zalo OA v3 (event user_send_text)."""
    event_name = payload.get("event_name", "")
    if event_name != "user_send_text":
        return {"status": "ignored", "event": event_name}

    sender_id = str(payload.get("sender", {}).get("id", ""))
    text = str(payload.get("message", {}).get("text", "")).strip()
    res = process_inbound_message(
        customer_name=f"ZaloOA_{sender_id[-4:]}" if sender_id else "Khách Zalo OA",
        phone="",
        channel="Zalo OA",
        message=text,
        campaign_utm="zalo_oa",
        external_user_id=sender_id,
    )
    cfg = get_settings()
    sent = False
    if cfg.get("auto_reply_zalo_oa", "true") == "true" and cfg.get("zalo_oa_access_token"):
        sent = _dispatch_zalo_oa_message(sender_id, res["scripts"]["sale_script"], cfg["zalo_oa_access_token"])
    return {"status": "processed", "dispatched_via_zalo_api": sent, "reply": res["scripts"]["sale_script"]}


@app.get("/webhooks/facebook")
def webhook_facebook_verify(
    hub_mode: str = Query(default="", alias="hub.mode"),
    hub_verify_token: str = Query(default="", alias="hub.verify_token"),
    hub_challenge: str = Query(default="", alias="hub.challenge"),
) -> PlainTextResponse:
    cfg = get_settings()
    if hub_mode == "subscribe" and hub_verify_token == cfg.get("fb_verify_token", "ictu_cdso_verify_2026"):
        return PlainTextResponse(hub_challenge)
    raise HTTPException(status_code=403, detail="Invalid Facebook verify token")


@app.post("/webhooks/facebook")
def webhook_facebook_events(payload: dict[str, Any]) -> dict[str, Any]:
    """Webhook nhận tin nhắn Messenger từ Facebook Page."""
    cfg = get_settings()
    processed = 0
    for entry in payload.get("entry", []):
        for event in entry.get("messaging", []):
            sender_id = str(event.get("sender", {}).get("id", ""))
            msg_text = str(event.get("message", {}).get("text", "")).strip()
            if not sender_id or not msg_text:
                continue
            res = process_inbound_message(
                customer_name=f"FB_{sender_id[-4:]}",
                phone="",
                channel="Facebook Ads",
                message=msg_text,
                campaign_utm="facebook_messenger",
                external_user_id=sender_id,
            )
            if cfg.get("fb_page_access_token"):
                _dispatch_fb_message(sender_id, res["scripts"]["sale_script"], cfg["fb_page_access_token"])
            processed += 1
    return {"status": "ok", "processed": processed}


@app.get("/widget.js", response_class=PlainTextResponse)
def serve_embed_widget(request: Request) -> str:
    """Widget JS nhúng trực tiếp vào bất kỳ website thật nào: <script src='http://HOST/widget.js'></script>."""
    base_url = str(request.base_url).rstrip("/")
    return f"""(function(){{
  if (document.getElementById('sme-ai-chat-root')) return;
  var root = document.createElement('div');
  root.id = 'sme-ai-chat-root';
  root.innerHTML = '<div style="position:fixed;bottom:20px;right:20px;z-index:99999;font-family:sans-serif;">' +
    '<button id="sme-ai-toggle" style="background:#0f294a;color:#fff;border:none;border-radius:999px;padding:12px 18px;font-weight:700;cursor:pointer;box-shadow:0 4px 12px rgba(0,0,0,0.2);">Tư vấn AI 24/7</button>' +
    '<div id="sme-ai-box" style="display:none;width:320px;background:#fff;border:1px solid #cbd5e1;border-radius:12px;box-shadow:0 8px 24px rgba(0,0,0,0.18);margin-top:8px;overflow:hidden;">' +
      '<div style="background:#0f294a;color:#fff;padding:12px;font-weight:700;font-size:14px;">Trợ lý Tư vấn AI</div>' +
      '<div id="sme-ai-msgs" style="height:220px;overflow-y:auto;padding:10px;font-size:13px;background:#f8fafc;"></div>' +
      '<div style="padding:8px;border-top:1px solid #e2e8f0;">' +
        '<input id="sme-ai-name" placeholder="Tên của bạn" style="width:100%;margin-bottom:6px;padding:6px;border:1px solid #cbd5e1;border-radius:6px;"/>' +
        '<input id="sme-ai-phone" placeholder="Số điện thoại" style="width:100%;margin-bottom:6px;padding:6px;border:1px solid #cbd5e1;border-radius:6px;"/>' +
        '<div style="display:flex;gap:6px;">' +
          '<input id="sme-ai-text" placeholder="Nhập câu hỏi..." style="flex:1;padding:6px;border:1px solid #cbd5e1;border-radius:6px;"/>' +
          '<button id="sme-ai-send" style="background:#005a9c;color:#fff;border:none;padding:6px 12px;border-radius:6px;cursor:pointer;">Gửi</button>' +
        '</div>' +
      '</div>' +
    '</div>' +
  '</div>';
  document.body.appendChild(root);
  function esc(s) {{
    return String(s || '').replace(/[&<>"']/g, function(c) {{
      return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c];
    }});
  }}
  var box = document.getElementById('sme-ai-box');
  document.getElementById('sme-ai-toggle').onclick = function(){{ box.style.display = box.style.display === 'none' ? 'block' : 'none'; }};
  document.getElementById('sme-ai-send').onclick = function(){{
    var name = document.getElementById('sme-ai-name').value || 'Khách Web';
    var phone = document.getElementById('sme-ai-phone').value || '';
    var text = document.getElementById('sme-ai-text').value.trim();
    if (!text) return;
    var msgs = document.getElementById('sme-ai-msgs');
    msgs.innerHTML += '<div style="margin-bottom:6px;text-align:right;"><b>Bạn:</b> ' + esc(text) + '</div>';
    document.getElementById('sme-ai-text').value = '';
    fetch('{base_url}/webhooks/website', {{
      method: 'POST',
      headers: {{'Content-Type': 'application/json'}},
      body: JSON.stringify({{customer_name: name, phone: phone, message: text, channel: 'Website Form'}})
    }}).then(r => r.json()).then(d => {{
      var tier = d.scoring ? d.scoring.tier + ' (' + d.scoring.score + '/100)' : '';
      var masked = (d.zero_trust_masking && d.zero_trust_masking.masked_phone) ? ' | Che SĐT: ' + esc(d.zero_trust_masking.masked_phone) : '';
      msgs.innerHTML += '<div style="margin-bottom:8px;background:#e0f2fe;padding:6px 8px;border-radius:6px;"><b>AI:</b> ' + esc(d.scripts && d.scripts.sale_script) + '<div style="font-size:11px;color:#475569;margin-top:4px;">' + esc(tier) + masked + '</div></div>';
      msgs.scrollTop = msgs.scrollHeight;
    }}).catch(function(){{
      msgs.innerHTML += '<div style="margin-bottom:8px;color:#b91c1c;font-size:12px;">Không kết nối được tới máy chủ AI.</div>';
    }});
  }};
}})();"""


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
