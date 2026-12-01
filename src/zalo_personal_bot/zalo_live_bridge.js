/**
 * ZALO PERSONAL LIVE WEBSOCKET BRIDGE (THỰC CHIẾN)
 * Kết nối trực tiếp tài khoản Zalo cá nhân (zca-js v1.3.8) -> Backend FastAPI AI Engine.
 *
 * Cách chạy:
 * 1. Sao chép zalo_session.example.json thành zalo_session.json và điền imei, userAgent, cookie từ chat.zalo.me.
 * 2. Chạy Backend AI: python src/mvp_app/app.py
 * 3. Chạy Bridge này: node src/zalo_personal_bot/zalo_live_bridge.js
 */

const fs = require("fs");
const path = require("path");
const { Zalo, MessageType } = require("zca-js");

const SESSION_PATH = path.join(__dirname, "zalo_session.json");

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function randomDelay(minMs = 2000, maxMs = 4000) {
  return Math.floor(Math.random() * (maxMs - minMs + 1)) + minMs;
}

async function startBridge() {
  if (!fs.existsSync(SESSION_PATH)) {
    console.error("[LỖI] Chưa có file zalo_session.json.");
    console.error("-> Hãy copy file zalo_session.example.json thành zalo_session.json và điền imei + cookie Zalo Web.");
    process.exit(1);
  }

  const session = JSON.parse(fs.readFileSync(SESSION_PATH, "utf8"));
  const webhookUrl = session.backendWebhookUrl || "http://127.0.0.1:8000/webhooks/zalo-personal";

  console.log("[1/3] Đang đăng nhập phiên Zalo Cá nhân...");
  const zalo = new Zalo({
    imei: session.imei,
    cookie: session.cookie,
    userAgent: session.userAgent,
  });

  const api = await zalo.login();
  console.log("[2/3] Đăng nhập Zalo thành công! Đang lắng nghe tin nhắn 1-1...");

  api.listener.on("message", async (message) => {
    try {
      // Chỉ xử lý tin nhắn đến trực tiếp từ khách hàng (Inbound DirectMessage), bỏ qua nhóm và tin tự gửi
      if (message.isSelf) return;
      if (message.type !== MessageType.DirectMessage) return;
      if (typeof message.data?.content !== "string") return;

      const senderId = String(message.threadId);
      const senderName = String(message.data.dName || senderId);
      const content = message.data.content.trim();
      if (!content) return;

      console.log(`\n[ZALO INBOUND] Từ ${senderName} (${senderId}): "${content}"`);

      // Gửi sang hệ thống FastAPI AI (Masking + Lead Scoring + RAG + Lưu SQLite)
      const resp = await fetch(webhookUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ senderId, senderName, content }),
      });

      if (!resp.ok) {
        console.error("[LỖI BACKEND]:", resp.status, await resp.text());
        return;
      }

      const data = await resp.json();
      if (data.skipped) {
        console.log(`-> [BỎ QUA - KHÔNG PHẢI KHÁCH HÀNG] Lý do: ${data.reason} (Giữ nguyên chat riêng tư)`);
        return;
      }

      console.log(`-> AI Lead Score: ${data.scoring?.tier} (${data.scoring?.score}/100) | Mã: ${data.lead_id}`);

      if (data.auto_reply_enabled && data.reply_text) {
        const delayMs = randomDelay(2200, 4000);
        console.log(`-> Giả lập độ trễ người thật ${delayMs}ms trước khi gửi...`);
        await sleep(delayMs);

        await api.sendMessage(data.reply_text, message.threadId, MessageType.DirectMessage);
        console.log(`[ZALO ĐÃ TRẢ LỜI]: "${data.reply_text}"`);
      } else {
        console.log("-> Chế độ tự động trả lời đang tắt, Sale trả lời trên Dashboard.");
      }
    } catch (err) {
      console.error("[LỖI XỬ LÝ TIN NHẮN]:", err.message);
    }
  });

  api.listener.on("error", (err) => {
    console.error("[LỖI WEBSOCKET ZALO]:", err);
  });

  api.listener.start();
  console.log("[3/3] Bridge đã sẵn sàng hoạt động 24/7!");
}

startBridge().catch((err) => {
  console.error("[KHỞI ĐỘNG THẤT BẠI]:", err.message);
  process.exit(1);
});
