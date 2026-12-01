"""Kiểm thử tự động cho hệ thống MVP AI Sale & Marketing."""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient

APP_DIR = Path(__file__).resolve().parents[1]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from app import app  # noqa: E402
from engine import compute_roi, load_survey_leads, mask_pii, score_lead  # noqa: E402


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


def test_load_survey_leads_from_excel():
    leads = load_survey_leads()
    assert len(leads) == 20
    assert leads[0]["ma_kh"] == "KH-001"


def test_compute_roi_baseline():
    roi = compute_roi()
    assert roi["leads_count"] == 400
    assert roi["extra_deals"] == 16
    assert roi["net_profit"] == 75_000_000
    assert roi["roi_pct"] == 1500.0
    assert "SCALE" in roi["lifecycle_gate"]


def test_api_endpoints_end_to_end():
    client = TestClient(app)
    r_home = client.get("/")
    assert r_home.status_code == 200
    assert "HỆ THỐNG AI COPILOT" in r_home.text

    r_ov = client.get("/api/overview")
    assert r_ov.status_code == 200
    data = r_ov.json()
    assert data["total_leads"] >= 20
    assert len(data["closed_loop_channels"]) >= 3

    r_an = client.post("/api/analyze", json={
        "customer_name": "Anh Bình",
        "phone": "0988111222",
        "channel": "Zalo OA",
        "message": "Báo giá gói doanh nghiệp B2B giúp anh số 0988111222",
    })
    assert r_an.status_code == 200
    an_data = r_an.json()
    assert an_data["zero_trust_masking"]["masked_phone"] == "0988***222"
    assert "0988111222" not in an_data["zero_trust_masking"]["masked_message_sent_to_ai"]
    assert an_data["scoring"]["tier"] == "HOT"
