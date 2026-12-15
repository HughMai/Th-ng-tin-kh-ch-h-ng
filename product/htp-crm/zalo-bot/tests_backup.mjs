// Offline check of "sao luu": dm-log.jsonl written as messages arrive, read back per chat, and the
// backup text (same shape as syncMessages() output for "dong bo"). Run: node tests_backup.mjs
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import assert from "node:assert";
const src = fs.readFileSync(new URL("./bot.js", import.meta.url), "utf-8");
const body = src.slice(src.indexOf("function logDM(message)"), src.indexOf("async function onBackupCommand"));
const DM_LOG_PATH = path.join(fs.mkdtempSync(path.join(os.tmpdir(), "dmlog-")), "dm-log.jsonl");
const { logDM, loggedChats, say, backupText } = new Function("fs", "DM_LOG_PATH", "ThreadType", "log",
    `${body}; return { logDM, loggedChats, say, backupText };`)(fs, DM_LOG_PATH, { User: 0 }, console.log);

assert.equal(say("Cho xin báo giá"), "Cho xin báo giá");
assert.equal(say('{"title":"catalog.pdf","href":"https://x/y"}'), "catalog.pdf https://x/y");
assert.equal(say('{"id":7}'), "[ảnh/tệp]"); // sticker: nothing readable
assert.equal(say("{không phải json"), "{không phải json");

const t = (min) => Date.UTC(2026, 11, 15, 1, min);
const dm = (threadId, uidFrom, min, content) => ({ threadId, data: { uidFrom, ts: String(t(min)), content } });
assert.deepEqual(loggedChats(0), []); // no log yet
logDM(dm("u1", "bot", 1, { title: "catalog-htp.pdf", href: "https://x/c" })); // the bot's own send (selfListen)
logDM(dm("u1", "u1", 5, "anh lấy cửa 12 triệu được không"));
logDM(dm("u2", "u2", 0, "alo"));
logDM(dm("u3", "u3", -60 * 24 * 40, "cũ quá")); // 40 days ago: outside the window
fs.appendFileSync(DM_LOG_PATH, '{"threadId":"u2","ts":'); // torn last line

const chats = loggedChats(t(-60 * 24 * 30)).sort((a, b) => b.lastTs - a.lastTs);
assert.deepEqual(chats.map((c) => [c.threadId, c.messages.length, c.lastTs]), [["u1", 2, t(5)], ["u2", 1, t(0)]]);

const { count, text } = backupText(chats, { u1: "Tùng Nguyễn" }, "bot", t(60));
assert.equal(count, 3);
assert.match(text, /3 tin, 2 cuộc trò chuyện/);
assert.match(text, /=== Tùng Nguyễn ===\n\[08:01:00 15\/12\/2026\] Bot: catalog-htp\.pdf https:\/\/x\/c\n\[08:05:00 15\/12\/2026\] Khách: anh lấy cửa 12 triệu/);
assert.match(text, /=== u2 ===\n.*Khách: alo/); // no name found: the uid
assert.match(backupText([{ threadId: null, messages: [{ uidFrom: null, ts: t(0), content: "x" }] }], {}, "bot", t(1)).text, /=== \? ===/);
console.log("OK: sao luu log + backup text");
