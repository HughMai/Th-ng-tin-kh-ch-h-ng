// Offline check of the "sao luu" backup file built from syncMessages() output. Run: node tests_backup.mjs
import fs from "node:fs";
import assert from "node:assert";
const src = fs.readFileSync(new URL("./bot.js", import.meta.url), "utf-8");
const body = src.slice(src.indexOf("function say(content)"), src.indexOf("async function onBackupCommand"));
const { say, backupText } = new Function(`${body}; return { say, backupText };`)();

assert.equal(say("Cho xin báo giá"), "Cho xin báo giá");
assert.equal(say('{"title":"catalog.pdf","href":"https://x/y"}'), "catalog.pdf https://x/y");
assert.equal(say('{"id":7}'), "[ảnh/tệp]"); // sticker: nothing readable
assert.equal(say("{không phải json"), "{không phải json");

const t = (min) => Date.UTC(2026, 11, 15, 1, min);
const conversations = [
    { threadId: "u1", lastTs: t(5), messages: [
        { uidFrom: "u1", ts: t(5), content: "anh lấy cửa 12 triệu được không" },
        { uidFrom: "bot", ts: t(1), content: '{"title":"catalog-htp.pdf","href":"https://x/c"}' },
    ] },
    { threadId: null, lastTs: t(0), messages: [{ uidFrom: null, ts: t(0), content: "alo" }] },
];
const { count, text } = backupText(conversations, { u1: "Tùng Nguyễn" }, "bot", t(60));
assert.equal(count, 3);
assert.match(text, /3 tin, 2 cuộc trò chuyện/);
assert.match(text, /=== Tùng Nguyễn ===\n\[08:01:00 15\/12\/2026\] Bot: catalog-htp\.pdf https:\/\/x\/c\n\[08:05:00 15\/12\/2026\] Khách: anh lấy cửa 12 triệu/);
assert.match(text, /=== \? ===\n.*Khách: alo/); // Zalo couldn't resolve the id
console.log("OK: sao luu backup text");
