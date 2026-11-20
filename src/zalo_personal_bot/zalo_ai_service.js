/**
 * HỆ THỐNG TRỢ LÝ AI TỰ ĐỘNG PHẢN HỒI ZALO CÁ NHÂN 24/7
 * Tác giả: Lê Hồng Sơn (DTC235200647) - Nhóm trưởng Đề tài Chuyển đổi số ICTU
 * Kỹ thuật: Zalo WebSocket Protocol + Gemini REST API (Native Fetch) + Human Behavior Delay
 */

const fs = require('fs');
const path = require('path');

// 1. Tải cấu hình
const configPath = path.join(__dirname, 'config.json');
let config = {};
if (fs.existsSync(configPath)) {
    config = JSON.parse(fs.readFileSync(configPath, 'utf8'));
} else {
    config = JSON.parse(fs.readFileSync(path.join(__dirname, 'config.example.json'), 'utf8'));
}

const SYSTEM_INSTRUCTION = `
Bạn là Trợ lý tư vấn bán hàng chuyên nghiệp của doanh nghiệp.
Mục tiêu: Trả lời ngắn gọn (2-3 câu), thân thiện, khéo léo giải đáp thắc mắc và gợi mở xin số điện thoại để chuyên viên tư vấn chi tiết.
Tri thức doanh nghiệp: ${config.BOT_CONFIG?.company_knowledge_base}
Quy tắc:
- Không trả lời quá dài.
- Xưng hô em/mình và gọi khách là anh/chị.
- Nếu khách chê giá cao: Nhấn mạnh vào chính sách cam kết hiệu quả và thanh toán linh hoạt 2 đợt.
`;

/**
 * Gọi Gemini REST API bằng Native fetch của Node.js (Không cần cài thư viện)
 */
async function generateAiReply(customerMessage, senderName = 'Khách hàng') {
    const apiKey = config.GEMINI_API_KEY;
    if (!apiKey || apiKey === 'YOUR_GEMINI_API_KEY_HERE') {
        // Mock phản hồi chuyên nghiệp trong môi trường thử nghiệm
        return `Dạ em chào ${senderName}! Bên em có giải pháp tinh gọn giúp gom toàn bộ dữ liệu khách hàng từ Zalo, Web về một chỗ và có AI tự động gợi ý tin nhắn tư vấn trong 2 phút ạ. Gói chuẩn bên em là 5.000.000 VNĐ có cam kết đồng hành 1-1. Em xin phép kết nối hỗ trợ demo cho bên mình nhé ạ!`;
    }

    try {
        const url = `https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key=${apiKey}`;
        const payload = {
            contents: [{
                parts: [{ text: `${SYSTEM_INSTRUCTION}\n\nKhách hàng (${senderName}) vừa nhắn: "${customerMessage}"\nHãy soạn câu trả lời phù hợp nhất:` }]
            }]
        };

        const res = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await res.json();
        return data.candidates?.[0]?.content?.parts?.[0]?.text?.trim() || 
               'Dạ em chào anh/chị ạ! Em xin phép liên hệ hỗ trợ mình ngay sau ít phút nhé ạ!';
    } catch (error) {
        console.error('Lỗi gọi Gemini API:', error.message);
        return 'Dạ em chào anh/chị! Em đã ghi nhận yêu cầu của mình và sẽ phản hồi chi tiết lại ngay ạ!';
    }
}

/**
 * Giả lập độ trễ soạn tin nhắn như người thật (2 - 4 giây)
 */
function sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

function getRandomDelay(min = 2000, max = 4000) {
    return Math.floor(Math.random() * (max - min + 1)) + min;
}

/**
 * Xử lý tin nhắn đến từ Zalo cá nhân
 */
async function handleIncomingZaloMessage(messageEvent, zaloClient) {
    const { senderId, senderName, content } = messageEvent;

    console.log(`\n[TIN NHẮN ĐẾN] Từ ${senderName} (${senderId}): "${content}"`);

    // 1. Phân tích nội dung và sinh câu trả lời bằng AI
    console.log('-> AI đang phân tích và tạo kịch bản phản hồi...');
    const aiReply = await generateAiReply(content, senderName);

    // 2. Giả lập độ trễ đang soạn tin nhắn (Tránh bị Zalo quét bot)
    const delayTime = getRandomDelay(config.BOT_CONFIG?.typing_delay_min_ms, config.BOT_CONFIG?.typing_delay_max_ms);
    console.log(`-> Bật trạng thái Typing... (Chờ ${delayTime}ms để giả lập người thật)`);
    await sleep(delayTime);

    // 3. Gửi tin nhắn phản hồi qua Zalo Client
    console.log(`[ĐÃ GỬI PHẢN HỒI QUA ZALO]:\n"${aiReply}"`);
    if (zaloClient && typeof zaloClient.sendMessage === 'function') {
        await zaloClient.sendMessage(senderId, aiReply);
    }
    return aiReply;
}

module.exports = {
    generateAiReply,
    handleIncomingZaloMessage,
    getRandomDelay
};

// Chạy thử nghiệm sandbox
if (require.main === module) {
    console.log('=== KHỞI ĐỘNG MODULE ZALO PERSONAL AI BOT (SANDBOX) ===');
    const mockMessage = {
        senderId: 'khach_hang_0987xxxx',
        senderName: 'Anh Hoàng Minh',
        content: 'Bên mình có giải pháp nào giúp tự động trả lời tin nhắn Zalo không em, chi phí thế nào?'
    };

    handleIncomingZaloMessage(mockMessage, {
        sendMessage: (id, text) => console.log(`(*) Giao thức WebSocket gửi thành công tới ID: ${id}\n`)
    });
}
