"""Kiểm thử toàn diện hệ thống thực chiến AI Sale & Marketing (SQLite + Webhooks + RAG + Excel Export)."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from fastapi.testclient import TestClient

APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

import db as db_mod  # noqa: E402
from app import app  # noqa: E402
from engine import compute_roi, mask_pii, score_lead  # noqa: E402


def test_mask_pii_hides_phone_and_email():
    res = mask_pii("Gọi lại số 0912345678 hoặc email test@company.vn", "0912345678")
    assert "0912345678" not in res["masked_text"]
    assert "test@company.vn" not in res["masked_text"]
    assert res["masked_phone"] == "0912***678"


def test_score_lead_explainability():
    hot = score_lead("Công ty cần báo giá gói Team cho 10 nhân sự, gọi lại ngay", "Zalo OA", 15)
    assert hot["tier"] == "HOT"
    assert hot["score"] >= 80
    assert len(hot["explainability"]) >= 3

    cold = score_lead("Xin tài liệu miễn phí về chuyển đổi số", "Facebook Ads", 150)
    assert cold["tier"] == "COLD"

    trial = score_lead("Dùng thử được không", "Zalo Cá nhân", 1)
    assert trial["tier"] in ("WARM", "HOT")
    assert trial["score"] >= 60

    register = score_lead("Tôi muốn đăng ký", "Zalo Cá nhân", 1)
    assert register["tier"] in ("WARM", "HOT")
    assert register["score"] >= 70


def test_compute_roi_baseline():
    roi = compute_roi()
    assert roi["leads_count"] == 400
    assert roi["extra_deals"] == 16
    assert roi["net_profit"] == 75_000_000
    assert roi["roi_pct"] == 1500.0
    assert "SCALE" in roi["lifecycle_gate"]


def test_production_persistence_webhooks_and_crm_lifecycle(tmp_path):
    db_mod.DB_PATH = tmp_path / "test_sme_ai.db"
    db_mod.init_db(seed_mock=True)
    with TestClient(app) as client:
        # 1. Trang chủ, Landing Page Demo & Widget nhúng
        assert client.get("/").status_code == 200
        landing = client.get("/landing")
        assert landing.status_code == 200
        assert "/widget.js" in landing.text
        w = client.get("/widget.js")
        assert w.status_code == 200
        assert "/webhooks/website" in w.text

        # 2. Thêm tri thức RAG mới + kiểm tra chặn dữ liệu lỗi/tràn số
        assert client.post("/api/kb", json={"title": "", "content": "abc", "price_vnd": 0}).status_code == 400
        assert client.post("/api/kb", json={"title": "Test", "content": "abc", "price_vnd": 10**27}).status_code == 400
        r_kb = client.post("/api/kb", json={
            "title": "Gói AI Enterprise",
            "category": "Bảng giá",
            "content": "Giá 9.000.000 VNĐ/tháng cho 20 nhân viên Sale.",
            "price_vnd": 9_000_000,
        })
        assert r_kb.status_code == 200
        kb_id = r_kb.json()["item"]["id"]

        # 3. Webhook Website Form + Masking + Multi-turn qua Zalo Personal Bridge
        r_web = client.post("/webhooks/website", json={
            "customer_name": "Anh Bình",
            "phone": "0988111222",
            "message": "Báo giá gói doanh nghiệp B2B giúp anh số 0988111222",
        })
        assert r_web.status_code == 200
        web_data = r_web.json()
        lead_id = web_data["lead_id"]
        assert web_data["zero_trust_masking"]["masked_phone"] == "0988***222"
        assert "0988111222" not in web_data["zero_trust_masking"]["masked_message_sent_to_ai"]
        assert web_data["scoring"]["tier"] == "HOT"

        # 4. Chốt đơn thật -> kiểm tra phản ánh lên Closed-Loop & doanh thu thật
        r_conv = client.post(f"/api/leads/{lead_id}/status", json={"status": "CONVERTED", "deal_value": 9_000_000})
        assert r_conv.status_code == 200
        assert r_conv.json()["lead"]["status"] == "CONVERTED"

        r_ov = client.get("/api/overview")
        assert r_ov.status_code == 200
        assert r_ov.json()["real_revenue_vnd"] >= 9_000_000

        # 5. Zalo Personal Bridge Webhook (Kiểm tra lọc tin nhắn bạn bè vs khách hàng thật)
        r_casual = client.post("/webhooks/zalo-personal", json={
            "senderId": "friend_123",
            "senderName": "Minh Bạn Học",
            "content": "Tối nay đi uống cafe không mày?",
        })
        assert r_casual.status_code == 200
        assert r_casual.json()["skipped"] is True
        assert r_casual.json()["reason"] == "CASUAL_CHAT_IGNORED"

        r_mom = client.post("/webhooks/zalo-personal", json={
            "senderId": "mom_01",
            "senderName": "Mẹ",
            "content": "Cho mẹ hỏi giá gói này là bao nhiêu",
        })
        assert r_mom.status_code == 200
        assert r_mom.json()["skipped"] is True
        assert r_mom.json()["reason"] == "BLACKLIST_MATCH"

        r_zp = client.post("/webhooks/zalo-personal", json={
            "senderId": "zalo_uid_999",
            "senderName": "Chị Lan",
            "content": "Cho chị hỏi chi phí trả góp gói bên em nhé",
        })
        assert r_zp.status_code == 200
        assert r_zp.json()["skipped"] is False
        assert r_zp.json()["reply_text"]

        r_zoa = client.post("/webhooks/zalo-oa", json={
            "event_name": "user_send_text",
            "sender": {"id": "oa_user_1"},
            "message": {"text": "Tư vấn giúp mình gói chuyển đổi số"},
        })
        assert r_zoa.status_code == 200
        assert r_zoa.json()["status"] == "processed"

        r_fb = client.get("/webhooks/facebook?hub.mode=subscribe&hub.verify_token=ictu_cdso_verify_2026&hub.challenge=CHALLENGE_OK")
        assert r_fb.status_code == 200
        assert r_fb.text == "CHALLENGE_OK"

        # 5b. Kiểm tra chế độ TAGGED_ONLY: Chỉ trả lời tài khoản được gắn nhãn AI
        client.post("/api/settings", json={"zalo_personal_filter_mode": "TAGGED_ONLY"})
        r_untagged = client.post("/webhooks/zalo-personal", json={
            "senderId": "uid_chua_gan_nhan",
            "senderName": "Người Lạ",
            "content": "Báo giá gói doanh nghiệp ngay cho anh",
        })
        assert r_untagged.status_code == 200
        assert r_untagged.json()["skipped"] is True
        assert r_untagged.json()["reason"] == "NOT_TAGGED_FOR_AI"

        # Gắn nhãn AI cho uid_chua_gan_nhan -> Bot lập tức hỗ trợ & trả lời
        r_tag = client.post("/api/tags", json={
            "zalo_id": "uid_chua_gan_nhan",
            "display_name": "Anh Hùng B2B",
            "tag_label": "KHACH_HANG_AI",
            "enabled": True,
        })
        assert r_tag.status_code == 200

        r_tagged = client.post("/webhooks/zalo-personal", json={
            "senderId": "uid_chua_gan_nhan",
            "senderName": "Anh Hùng B2B",
            "content": "Dùng thử được không em?",
        })
        assert r_tagged.status_code == 200
        assert r_tagged.json()["skipped"] is False
        assert "14 ngày dùng thử" in r_tagged.json()["reply_text"]
        tagged_lead_id = r_tagged.json()["lead_id"]

        # Kiểm tra gửi thủ công từ Web CRM -> vào outbox cho zalo_live_bridge.js đẩy thật ra Zalo
        r_manual = client.post(f"/api/leads/{tagged_lead_id}/reply", json={
            "content": "Em chào anh Hùng, em gửi mình lịch hẹn demo nhé!",
            "sender": "SALE",
        })
        assert r_manual.status_code == 200
        assert r_manual.json()["dispatched_external"] is True
        outbox = client.get("/api/zalo-personal/outbox").json()["items"]
        assert len(outbox) == 1
        assert outbox[0]["zalo_id"] == "uid_chua_gan_nhan"
        assert client.post(f"/api/zalo-personal/outbox/{outbox[0]['id']}/ack").json()["ok"] is True
        assert len(client.get("/api/zalo-personal/outbox").json()["items"]) == 0

        # 5b-2. Nhóm Zalo (GroupMessage): gắn nhãn 1 nhóm -> bất kỳ thành viên nào nhắn (không cần @ai) đều được trả lời
        client.post("/api/tags", json={
            "zalo_id": "group_123456",
            "display_name": "Nhóm Tư Vấn SME",
            "tag_label": "NHOM_ZALO_AI",
            "enabled": True,
        })
        r_grp = client.post("/webhooks/zalo-personal", json={
            "senderId": "group_123456",
            "senderName": "Thành viên Minh",
            "content": "Cho hỏi dùng thử gói này được không?",
            "isGroup": True,
            "groupId": "group_123456",
            "groupName": "Nhóm Tư Vấn SME",
        })
        assert r_grp.status_code == 200
        assert r_grp.json()["skipped"] is False
        assert r_grp.json()["reply_text"]
        grp_lead_id = r_grp.json()["lead_id"]

        r_grp_manual = client.post(f"/api/leads/{grp_lead_id}/reply", json={
            "content": "Chào cả nhóm, bên mình gửi bảng giá nhé",
            "sender": "SALE",
        })
        assert r_grp_manual.status_code == 200
        grp_outbox = client.get("/api/zalo-personal/outbox").json()["items"]
        assert grp_outbox[0]["thread_type"] == 1
        assert grp_outbox[0]["zalo_id"] == "group_123456"
        client.post(f"/api/zalo-personal/outbox/{grp_outbox[0]['id']}/ack")

        # 5b-3. Khi chế độ là SMART_INTENT nhưng nhóm ĐÃ gắn nhãn #ai -> thành viên nhắn câu ngắn ("sao") vẫn trả lời ngay
        client.post("/api/settings", json={"zalo_personal_filter_mode": "SMART_INTENT"})
        client.post("/api/tags", json={
            "zalo_id": "group_smart_tagged",
            "display_name": "Nhóm Mới Đã Gắn Nhãn",
            "tag_label": "NHOM_ZALO_AI",
            "enabled": True,
        })
        r_grp_short = client.post("/webhooks/zalo-personal", json={
            "senderId": "group_smart_tagged",
            "senderName": "Thành viên Duyên",
            "content": "sao",
            "isGroup": True,
            "groupId": "group_smart_tagged",
            "groupName": "Nhóm Mới Đã Gắn Nhãn",
        })
        assert r_grp_short.status_code == 200
        assert r_grp_short.json()["skipped"] is False
        assert r_grp_short.json()["reply_text"]

        # 5c. Kiểm tra endpoint chẩn đoán AI khi chưa có key
        r_ai_test = client.post("/api/settings/test-ai")
        assert r_ai_test.status_code == 200
        assert "ok" in r_ai_test.json()
        assert "source" in r_ai_test.json()

        # 6. Xuất file Excel thật
        r_xlsx = client.get("/api/export/excel")
        assert r_xlsx.status_code == 200
        assert len(r_xlsx.content) > 1000

        # 7. Xóa item KB vừa tạo, test xóa 1 lead nháp & kiểm tra dữ liệu vẫn bền vững trong SQLite
        assert client.delete(f"/api/kb/{kb_id}").status_code == 200
        assert client.delete(f"/api/leads/{grp_lead_id}").json()["deleted"] is True
        assert len(db_mod.list_leads()) >= 22
