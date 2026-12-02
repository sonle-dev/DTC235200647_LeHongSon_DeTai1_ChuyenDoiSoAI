/**
 * ZALO PERSONAL LIVE WEBSOCKET BRIDGE (THỰC CHIẾN)
 * Hỗ trợ gắn nhãn trực tiếp trên Zalo bằng lệnh #ai / #stop (tự động thu hồi tin nhắn lệnh)
 * hoặc gắn nhãn trên Dashboard Web (Chế độ TAGGED_ONLY).
 */

const fs = require("fs");
const path = require("path");
const { Zalo, MessageType } = require("zca-js");

const SESSION_PATH = path.join(__dirname, "zalo_session.json");

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function randomDelay(minMs = 2200, maxMs = 4000) {
  return Math.floor(Math.random() * (maxMs - minMs + 1)) + minMs;
}

async function startBridge() {
  if (!fs.existsSync(SESSION_PATH)) {
    console.error("[LỖI] Chưa có file zalo_session.json.");
    process.exit(1);
  }

  const session = JSON.parse(fs.readFileSync(SESSION_PATH, "utf8"));
  const webhookUrl = session.backendWebhookUrl || "http://127.0.0.1:8000/webhooks/zalo-personal";
  const baseApiUrl = webhookUrl.replace(/\/webhooks\/zalo-personal$/, "");

  console.log("[1/3] Đang đăng nhập phiên Zalo Cá nhân (selfListen: true)...");
  const zalo = new Zalo(
    {
      imei: session.imei,
      cookie: session.cookie,
      userAgent: session.userAgent,
    },
    { selfListen: true }
  );

  const api = await zalo.login();
  console.log("[2/3] Đăng nhập Zalo thành công! Gõ #ai hoặc #stop trong khung chat bất kỳ để gắn/gỡ nhãn AI.");

  api.listener.on("message", async (message) => {
    try {
      if (message.type !== MessageType.DirectMessage) return;
      if (typeof message.data?.content !== "string") return;

      const senderId = String(message.threadId);
      const senderName = String(message.data.dName || senderId);
      const content = message.data.content.trim();
      if (!content) return;

      // Lệnh gắn/gỡ nhãn nhanh do chính chủ tài khoản gõ trong khung chat Zalo
      if (message.isSelf) {
        const cmd = content.toLowerCase();
        if (cmd === "#ai" || cmd === "#bat" || cmd === "#stop" || cmd === "#tat") {
          let targetName = senderId;
          try {
            const info = await api.getUserInfo(senderId);
            const prof = info?.changed_profiles?.[senderId];
            if (prof) targetName = prof.displayName || prof.zaloName || senderId;
          } catch (_) {}

          const enableFlag = (cmd === "#ai" || cmd === "#bat");
          await fetch(`${baseApiUrl}/api/tags`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ zalo_id: senderId, display_name: targetName, tag_label: "KHACH_HANG_AI", enabled: enableFlag }),
          });
          if (enableFlag) {
            console.log(`\n[ĐÃ GẮN NHÃN AI] Tài khoản ${targetName} (${senderId}) -> AI sẽ tự động hỗ trợ người này!`);
          } else {
            console.log(`\n[ĐÃ GỠ NHÃN AI] Tài khoản ${targetName} (${senderId}) -> AI đã tắt hỗ trợ cho người này.`);
          }
          try { await api.undo(message); } catch (_) {}
        }
        return;
      }

      console.log(`\n[ZALO INBOUND] Từ ${senderName} (${senderId}): "${content}"`);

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
        console.log(`-> [BỎ QUA] Lý do: ${data.reason} (Chưa gắn nhãn AI / không phải khách hàng)`);
        return;
      }

      console.log(`-> AI Lead Score: ${data.scoring?.tier} (${data.scoring?.score}/100) | Mã: ${data.lead_id}`);

      if (data.auto_reply_enabled && data.reply_text) {
        const delayMs = randomDelay(2200, 4000);
        console.log(`-> Giả lập độ trễ người thật ${delayMs}ms trước khi gửi...`);
        await sleep(delayMs);

        await api.sendMessage(data.reply_text, message.threadId, MessageType.DirectMessage);
        console.log(`[ZALO ĐÃ TRẢ LỜI]: "${data.reply_text}"`);
      }
    } catch (err) {
      console.error("[LỖI XỬ LÝ TIN NHẮN]:", err.message);
    }
  });

  api.listener.on("error", (err) => {
    console.error("[LỖI WEBSOCKET ZALO]:", err);
  });

  api.listener.on("closed", () => {
    console.error("\n[NGẮT KẾT NỐI ZALO] Zalo Web chỉ cho phép 1 kết nối chạy cùng lúc.");
    console.error("-> Hãy ĐÓNG tab trình duyệt https://chat.zalo.me đi (chỉ dùng app Zalo trên điện thoại hoặc Zalo PC), sau đó chạy lại Bridge.");
  });

  api.listener.start();
  console.log("[3/3] Bridge đã sẵn sàng hoạt động 24/7!");

  // Polling tin nhắn Sale gửi thủ công từ Web Dashboard -> đẩy thật ra Zalo Cá nhân
  let sendingOutbox = false;
  setInterval(async () => {
    if (sendingOutbox) return;
    sendingOutbox = true;
    try {
      const res = await fetch(`${baseApiUrl}/api/zalo-personal/outbox`);
      if (!res.ok) return;
      const payload = await res.json();
      for (const item of payload.items || []) {
        await api.sendMessage(item.content, item.zalo_id, MessageType.DirectMessage);
        await fetch(`${baseApiUrl}/api/zalo-personal/outbox/${item.id}/ack`, { method: "POST" });
        console.log(`[WEB SALE -> ZALO] Đã gửi tới ${item.zalo_id}: "${item.content}"`);
      }
    } catch (err) {
      console.error("[LỖI OUTBOX ZALO]:", err.message);
    } finally {
      sendingOutbox = false;
    }
  }, 2000);
}

startBridge().catch((err) => {
  console.error("[KHỞI ĐỘNG THẤT BẠI]:", err.message);
  process.exit(1);
});
