// htp-crm-bot — Zalo group bot sidecar (zca-js, unofficial personal-account API).
//
// Bridges the family Zalo group <-> htp-crm over a tiny internal HTTP API,
// authenticated with a shared secret (X-Bot-Token). Every outbound call to
// the CRM is best-effort; every inbound call from Zalo is defensive — a dead
// or misbehaving Zalo session must never crash this process, and a dead CRM
// must never crash the listener.
//
// Session persists to /app/data/creds.json (cookie/imei/userAgent) so a
// container restart doesn't require rescanning the QR code. First run (or a
// dead/banned session) falls back to loginQR(), written to /app/data/qr.png
// and served at GET /qr for the CRM's /zalo admin page to display.
import fs from "node:fs";
import http from "node:http";
import os from "node:os";
import path from "node:path";
import { Zalo, ThreadType, LoginQRCallbackEventType, SyncDeviceStatus } from "zca-js";

const DATA_DIR = process.env.DATA_DIR || "/app/data";
const CREDS_PATH = path.join(DATA_DIR, "creds.json");
const QR_PATH = path.join(DATA_DIR, "qr.png");
const DIGEST_PATH = path.join(DATA_DIR, "last-digest.txt");
// Every 1:1 message of the dm account, in and out, one JSON line each: what "sao luu" exports.
const DM_LOG_PATH = path.join(DATA_DIR, "dm-log.jsonl");
// Retail catalog sent by /send-catalog (htp/catalog/catalog-htp.pdf, KH prices
// only — never the đại lý list). Lives on the data volume so a new catalog is a
// file copy, not an image rebuild.
const CATALOG_PATH = process.env.CATALOG_PATH || path.join(DATA_DIR, "catalog-htp.pdf");
// One catalog per product line next to it (catalog-htp-<line>.pdf); the CRM picks
// the line from the website page the customer asked on. Whitelist: `line` arrives
// in a request body and becomes a file path.
const CATALOG_LINES = new Set(["cua-cuon", "cua-keo", "nhom-kinh"]);
const PORT = Number(process.env.PORT || 8100);
const CRM_URL = process.env.CRM_URL || "http://htp-crm-app:8000";
const BOT_TOKEN = process.env.BOT_TOKEN || "";
const TELEGRAM_BOT_TOKEN = process.env.TELEGRAM_BOT_TOKEN || "";
const TELEGRAM_CHAT_ID = process.env.TELEGRAM_CHAT_ID || "";
const GROUP_THREAD_ID = process.env.GROUP_THREAD_ID || "";
// Two groups (Hughie, 12/11/2026). GROUP_THREAD_ID = "Hưng Thành Phát", production
// only: đơn hàng sản xuất, the chờ-sản-xuất list, viec/xong. WEB_GROUP_THREAD_ID =
// "Khách hàng qua web", everything customer-facing: website leads, catalog status,
// customer replies to this account, chăm sóc khách, nhac. Unset → falls back to the
// main group so nothing is ever dropped.
const WEB_GROUP_THREAD_ID = process.env.WEB_GROUP_THREAD_ID || "";
const groupId = (group) => (group === "web" && WEB_GROUP_THREAD_ID ? WEB_GROUP_THREAD_ID : GROUP_THREAD_ID);
// Two Zalo accounts, one image (Hughie, 30/11/2026). BOT_ROLE=group is Hughie's own
// Zalo: it alone reads the two groups and posts everything but DM forwards, and never messages a stranger.
// BOT_ROLE=dm is the burner SIM: it alone messages strangers (catalog, Gửi Zalo), so a
// ban for that can't take Hughie's Zalo or the groups with it. Unset = one account
// doing both, the old setup. A typo must not quietly mean "both" on Hughie's Zalo.
const ROLE = process.env.BOT_ROLE || "";
if (!["", "group", "dm"].includes(ROLE)) throw new Error(`BOT_ROLE must be group, dm or unset, not "${ROLE}"`);
const DOES_GROUP = ROLE !== "dm";
const DOES_DM = ROLE !== "group";
// The group bot (same .env as the CRM): a dm bot hands it customer replies for the web group.
const BOT_URL = process.env.BOT_URL || "";
const DIGEST_HOUR = Number(process.env.DIGEST_HOUR || 7);
const DIGEST_MINUTE = Number(process.env.DIGEST_MINUTE || 30);
const RECONNECT_MS = 60_000;

fs.mkdirSync(DATA_DIR, { recursive: true });

const state = {
    loggedIn: false,
    awaitingQR: false,
    lastEventAt: null,
};

let api = null;
let lastDigestDate = loadLastDigestDate();
let reconnectTimer = null;
let offlineSince = null; // when the session dropped; cleared on the next login

function log(...args) {
    console.log(new Date().toISOString(), ...args);
}

function localDateStr(d) {
    const y = d.getFullYear();
    const m = String(d.getMonth() + 1).padStart(2, "0");
    const day = String(d.getDate()).padStart(2, "0");
    return `${y}-${m}-${day}`;
}

function loadCredentials() {
    if (!fs.existsSync(CREDS_PATH)) return null;
    try {
        const raw = JSON.parse(fs.readFileSync(CREDS_PATH, "utf-8"));
        if (raw.cookie && raw.imei && raw.userAgent) return raw;
    } catch (e) {
        log("creds.json unreadable, ignoring:", e.message);
    }
    return null;
}

function saveCredentials(context) {
    const creds = {
        cookie: context.cookie.toJSON()?.cookies || [],
        imei: context.imei,
        userAgent: context.userAgent,
    };
    fs.writeFileSync(CREDS_PATH, JSON.stringify(creds, null, 2), "utf-8");
}

function clearCredentials() {
    try {
        fs.unlinkSync(CREDS_PATH);
    } catch {
        // nothing to clean up
    }
}

// "Already sent today's digest" has to outlive the process, next to creds.json
// on the same volume. Held in memory only, every container start after
// DIGEST_HOUR:DIGEST_MINUTE sent the family a second copy of the work list —
// so every redeploy did — while a bot that died at 07:25 skipped the day and
// came back thinking it had already sent.
function loadLastDigestDate() {
    try {
        return fs.readFileSync(DIGEST_PATH, "utf-8").trim() || null;
    } catch {
        return null;
    }
}

function saveLastDigestDate(dateStr) {
    try {
        fs.writeFileSync(DIGEST_PATH, dateStr, "utf-8");
    } catch (e) {
        log("could not persist digest date:", e.message);
    }
}

function scheduleReconnect() {
    offlineSince ??= Date.now();
    state.loggedIn = false;
    api = null;
    if (reconnectTimer) return;
    reconnectTimer = setTimeout(() => {
        reconnectTimer = null;
        connect();
    }, RECONNECT_MS);
}

async function crmPost(pathName, body) {
    const res = await fetch(`${CRM_URL}${pathName}`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Bot-Token": BOT_TOKEN },
        body: JSON.stringify(body),
    });
    if (!res.ok) throw new Error(`CRM ${pathName} -> ${res.status}`);
    return res.json();
}

async function crmGet(pathName) {
    const res = await fetch(`${CRM_URL}${pathName}`, {
        headers: { "X-Bot-Token": BOT_TOKEN },
    });
    if (!res.ok) throw new Error(`CRM ${pathName} -> ${res.status}`);
    return res.json();
}

// The group role runs on Hughie's own Zalo, so what he types on his phone arrives as
// isSelf, and so does every post this process makes. selfListen lets his own viec /
// xong / nhac through; ownPosts keeps the bot from reading its own posts back.
const ownPosts = new Set();
const imageDims = new Map(); // staged photo path -> {width, height}, for imageMetadataGetter

function sendGroup(text, threadId, attachments) {
    ownPosts.add(text);
    setTimeout(() => ownPosts.delete(text), 60_000);
    return api.sendMessage(attachments ? { msg: text, attachments } : { msg: text }, threadId, ThreadType.Group);
}

async function alertStranger(threadId, who, text) {
    if (!TELEGRAM_BOT_TOKEN || !TELEGRAM_CHAT_ID) return;
    try {
        const status = await api.getFriendRequestStatus(threadId);
        if (status?.is_friend === 0) {
            await alertTelegram(`💬 Người lạ nhắn vào Zalo bot: ${who}\n${text.slice(0, 300)}\nMở Zalo của bot để trả lời.`);
        }
    } catch {
        log("Zalo DM friend status lookup failed");
    }
}

// Customers message this account, which no one reads.
// Forward the message to the Khách hàng qua web group so a person answers from the
// shop's own Zalo. A photo goes as its link: zca-js attachments are local file
// paths, so a URL there would sink the whole forward.
// This account posts it itself (Hughie, 15/12/2026): a post from the group bot is a
// post from Hughie's own Zalo, which never rings his phone. The text goes in whole,
// so the group keeps the conversation that a fresh login on this account doesn't.
// No VND in group messages (locked decision): amounts are masked.
async function onDirectMessage(message) {
    if (message.isSelf || !api) return;
    const content = message.data.content;
    let photoUrl = null;
    let text = "";

    if (typeof content === "string") {
        text = content;
    } else if (content && typeof content === "object") {
        photoUrl = content.href || content.url || content.thumbUrl || null;
        text = [content.description, content.title].find((caption) => typeof caption === "string" && caption)
            || (photoUrl ? "Khách gửi kèm ảnh công trình/cửa" : "Khách gửi tệp tin");
    } else {
        text = "Khách gửi tin nhắn trực tiếp";
    }

    const who = message.data.dName || "Khách";
    state.lastEventAt = new Date().toISOString();
    const telegramAlert = alertStranger(message.threadId, who, text);
    if (!GROUP_THREAD_ID) return telegramAlert;

    const masked = text
        .replace(/\d[\d.,]*\s*(?:triệu|tr|nghìn|ngàn|k|vnđ|vnd|đ|₫)(?!\p{L})/giu, "[số tiền]")
        .slice(0, 2000);
    const photo = photoUrl ? `\n📷 ${photoUrl}` : "";
    const forward = `💬 Khách nhắn vào Zalo của bot: ${who}\n"${masked}"${photo}\n→ Trả lời khách bằng Zalo của cửa hàng hoặc gọi lại.`;
    try {
        await sendGroup(forward, groupId("web"));
    } catch (e) {
        // This account not in the web group (or Zalo refused): the group bot posts it instead.
        log("forward DM from this account failed:", e.message);
        if (!DOES_GROUP && BOT_URL) {
            try {
                const res = await fetch(`${BOT_URL}/send`, {
                    method: "POST",
                    headers: { "Content-Type": "application/json", "X-Bot-Token": BOT_TOKEN },
                    body: JSON.stringify({ text: forward, group: "web" }),
                });
                if (!res.ok) throw new Error(`group bot /send -> ${res.status}`);
            } catch (e2) {
                log("forward DM via group bot failed:", e2.message);
            }
        }
    }
    await telegramAlert;
}

// "sao luu" typed in Khách hàng qua web → this account's 1:1 chats of the last 30 days to a .txt
// file, kept in DATA_DIR/backups and sent to Hughie's Telegram (Hughie, 15/12/2026): a new phone
// login on this account doesn't bring its chats along. Telegram, not the group, so prices stay in
// it (no VND in group messages).
// "sao luu" reads dm-log.jsonl, written as the messages arrive, so it needs no phone (Hughie
// rarely has the bot phone). It misses what came in while this process was logged out.
// "dong bo" fills that gap from the phone, Zalo Web's "đồng bộ tin nhắn" (zca-js syncMessages):
// Zalo keeps chats on the phone, not its servers. The phone must be online and may ask to
// confirm on its screen; nothing on this side can confirm for it.
const BACKUP_CMDS = new Map([["sao luu", false], ["sao lưu", false], ["saoluu", false], ["backup", false],
    ["dong bo", true], ["đồng bộ", true], ["dongbo", true]]); // → from the phone?
const BACKUP_DAYS = 30;
let backingUp = false;

function logDM(message) {
    const c = message.data.content;
    const entry = { threadId: message.threadId, ts: Number(message.data.ts) || Date.now(),
        uidFrom: message.data.uidFrom, content: typeof c === "string" ? c : JSON.stringify(c ?? "") };
    try {
        fs.appendFileSync(DM_LOG_PATH, `${JSON.stringify(entry)}\n`);
    } catch (e) {
        log("dm log write failed:", e.message);
    }
}

// dm-log.jsonl → the same shape as syncMessages() conversations.
function loggedChats(since) {
    let lines = [];
    try {
        lines = fs.readFileSync(DM_LOG_PATH, "utf-8").split("\n");
    } catch {
        // no log yet
    }
    const chats = new Map();
    for (const line of lines) {
        let m;
        try {
            m = JSON.parse(line);
        } catch {
            continue; // blank or torn last line
        }
        if (m.ts < since) continue;
        if (!chats.has(m.threadId)) chats.set(m.threadId, { threadId: m.threadId, type: ThreadType.User, lastTs: 0, messages: [] });
        const chat = chats.get(m.threadId);
        chat.messages.push(m);
        chat.lastTs = Math.max(chat.lastTs, m.ts);
    }
    return [...chats.values()];
}

// Synced content is the text, or a JSON string for a photo, file or sticker.
function say(content) {
    if (!content.startsWith("{")) return content;
    try {
        const c = JSON.parse(content);
        return [c.title, c.description, c.href].filter((s) => typeof s === "string" && s).join(" ") || "[ảnh/tệp]";
    } catch {
        return content;
    }
}

function backupText(conversations, names, ownId, now) {
    const when = (ts) => new Date(Number(ts)).toLocaleString("vi-VN", { timeZone: "Asia/Ho_Chi_Minh" });
    let count = 0;
    const blocks = conversations.map((c) => {
        const lines = [...c.messages].sort((a, b) => a.ts - b.ts)
            .map((m) => `[${when(m.ts)}] ${m.uidFrom === ownId ? "Bot" : "Khách"}: ${say(String(m.content ?? ""))}`);
        count += lines.length;
        return `\n=== ${names[c.threadId] || c.threadId || "?"} ===\n${lines.join("\n")}`;
    });
    const head = `Sao lưu tin nhắn Zalo bot — ${when(now)} — ${count} tin, ${conversations.length} cuộc trò chuyện`;
    return { count, text: [head, ...blocks].join("\n") };
}

async function onBackupCommand(threadId, fromPhone) {
    if (backingUp) return;
    backingUp = true;
    try {
        const now = Date.now();
        const since = now - BACKUP_DAYS * 86_400_000;
        const synced = !fromPhone ? loggedChats(since) : (await api.syncMessages({
            from: since,
            onProgress: (p) => {
                if (p.type === "device_status" && p.status === SyncDeviceStatus.WaitingConfirm) {
                    sendGroup("📱 Mở Zalo số bot trên điện thoại, bấm đồng ý đồng bộ tin nhắn (trong 2 phút).", threadId)
                        .catch(() => {});
                }
            },
        })).conversations;
        const conversations = synced
            .filter((c) => c.type === ThreadType.User && c.messages.length)
            .sort((a, b) => b.lastTs - a.lastTs);
        const uids = conversations.map((c) => c.threadId).filter(Boolean);
        const names = {};
        try {
            const profiles = uids.length ? (await api.getUserInfo(uids)).changed_profiles || {} : {};
            for (const uid of uids) {
                const p = profiles[uid] || profiles[`${uid}_0`];
                if (p) names[uid] = p.displayName || p.zaloName;
            }
        } catch {
            log("backup: name lookup failed, using uids");
        }
        const { count, text } = backupText(conversations, names, api.getOwnId(), now);
        const file = path.join(DATA_DIR, "backups", `tin-nhan-${localDateStr(new Date(now))}-${now}.txt`);
        fs.mkdirSync(path.dirname(file), { recursive: true });
        fs.writeFileSync(file, text, "utf-8");
        let where = "chỉ lưu trên máy chủ (chưa cài Telegram)";
        if (TELEGRAM_BOT_TOKEN && TELEGRAM_CHAT_ID) {
            const form = new FormData();
            form.append("chat_id", TELEGRAM_CHAT_ID);
            form.append("caption", `Sao lưu Zalo bot: ${count} tin, ${conversations.length} cuộc trò chuyện`);
            form.append("document", new Blob([text]), path.basename(file));
            const res = await fetch(`https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendDocument`,
                { method: "POST", body: form, signal: AbortSignal.timeout(30_000) }).catch(() => null);
            where = res?.ok ? "đã gửi file qua Telegram" : `Telegram lỗi (${res?.status || "mạng"}), file vẫn lưu trên máy chủ`;
        }
        await sendGroup(`📦 Sao lưu xong${fromPhone ? " (từ điện thoại)" : ""}: ${count} tin nhắn, `
            + `${conversations.length} cuộc trò chuyện (${BACKUP_DAYS} ngày) — ${where}.`, threadId);
    } catch (e) {
        log("backup failed:", e.message);
        const hint = fromPhone ? " Điện thoại số bot phải có mạng và bấm đồng ý đồng bộ." : "";
        await sendGroup(`⚠️ Sao lưu lỗi (${String(e.message).slice(0, 120)}).${hint}`, threadId).catch(() => {});
    } finally {
        backingUp = false;
    }
}

async function onMessage(message) {
    // On the group role these are Hughie's own DMs: never forwarded anywhere.
    if (message.type === ThreadType.User) {
        if (!DOES_DM) return;
        logDM(message);
        return onDirectMessage(message);
    }
    if (message.type === ThreadType.Group && DOES_DM && WEB_GROUP_THREAD_ID && message.threadId === WEB_GROUP_THREAD_ID
        && typeof message.data.content === "string" && BACKUP_CMDS.has(message.data.content.trim().toLowerCase())) {
        return onBackupCommand(message.threadId, BACKUP_CMDS.get(message.data.content.trim().toLowerCase()));
    }
    if (message.type !== ThreadType.Group || !DOES_GROUP) return;
    if (message.isSelf && ownPosts.has(message.data.content)) return;
    if (typeof message.data.content !== "string") return;

    state.lastEventAt = new Date().toISOString();

    if (!GROUP_THREAD_ID) {
        log("discovery: group message threadId=", message.threadId, "uid=", message.data.uidFrom);
        return;
    }
    // Commands from either group; the CRM answers per group and the reply goes
    // back to the group it came from.
    let group;
    if (message.threadId === GROUP_THREAD_ID) group = "main";
    else if (WEB_GROUP_THREAD_ID && message.threadId === WEB_GROUP_THREAD_ID) group = "web";
    else return;

    try {
        const result = await crmPost("/bot/inbound", {
            uid: message.data.uidFrom,
            name: message.data.dName || "",
            text: message.data.content,
            group,
        });
        // "nhac" answers with replies[] — each draft goes out as its own
        // message so the family can long-press → forward one straight to a
        // customer chat. Small gap keeps ordering stable on Zalo's side.
        const replies = result ? result.replies || (result.reply ? [result.reply] : []) : [];
        for (let i = 0; i < replies.length; i++) {
            if (i > 0) await new Promise((resolve) => setTimeout(resolve, 400));
            await sendGroup(replies[i], message.threadId);
        }
    } catch (e) {
        log("inbound forward failed:", e.message);
    }
}

async function digestTick() {
    if (!state.loggedIn || !GROUP_THREAD_ID) return;
    const now = new Date();
    const nowMinutes = now.getHours() * 60 + now.getMinutes();
    const targetMinutes = DIGEST_HOUR * 60 + DIGEST_MINUTE;
    if (nowMinutes < targetMinutes) return;
    const todayStr = localDateStr(now);
    if (lastDigestDate === todayStr) return;

    try {
        // One message per job (texts[]) so each one can be pinned and replied
        // to on its own; `text` is the older single-message shape, kept as a
        // fallback for a CRM deployed before this bot.
        // texts = chờ-sản-xuất list → main group; web_texts = chăm sóc khách → web group.
        const data = await crmGet("/bot/digest");
        const batches = [
            [data.texts || (data.text ? [data.text] : []), groupId("main")],
            [data.web_texts || [], groupId("web")],
        ];
        for (const [msgs, thread] of batches) {
            for (let i = 0; i < msgs.length; i++) {
                if (i > 0) await new Promise((resolve) => setTimeout(resolve, 400));
                await sendGroup(msgs[i], thread);
            }
        }
        lastDigestDate = todayStr;
        saveLastDigestDate(todayStr);
    } catch (e) {
        log("digest send failed:", e.message);
    }
}

// zca-js only writes qr.png when the caller explicitly calls
// event.actions.saveToFile() from the callback — passing a callback opts out
// of the library's own auto-save. QRCodeExpired/QRCodeDeclined similarly need
// an explicit actions.retry() or the underlying promise just hangs (declined)
// or rejects the whole connect() attempt (expired), losing 60s to a full
// reconnect instead of looping straight to a fresh code.
function qrCallback(event) {
    switch (event.type) {
        case LoginQRCallbackEventType.QRCodeGenerated:
            event.actions.saveToFile(QR_PATH).then(() => log("QR code generated at", QR_PATH));
            break;
        case LoginQRCallbackEventType.QRCodeExpired:
            log("QR expired, generating a new one");
            event.actions.retry();
            break;
        case LoginQRCallbackEventType.QRCodeScanned:
            log("QR scanned, waiting for confirm on phone");
            break;
        case LoginQRCallbackEventType.QRCodeDeclined:
            log("QR login declined, generating a new one");
            event.actions.retry();
            break;
    }
}

// Hughie's Telegram when the bot needs a human. Nobody watches /zalo, so a bot
// waiting on a QR used to sit dead until someone noticed (audit 05/12). Best
// effort, like the CRM's _telegram(): it must never stop the bot.
async function alertTelegram(text) {
    if (!TELEGRAM_BOT_TOKEN || !TELEGRAM_CHAT_ID) return;
    try {
        const res = await fetch(`https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ chat_id: TELEGRAM_CHAT_ID, text }),
            signal: AbortSignal.timeout(10_000),
        });
        if (!res.ok) log("telegram alert failed:", res.status);
    } catch (e) {
        log("telegram alert failed"); // not e.message: it can quote the URL, token and all
    }
}

let sessionFailures = 0; // saved-session logins refused in a row; network errors don't count
let qrAlerted = false; // one Telegram per lost session, not one per QR attempt

function loginQR(zalo) {
    state.awaitingQR = true;
    if (!qrAlerted) {
        qrAlerted = true;
        alertTelegram(`⚠️ Zalo bot (${ROLE || "nhóm + tin riêng"}) mất đăng nhập. `
            + "Mở crm.hungthanhphat.vn/zalo để quét mã QR.");
    }
    return zalo.loginQR({ qrPath: QR_PATH, userAgent: "" }, qrCallback);
}

async function connect() {
    const zalo = new Zalo({
        // dm: its own sends and replies typed on the bot phone arrive too, for dm-log.jsonl.
        selfListen: ROLE !== "",
        // zca-js needs photo dimensions to send one; /send's caller supplies them, so no image library here.
        imageMetadataGetter: (p) => ({ ...imageDims.get(p), size: fs.statSync(p).size }),
    });
    const credentials = loadCredentials();
    let viaQR = false;

    try {
        if (credentials) {
            try {
                api = await zalo.login(credentials);
            } catch (e) {
                // A blip (DNS at container start, a Zalo hiccup) used to delete a good
                // creds.json and leave the bot on a QR nobody saw. Keep it and retry;
                // only a session refused 3 times in a row goes to QR.
                const network = /fetch failed|network|timeout|ENOTFOUND|EAI_AGAIN|ECONN|ETIMEDOUT|socket/i
                    .test(`${e?.message} ${e?.cause?.code || ""}`);
                if (network || ++sessionFailures < 3) {
                    log(`saved session login failed (${network ? "network" : `${sessionFailures}/3`}), retrying:`,
                        e?.message);
                    scheduleReconnect();
                    return;
                }
                log("saved session rejected 3 times, falling back to QR:", e?.message);
                clearCredentials();
                viaQR = true;
                api = await loginQR(zalo);
            }
        } else {
            viaQR = true;
            api = await loginQR(zalo);
        }
    } catch (e) {
        log("login failed:", e.message);
        state.awaitingQR = false;
        scheduleReconnect();
        return;
    }

    sessionFailures = 0;
    qrAlerted = false;
    state.awaitingQR = false;
    state.loggedIn = true;
    saveCredentials(api.getContext());
    // Customer DMs that came in while this account was logged out were never forwarded
    // (Hughie's "test", 15/12/2026). Say so in the web group; "sao luu" gets them from the phone.
    if (DOES_DM && GROUP_THREAD_ID && (viaQR || (offlineSince && Date.now() - offlineSince > 90_000))) {
        const since = offlineSince
            ? ` (mất kết nối từ ${new Date(offlineSince).toLocaleString("vi-VN", { timeZone: "Asia/Ho_Chi_Minh" })})` : "";
        sendGroup(`⚠️ Zalo bot vừa đăng nhập lại${since}. Tin khách nhắn vào bot lúc đó chưa vào nhóm: `
            + "khi có điện thoại bot, gõ dong bo để lấy lại.", groupId("web")).catch((e) => log("offline notice failed:", e.message));
    }
    offlineSince = null;

    const { listener } = api;
    listener.on("message", onMessage);
    listener.onConnected(() => log("listener connected"));
    listener.onClosed(() => {
        log("listener closed — reconnecting in 60s");
        scheduleReconnect();
    });
    listener.onError((err) => {
        log("listener error:", err?.message || err);
    });
    listener.start();

    log("bot ready — loggedIn=true, role=", ROLE || "both", "groupConfigured=", Boolean(GROUP_THREAD_ID));
}

if (DOES_GROUP) setInterval(digestTick, 60_000);

// Every minute: the CRM's lead callback check. Polled even while Zalo is logged
// out, because the CRM sends its 15-minute Telegram escalation itself; only the
// group alerts need this account.
async function slaTick() {
    try {
        const data = await crmGet("/bot/sla");
        if (!state.loggedIn || !GROUP_THREAD_ID) return;
        for (const msg of data.web_texts || []) {
            await sendGroup(msg, groupId("web"));
        }
    } catch (e) {
        log("sla tick failed:", e.message);
    }
}

// Group role only: each poll hands the alerts out, so a second poller would swallow them.
if (DOES_GROUP) setInterval(slaTick, 60_000);

const server = http.createServer((req, res) => {
    const url = new URL(req.url, `http://localhost:${PORT}`);

    if (url.pathname === "/health") {
        res.writeHead(200, { "Content-Type": "application/json" });
        res.end(JSON.stringify(state));
        return;
    }

    if (url.pathname === "/qr" && req.method === "GET") {
        if (!state.awaitingQR || !fs.existsSync(QR_PATH)) {
            res.writeHead(404);
            res.end();
            return;
        }
        res.writeHead(200, { "Content-Type": "image/png" });
        fs.createReadStream(QR_PATH).pipe(res);
        return;
    }

    // Read-only group list — which threadId is which Zalo group, and how many
    // people are in it. Needed when pointing the bot at a new group: onMessage
    // drops every thread except GROUP_THREAD_ID, so a group the bot was just
    // added to stays invisible until someone already knows its id.
    if (url.pathname === "/groups" && req.method === "GET") {  // both roles: shows whether the dm account is in the web group
        const token = req.headers["x-bot-token"] || "";
        if (!BOT_TOKEN || token !== BOT_TOKEN) {
            res.writeHead(403);
            res.end();
            return;
        }
        if (!state.loggedIn) {
            res.writeHead(503);
            res.end(JSON.stringify({ error: "bot chưa đăng nhập" }));
            return;
        }
        (async () => {
            try {
                const all = await api.getAllGroups();
                const ids = Object.keys(all.gridVerMap || {});
                const info = ids.length ? await api.getGroupInfo(ids) : { gridInfoMap: {} };
                const groups = Object.values(info.gridInfoMap || {}).map((g) => ({
                    id: g.groupId,
                    name: g.name,
                    members: g.totalMember,
                    current: g.groupId === GROUP_THREAD_ID,
                    web: g.groupId === WEB_GROUP_THREAD_ID,
                }));
                res.writeHead(200, { "Content-Type": "application/json" });
                res.end(JSON.stringify(groups));
            } catch (e) {
                res.writeHead(500);
                res.end(JSON.stringify({ error: e.message }));
            }
        })();
        return;
    }

    if (url.pathname === "/send" && req.method === "POST" && DOES_GROUP) {
        const token = req.headers["x-bot-token"] || "";
        if (!BOT_TOKEN || token !== BOT_TOKEN) {
            res.writeHead(403);
            res.end();
            return;
        }
        if (!state.loggedIn || !GROUP_THREAD_ID) {
            res.writeHead(503);
            res.end(JSON.stringify({ error: "bot not ready" }));
            return;
        }
        let body = "";
        req.on("data", (chunk) => (body += chunk));
        req.on("end", async () => {
            try {
                const { text, group, files } = JSON.parse(body || "{}");
                if (!text) {
                    res.writeHead(400);
                    res.end();
                    return;
                }
                // files: [{name, data: base64, width?, height?}] (content-machine's post kit).
                // zca-js attaches local paths only, so they are staged in a temp dir for the one send.
                let dir = null;
                let attachments = [];
                try {
                    if (Array.isArray(files) && files.length) {
                        dir = fs.mkdtempSync(path.join(os.tmpdir(), "send-"));
                        attachments = files.map((f) => {
                            const p = path.join(dir, path.basename(String(f.name)));
                            fs.writeFileSync(p, Buffer.from(String(f.data), "base64"));
                            if (f.width && f.height) imageDims.set(p, { width: f.width, height: f.height });
                            return p;
                        });
                    }
                    await sendGroup(text, groupId(group), attachments.length ? attachments : undefined);
                } finally {
                    attachments.forEach((p) => imageDims.delete(p));
                    if (dir) fs.rmSync(dir, { recursive: true, force: true });
                }
                res.writeHead(200, { "Content-Type": "application/json" });
                res.end(JSON.stringify({ status: "ok" }));
            } catch (e) {
                res.writeHead(500);
                res.end(JSON.stringify({ error: e.message }));
            }
        });
        return;
    }

    // Direct message to one customer — the CRM's one-tap "Gửi Zalo" on a
    // quote-followup / review-ask card. Resolves a phone number to a Zalo uid
    // (works when the bot account is already FRIENDS with that number) and DMs
    // the draft. No GROUP_THREAD_ID needed — this is a person, not the group.
    if (url.pathname === "/send-dm" && req.method === "POST" && DOES_DM) {
        const token = req.headers["x-bot-token"] || "";
        if (!BOT_TOKEN || token !== BOT_TOKEN) {
            res.writeHead(403);
            res.end();
            return;
        }
        if (!state.loggedIn) {
            res.writeHead(503);
            res.end(JSON.stringify({ error: "bot chưa đăng nhập" }));
            return;
        }
        let body = "";
        req.on("data", (chunk) => (body += chunk));
        req.on("end", async () => {
            try {
                const { phone, text } = JSON.parse(body || "{}");
                if (!phone || !text) {
                    res.writeHead(400);
                    res.end(JSON.stringify({ error: "thiếu phone hoặc text" }));
                    return;
                }
                const found = await api.findUser(String(phone)).catch(() => null);
                const uid = found && (found.uid || found.userId);
                if (!uid) {
                    res.writeHead(404);
                    res.end(JSON.stringify({ error: "không tìm thấy Zalo cho số này (chưa kết bạn?)" }));
                    return;
                }
                await api.sendMessage({ msg: text }, uid, ThreadType.User);
                res.writeHead(200, { "Content-Type": "application/json" });
                res.end(JSON.stringify({ status: "ok" }));
            } catch (e) {
                res.writeHead(500);
                res.end(JSON.stringify({ error: e.message }));
            }
        });
        return;
    }

    // Website "Ghi số Zalo để nhận báo giá ngay" form → the CRM's _deliver_catalog.
    // Unlike /send-dm the customer is a STRANGER: findUser works only if they let
    // strangers find them by phone, and the message lands only if they accept
    // messages from strangers — which is what the website's notice tells them.
    // 404 = not findable, 502 = Zalo refused the message; the CRM retries once,
    // then tells the family to call.
    if (url.pathname === "/send-catalog" && req.method === "POST" && DOES_DM) {
        const token = req.headers["x-bot-token"] || "";
        if (!BOT_TOKEN || token !== BOT_TOKEN) {
            res.writeHead(403);
            res.end();
            return;
        }
        if (!state.loggedIn) {
            res.writeHead(503);
            res.end(JSON.stringify({ error: "bot chưa đăng nhập" }));
            return;
        }
        let body = "";
        req.on("data", (chunk) => (body += chunk));
        req.on("end", async () => {
            try {
                const { phone, text, line } = JSON.parse(body || "{}");
                if (!phone || !text) {
                    res.writeHead(400);
                    res.end(JSON.stringify({ error: "thiếu phone hoặc text" }));
                    return;
                }
                // that line's catalog; unknown line or its file not uploaded yet → the full catalog
                const lineFile = CATALOG_LINES.has(line) && path.join(path.dirname(CATALOG_PATH), `catalog-htp-${line}.pdf`);
                const catalogFile = lineFile && fs.existsSync(lineFile) ? lineFile : CATALOG_PATH;
                if (!fs.existsSync(catalogFile)) {
                    res.writeHead(500);
                    res.end(JSON.stringify({ error: "chưa có file catalog trên máy chủ bot" }));
                    return;
                }
                const found = await api.findUser(String(phone)).catch(() => null);
                const uid = found && (found.uid || found.userId);
                if (!uid) {
                    res.writeHead(404);
                    res.end(JSON.stringify({ error: "không tìm thấy Zalo của số này (khách tắt tìm kiếm qua số điện thoại?)" }));
                    return;
                }
                try {
                    await api.sendMessage({ msg: text, attachments: [catalogFile] }, uid, ThreadType.User);
                } catch (e) {
                    res.writeHead(502);
                    res.end(JSON.stringify({ error: `Zalo không nhận tin (khách chặn tin nhắn người lạ?): ${e.message}` }));
                    return;
                }
                res.writeHead(200, { "Content-Type": "application/json" });
                res.end(JSON.stringify({ status: "ok", name: found.display_name || found.zalo_name || "" }));
            } catch (e) {
                res.writeHead(500);
                res.end(JSON.stringify({ error: e.message }));
            }
        });
        return;
    }

    res.writeHead(404);
    res.end();
});

server.listen(PORT, () => log(`bot http server on :${PORT}`));

connect();
