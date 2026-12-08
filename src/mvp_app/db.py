"""
Tầng lưu trữ bền vững SQLite cho hệ thống AI Sale & Marketing thực chiến.
Tự động khởi tạo cơ sở dữ liệu tại src/mvp_app/data/sme_ai.db (không mất dữ liệu khi tắt server).
"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import openpyxl

APP_DIR = Path(__file__).resolve().parent
ROOT_DIR = APP_DIR.parents[1]
DATA_DIR = APP_DIR / "data"
DB_PATH = Path(os.getenv("SME_AI_DB_PATH", str(DATA_DIR / "sme_ai.db")))
EXCEL_PATH = ROOT_DIR / "Du_Lieu_Khao_Sat_MockData.xlsx"

DEFAULT_KB_ITEMS = [
    (
        "Gói Chuyển đổi số Sale & Marketing Cơ bản",
        "Bảng giá",
        "Giá gói tiêu chuẩn: 5.000.000 VNĐ/tháng. Bao gồm đồng bộ đa kênh (Web, Facebook, Zalo), chấm điểm Lead tự động và AI Copilot gợi ý kịch bản.",
        5_000_000,
    ),
    (
        "Chính sách ưu đãi gói Team & Doanh nghiệp",
        "Ưu đãi",
        "Chiết khấu 15% cho doanh nghiệp đăng ký gói Team từ 3 tài khoản Sale trở lên. Tặng 14 ngày dùng thử miễn phí kèm kỹ thuật viên nạp dữ liệu mẫu 1-1.",
        4_250_000,
    ),
    (
        "Chính sách thanh toán & Cam kết hoàn tiền",
        "Chính sách",
        "Hỗ trợ chia nhỏ thanh toán làm 2 kỳ linh hoạt (trả góp 0% lãi suất). Cam kết hoàn tiền 100% nếu không đạt KPI phản hồi dưới 2 phút sau 30 ngày.",
        0,
    ),
    (
        "Gói AI Enterprise Toàn Diện",
        "Bảng giá",
        "Giá 9.000.000 VNĐ/tháng cho tối đa 20 nhân viên Sale. Hỗ trợ đa chi nhánh, phân quyền IAM Zero Trust, Webhook Zalo OA / Facebook / Website Widget và xuất báo cáo ROI tự động.",
        9_000_000,
    ),
    (
        "Tính năng Lõi & Bảo mật Zero Trust",
        "Sản phẩm",
        "Tự động che SĐT và email trước khi gửi qua AI (Data Masking), chấm điểm khách hàng Nóng/Ấm/Lạnh kèm giải trình lý do tiếng Việt, và gửi chuỗi chăm sóc Drip Marketing tự động.",
        0,
    ),
    (
        "Chính sách Dùng thử 14 ngày & Cài đặt 1-1",
        "Chính sách",
        "Miễn phí 14 ngày dùng thử đầy đủ tính năng. Kỹ thuật viên hỗ trợ cài đặt trọn gói từ A-Z, nạp sẵn bảng giá sản phẩm của doanh nghiệp vào kho RAG và hướng dẫn Sale sử dụng trong 45 phút.",
        0,
    ),
    (
        "Giải pháp Mẫu Ngành Vé Máy Bay & Đặt Xe (Mô hình SBAY)",
        "Sản phẩm",
        "Áp dụng thực tế cho đại lý vé máy bay, xe du lịch/xe ghép kiểu SBAY (từ 5.000.000 VNĐ/tháng): AI trực Zalo/Web 24/7 báo giá chặng bay, lịch xe đưa đón sân bay, quy định hành lý và hỗ trợ đổi/hoàn vé theo bảng quy định chuẩn.",
        5_000_000,
    ),
]

DEFAULT_SETTINGS = {
    "ai_provider": "gemini",
    "ai_model": "gemini-3.5-flash-lite",
    "gemini_api_key": "",
    "openai_api_key": "",
    "openai_base_url": "https://api.openai.com/v1",
    "zalo_oa_access_token": "",
    "fb_page_access_token": "",
    "fb_verify_token": "ictu_cdso_verify_2026",
    "auto_reply_zalo_personal": "true",
    "zalo_personal_filter_mode": "SMART_INTENT",
    "zalo_personal_keywords": "giá,bao nhiêu,tư vấn,gói,mua,đăng ký,demo,học phí,chuyển đổi số,crm,báo giá,chi phí,ưu đãi,dịch vụ,sản phẩm,lộ trình,trả góp",
    "zalo_personal_blacklist": "Mẹ,Bố,Vợ,Chồng,Thầy",
    "auto_reply_zalo_oa": "true",
    "auto_reply_website": "true",
}


def get_conn(db_path: Path | None = None) -> sqlite3.Connection:
    target = db_path or DB_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(target), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def hash_phone(phone: str) -> str:
    clean = "".join(ch for ch in (phone or "") if ch.isdigit())
    if not clean:
        return ""
    return hashlib.sha256(clean.encode("utf-8")).hexdigest()[:16]


def init_db(db_path: Path | None = None, seed_mock: bool = True) -> None:
    conn = get_conn(db_path)
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ma_kh TEXT UNIQUE NOT NULL,
            customer_name TEXT NOT NULL DEFAULT 'Khách hàng',
            masked_phone TEXT NOT NULL DEFAULT 'N/A',
            phone_hash TEXT NOT NULL DEFAULT '',
            external_user_id TEXT NOT NULL DEFAULT '',
            channel TEXT NOT NULL,
            campaign_utm TEXT NOT NULL DEFAULT 'organic',
            nhu_cau TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'NEW',
            deal_value INTEGER NOT NULL DEFAULT 0,
            ai_score INTEGER NOT NULL DEFAULT 50,
            ai_tier TEXT NOT NULL DEFAULT 'WARM',
            ai_tier_label TEXT NOT NULL DEFAULT '',
            explainability_json TEXT NOT NULL DEFAULT '[]',
            sale_script TEXT NOT NULL DEFAULT '',
            action_channel TEXT NOT NULL DEFAULT '',
            do_tre_phut REAL NOT NULL DEFAULT 0,
            gio_gui TEXT NOT NULL DEFAULT '',
            gio_rep TEXT NOT NULL DEFAULT '',
            trang_thai_cu TEXT NOT NULL DEFAULT '',
            diem_nghen TEXT NOT NULL DEFAULT '',
            is_sample INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id INTEGER NOT NULL,
            sender TEXT NOT NULL,
            channel TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS knowledge_base (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'Sản phẩm',
            content TEXT NOT NULL,
            price_vnd INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS followups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id INTEGER NOT NULL,
            step_day INTEGER NOT NULL,
            channel TEXT NOT NULL,
            content TEXT NOT NULL,
            due_at TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'PENDING',
            sent_at TEXT DEFAULT NULL,
            FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS feedback_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            ma_kh TEXT NOT NULL,
            action TEXT NOT NULL,
            note TEXT NOT NULL DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS tagged_accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            zalo_id TEXT UNIQUE NOT NULL,
            display_name TEXT NOT NULL DEFAULT '',
            tag_label TEXT NOT NULL DEFAULT 'KHACH_HANG_AI',
            enabled INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS zalo_outbox (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            zalo_id TEXT NOT NULL,
            content TEXT NOT NULL,
            thread_type INTEGER NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'PENDING',
            created_at TEXT NOT NULL
        );
        """
    )
    try:
        cur.execute("ALTER TABLE zalo_outbox ADD COLUMN thread_type INTEGER NOT NULL DEFAULT 0")
    except sqlite3.OperationalError:
        pass

    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Seed settings if missing
    for k, v in DEFAULT_SETTINGS.items():
        cur.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))

    # Seed default KB if empty
    if cur.execute("SELECT COUNT(*) FROM knowledge_base").fetchone()[0] == 0:
        for title, cat, content, price in DEFAULT_KB_ITEMS:
            cur.execute(
                "INSERT INTO knowledge_base (title, category, content, price_vnd, updated_at) VALUES (?, ?, ?, ?, ?)",
                (title, cat, content, price, now_iso),
            )

    # Seed initial feedback logs if empty
    if cur.execute("SELECT COUNT(*) FROM feedback_logs").fetchone()[0] == 0:
        initial_fb = [
            ("09:15:00", "KH-008", "ACCEPT", "Kịch bản trả góp 2 kỳ giải quyết đúng lý do khách chê giá cao."),
            ("10:40:00", "KH-018", "REJECT", "Tin nhắn gợi ý hơi dài, cần rút gọn còn 2 câu cho khách mới."),
            ("11:05:00", "KH-002", "ACCEPT", "Gửi bảng giá CRM kèm link dùng thử, khách hẹn demo lúc 14h."),
        ]
        cur.executemany(
            "INSERT INTO feedback_logs (timestamp, ma_kh, action, note) VALUES (?, ?, ?, ?)",
            initial_fb,
        )

    # Seed sample survey leads from Excel only when leads table is completely empty
    if seed_mock and cur.execute("SELECT COUNT(*) FROM leads").fetchone()[0] == 0 and EXCEL_PATH.exists():
        try:
            from .engine import generate_sale_and_marketing_scripts, mask_pii, score_lead
        except ImportError:
            from engine import generate_sale_and_marketing_scripts, mask_pii, score_lead  # type: ignore

        wb = openpyxl.load_workbook(EXCEL_PATH, data_only=True)
        ws = wb["KhaoSat_HienTrang"]
        kb_items = get_kb_items(conn=conn)
        for row in ws.iter_rows(min_row=5, values_only=True):
            if not row or row[0] is None or not isinstance(row[0], (int, float)):
                continue
            _, ma_kh, kenh, nhu_cau, gio_gui, gio_rep, do_tre, trang_thai, diem_nghen = row[:9]
            delay_val = float(do_tre or 0)
            masked = mask_pii(str(nhu_cau or ""))
            scoring = score_lead(masked["masked_text"], str(kenh or ""), delay_val)
            scripts = generate_sale_and_marketing_scripts(
                str(ma_kh), masked["masked_text"], str(kenh or ""), scoring, kb_items=kb_items
            )
            status = "CONVERTED" if "chốt" in str(trang_thai or "").lower() else "NEW"
            deal_val = 5_000_000 if status == "CONVERTED" else 0

            cur.execute(
                """
                INSERT INTO leads (
                    ma_kh, customer_name, masked_phone, phone_hash, channel, campaign_utm,
                    nhu_cau, status, deal_value, ai_score, ai_tier, ai_tier_label,
                    explainability_json, sale_script, action_channel, do_tre_phut,
                    gio_gui, gio_rep, trang_thai_cu, diem_nghen, is_sample, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
                """,
                (
                    str(ma_kh),
                    str(ma_kh),
                    "N/A",
                    "",
                    str(kenh),
                    str(kenh).lower().replace(" ", "_"),
                    str(nhu_cau),
                    status,
                    deal_val,
                    scoring["score"],
                    scoring["tier"],
                    scoring["tier_label"],
                    json.dumps(scoring["explainability"], ensure_ascii=False),
                    scripts["sale_script"],
                    scoring["action_channel"],
                    delay_val,
                    str(gio_gui),
                    str(gio_rep),
                    str(trang_thai),
                    str(diem_nghen),
                    now_iso,
                ),
            )
            lead_id = cur.lastrowid
            cur.execute(
                "INSERT INTO messages (lead_id, sender, channel, content, created_at) VALUES (?, 'CUSTOMER', ?, ?, ?)",
                (lead_id, str(kenh), str(nhu_cau), now_iso),
            )
            # Schedule first marketing drip step
            due_2d = (datetime.now() + timedelta(days=2)).strftime("%Y-%m-%d %H:%M:%S")
            cur.execute(
                "INSERT INTO followups (lead_id, step_day, channel, content, due_at, status) VALUES (?, 2, ?, ?, ?, 'PENDING')",
                (lead_id, str(kenh), scripts["marketing_sequence"][0], due_2d),
            )

    conn.commit()
    conn.close()


def get_settings(db_path: Path | None = None, conn: sqlite3.Connection | None = None) -> dict[str, str]:
    close_after = conn is None
    conn = conn or get_conn(db_path)
    rows = conn.execute("SELECT key, value FROM settings").fetchall()
    res = {r["key"]: r["value"] for r in rows}
    if close_after:
        conn.close()
    return res


def update_settings(updates: dict[str, str], db_path: Path | None = None) -> dict[str, str]:
    conn = get_conn(db_path)
    for k, v in updates.items():
        if v is not None:
            conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (k, str(v).strip()))
    conn.commit()
    res = get_settings(conn=conn)
    conn.close()
    return res


def get_kb_items(db_path: Path | None = None, conn: sqlite3.Connection | None = None) -> list[dict[str, Any]]:
    close_after = conn is None
    conn = conn or get_conn(db_path)
    rows = conn.execute("SELECT id, title, category, content, price_vnd, updated_at FROM knowledge_base ORDER BY id DESC").fetchall()
    res = [dict(r) for r in rows]
    if close_after:
        conn.close()
    return res


def add_kb_item(title: str, category: str, content: str, price_vnd: int = 0, db_path: Path | None = None) -> dict[str, Any]:
    conn = get_conn(db_path)
    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur = conn.execute(
        "INSERT INTO knowledge_base (title, category, content, price_vnd, updated_at) VALUES (?, ?, ?, ?, ?)",
        (title, category, content, int(price_vnd or 0), now_iso),
    )
    conn.commit()
    row = dict(conn.execute("SELECT * FROM knowledge_base WHERE id = ?", (cur.lastrowid,)).fetchone())
    conn.close()
    return row


def delete_kb_item(item_id: int, db_path: Path | None = None) -> bool:
    conn = get_conn(db_path)
    cur = conn.execute("DELETE FROM knowledge_base WHERE id = ?", (item_id,))
    conn.commit()
    deleted = cur.rowcount > 0
    conn.close()
    return deleted


def row_to_lead_dict(r: sqlite3.Row) -> dict[str, Any]:
    d = dict(r)
    try:
        d["explainability"] = json.loads(d.pop("explainability_json", "[]"))
    except Exception:
        d["explainability"] = []
    return d


def list_leads(db_path: Path | None = None) -> list[dict[str, Any]]:
    conn = get_conn(db_path)
    rows = conn.execute("SELECT * FROM leads ORDER BY id DESC").fetchall()
    leads = [row_to_lead_dict(r) for r in rows]
    for l in leads:
        fups = conn.execute(
            "SELECT step_day, channel, content, due_at, status FROM followups WHERE lead_id = ? ORDER BY step_day ASC",
            (l["id"],),
        ).fetchall()
        l["marketing_sequence"] = [f"Ngày {f['step_day']} ({f['status']}): {f['content']}" for f in fups] or [
            "Tự động chăm sóc theo cấu hình Marketing Automation"
        ]
    conn.close()
    return leads


def clear_sample_leads(db_path: Path | None = None) -> int:
    conn = get_conn(db_path)
    cur = conn.execute("DELETE FROM leads WHERE is_sample = 1")
    deleted = cur.rowcount
    conn.commit()
    conn.close()
    return deleted


def list_tagged_accounts(db_path: Path | None = None) -> list[dict[str, Any]]:
    conn = get_conn(db_path)
    rows = conn.execute("SELECT * FROM tagged_accounts ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def upsert_tagged_account(
    zalo_id: str,
    display_name: str = "",
    tag_label: str = "KHACH_HANG_AI",
    enabled: bool = True,
    db_path: Path | None = None,
) -> dict[str, Any]:
    conn = get_conn(db_path)
    now_iso = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    clean_id = zalo_id.strip()
    existing = conn.execute("SELECT id, display_name FROM tagged_accounts WHERE zalo_id = ?", (clean_id,)).fetchone()
    if existing:
        use_name = display_name.strip() or existing["display_name"] or clean_id
        conn.execute(
            "UPDATE tagged_accounts SET display_name = ?, tag_label = ?, enabled = ? WHERE id = ?",
            (use_name, tag_label.strip() or "KHACH_HANG_AI", 1 if enabled else 0, existing["id"]),
        )
    else:
        conn.execute(
            "INSERT INTO tagged_accounts (zalo_id, display_name, tag_label, enabled, created_at) VALUES (?, ?, ?, ?, ?)",
            (clean_id, display_name.strip() or clean_id, tag_label.strip() or "KHACH_HANG_AI", 1 if enabled else 0, now_iso),
        )
    conn.commit()
    row = dict(conn.execute("SELECT * FROM tagged_accounts WHERE zalo_id = ?", (clean_id,)).fetchone())
    conn.close()
    return row


def delete_tagged_account(tag_id: int, db_path: Path | None = None) -> bool:
    conn = get_conn(db_path)
    cur = conn.execute("DELETE FROM tagged_accounts WHERE id = ?", (tag_id,))
    conn.commit()
    ok = cur.rowcount > 0
    conn.close()
    return ok


def is_account_tagged(sender_id: str, sender_name: str = "", db_path: Path | None = None) -> bool:
    conn = get_conn(db_path)
    rows = conn.execute("SELECT zalo_id, display_name FROM tagged_accounts WHERE enabled = 1").fetchall()
    conn.close()
    sid = (sender_id or "").strip().lower()
    sname = (sender_name or "").strip().lower()
    for r in rows:
        tid = (r["zalo_id"] or "").strip().lower()
        tname = (r["display_name"] or "").strip().lower()
        if (sid and sid == tid) or (sname and tid and sname == tid) or (sname and tname and sname == tname):
            return True
    return False
