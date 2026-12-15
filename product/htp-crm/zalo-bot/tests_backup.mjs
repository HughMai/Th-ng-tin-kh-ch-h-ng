// Offline check of the "sao luu" backup: paging against a fake Zalo, then the text file. Run: node tests_backup.mjs
import fs from "node:fs";
import { EventEmitter } from "node:events";
import assert from "node:assert";
const src = fs.readFileSync(new URL("./bot.js", import.meta.url), "utf-8");
const body = src.slice(src.indexOf("function zaloHistory()"), src.indexOf("async function onBackupCommand"));
const ThreadType = { User: 0, Group: 1 };
// fake Zalo: 7 messages, served newest-first in pages of 3, lastId = "give me older than this"
const all = Array.from({ length: 7 }, (_, i) => ({ threadId: i % 2 ? "u1" : "u2", isSelf: i % 3 === 0,
    data: { msgId: String(1000 + i), ts: String(Date.UTC(2026, 11, 15, 1, i)), dName: i % 2 ? "Anh Tùng" : "Chị Lan",
        content: i === 4 ? { title: "catalog.pdf", href: "https://x/y" } : `tin ${i}` } }));
const listener = new EventEmitter();
let requests = 0;
listener.requestOldMessages = (type, lastId = null) => {
    requests++;
    const older = all.filter((m) => lastId === null || BigInt(m.data.msgId) < BigInt(lastId)).slice(-3);
    setTimeout(() => listener.emit("old_messages", older, type), 5);
};
const api = { listener };
const { zaloHistory, backupText } = new Function("api", "ThreadType", `${body}; return { zaloHistory, backupText };`)(api, ThreadType);
const msgs = await zaloHistory();
assert.equal(msgs.length, 7, "all pages collected");
assert.equal(listener.listenerCount("old_messages"), 0, "handler removed");
const { threads, text } = backupText(msgs, { u1: "Tùng Nguyễn" }, Date.UTC(2026, 11, 15, 2));
assert.equal(threads, 2);
assert.match(text, /=== Tùng Nguyễn ===/);
assert.match(text, /=== u2 ===/);
assert.match(text, /Chị Lan: catalog\.pdf https:\/\/x\/y/);
assert.match(text, /Bot: tin 0/);
assert.ok(text.indexOf("tin 1") < text.indexOf("tin 3"), "oldest first");
// Zalo ignoring lastId (same page back every time) must still stop
const stuck = new EventEmitter();
stuck.requestOldMessages = (type) => setTimeout(() => stuck.emit("old_messages", all.slice(0, 3), type), 5);
const h2 = new Function("api", "ThreadType", `${body}; return zaloHistory;`)({ listener: stuck }, ThreadType);
assert.equal((await h2()).length, 3);
console.log(`OK: ${requests} requests, ${msgs.length} msgs`);
