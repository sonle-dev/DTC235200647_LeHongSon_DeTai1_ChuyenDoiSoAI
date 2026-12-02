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
  console.log("[2/3] Đăng nhập Zalo thành công! Hỗ trợ cả chat 1-1 và Nhóm Zalo (gõ #ai hoặc #stop để bật/tắt).");

  const groupNameCache = new Map();
  let filterMode = "TAGGED_ONLY";
  const taggedIds = new Set();

  async function syncFilterAndTags() {
    try {
      const [stResp, tgResp] = await Promise.all([
        fetch(`${baseApiUrl}/api/settings`),
        fetch(`${baseApiUrl}/api/tags`),
      ]);
      if (stResp.ok) {
        const stData = await stResp.json();
        filterMode = (stData?.settings?.zalo_personal_filter_mode || "SMART_INTENT").toUpperCase();
      }
      if (tgResp.ok) {
        const tgData = await tgResp.json();
        taggedIds.clear();
        for (const t of tgData?.tags || []) {
          if (t.enabled) {
            if (t.zalo_id) taggedIds.add(String(t.zalo_id).trim().toLowerCase());
            if (t.display_name) taggedIds.add(String(t.display_name).trim().toLowerCase());
          }
        }
      }
    } catch (_) {}
  }
  await syncFilterAndTags();
  setInterval(syncFilterAndTags, 4000);

  async function resolveGroupName(groupId) {
    if (groupNameCache.has(groupId)) return groupNameCache.get(groupId);
    try {
      const gInfo = await api.getGroupInfo(groupId);
      const name = gInfo?.gridInfoMap?.[groupId]?.name || `Nhóm ${groupId.slice(-4)}`;
      groupNameCache.set(groupId, name);
      return name;
    } catch (_) {
      return `Nhóm ${groupId.slice(-4)}`;
    }
  }

  api.listener.on("message", async (message) => {
    try {
      const isGroup = message.type === MessageType.GroupMessage;
      if (message.type !== MessageType.DirectMessage && !isGroup) return;
      if (typeof message.data?.content !== "string") return;

      const threadId = String(message.threadId);
      const senderUid = String(message.data.uidFrom || threadId);
      let senderName = String(message.data.dName || senderUid);
      const content = message.data.content.trim();
      if (!content) return;

      // Lệnh gắn/gỡ nhãn nhanh do chính chủ tài khoản gõ trong khung chat 1-1 hoặc Nhóm
      if (message.isSelf) {
        const cmd = content.toLowerCase();
        if (cmd === "#ai" || cmd === "#bat" || cmd === "#stop" || cmd === "#tat") {
          let targetName = threadId;
          if (isGroup) {
            targetName = await resolveGroupName(threadId);
          } else {
            try {
              const info = await api.getUserInfo(threadId);
              const prof = info?.changed_profiles?.[threadId];
              if (prof) targetName = prof.displayName || prof.zaloName || threadId;
            } catch (_) {}
          }

          const enableFlag = (cmd === "#ai" || cmd === "#bat");
          await fetch(`${baseApiUrl}/api/tags`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ zalo_id: threadId, display_name: targetName, tag_label: isGroup ? "NHOM_ZALO_AI" : "KHACH_HANG_AI", enabled: enableFlag }),
          });
          if (enableFlag) {
            taggedIds.add(threadId.toLowerCase());
            if (targetName) taggedIds.add(targetName.toLowerCase());
            console.log(`\n[ĐÃ GẮN NHÃN AI] ${isGroup ? "Nhóm" : "Tài khoản"} ${targetName} (${threadId}) -> Mọi thành viên nhắn vào sẽ được AI tự trả lời!`);
          } else {
            taggedIds.delete(threadId.toLowerCase());
            if (targetName) taggedIds.delete(targetName.toLowerCase());
            console.log(`\n[ĐÃ GỠ NHÃN AI] ${isGroup ? "Nhóm" : "Tài khoản"} ${targetName} (${threadId}) -> AI đã tắt hỗ trợ.`);
          }
          try { await api.undo(message); } catch (_) {}
        }
        return;
      }

      // Ở chế độ TAGGED_ONLY: bỏ qua im lặng ngay tại nguồn mọi nhóm/nick chưa gắn nhãn #ai (không spam log)
      if (filterMode === "TAGGED_ONLY" && !taggedIds.has(threadId.toLowerCase())) {
        return;
      }

      const groupName = isGroup ? await resolveGroupName(threadId) : "";
      if (isGroup && senderName === senderUid) {
        try {
          const info = await api.getUserInfo(senderUid);
          const prof = info?.changed_profiles?.[senderUid];
          if (prof) senderName = prof.displayName || prof.zaloName || senderName;
        } catch (_) {}
      }

      const resp = await fetch(webhookUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          senderId: threadId,
          senderName,
          content,
          isGroup,
          groupId: isGroup ? threadId : "",
          groupName,
        }),
      });

      if (!resp.ok) {
        console.error("[LỖI BACKEND]:", resp.status, await resp.text());
        return;
      }

      const data = await resp.json();
      if (data.skipped) {
        return;
      }

      console.log(`\n[ZALO INBOUND${isGroup ? ` • NHÓM: ${groupName}` : ""}] Từ ${senderName} (${threadId}): "${content}"`);
      console.log(`-> AI Lead Score: ${data.scoring?.tier} (${data.scoring?.score}/100) | Mã: ${data.lead_id}`);

      if (data.auto_reply_enabled && data.reply_text) {
        const delayMs = randomDelay(2200, 4000);
        console.log(`-> Giả lập độ trễ người thật ${delayMs}ms trước khi gửi...`);
        await sleep(delayMs);

        await api.sendMessage(data.reply_text, message.threadId, message.type);
        console.log(`[ZALO ĐÃ TRẢ LỜI${isGroup ? ` • NHÓM` : ""}]: "${data.reply_text}"`);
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
        const targetType = item.thread_type === 1 ? MessageType.GroupMessage : MessageType.DirectMessage;
        await api.sendMessage(item.content, item.zalo_id, targetType);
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
