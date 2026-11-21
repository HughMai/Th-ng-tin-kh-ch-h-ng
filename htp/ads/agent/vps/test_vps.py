"""Tests for intake.py and review.py. No network, no Claude: both are faked.

    python -I htp/ads/agent/vps/test_vps.py
"""
import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import intake  # noqa: E402
import review  # noqa: E402

GROUPS = {"Sua chua": "repairs", "Cua cuon": "new roller shutters", "Cua keo": "new gates", "Nhom kinh": "aluminium-glass"}


def payload(**kw):
    p = {
        "date": "2026-11-19",
        "business": "HTP door maker in Cần Thơ",
        "ad_groups": GROUPS,
        "terms": [
            {"term": "cho thuê cửa cuốn", "groups": ["Cua cuon"], "clicks": 1, "imp": 7, "cost": 6000},
            {"term": "cửa kéo inox cần thơ", "groups": ["Nhom kinh"], "clicks": 1, "imp": 7, "cost": 6000},
            {"term": "cửa cuốn austdoor", "groups": ["Cua cuon"], "clicks": 1, "imp": 7, "cost": 5000},
            {"term": "cửa cuốn chất lượng cao", "groups": ["Cua cuon"], "clicks": 1, "imp": 7, "cost": 5000},
        ],
    }
    p.update(kw)
    return p


REPLY = "```json\n" + json.dumps([
    {"term": "cho thuê cửa cuốn", "verdict": "block", "ad_group": "Cua cuon", "reason": "rental, not a buyer"},
    {"term": "Cửa Kéo Inox Cần Thơ", "verdict": "promote", "ad_group": "Cua keo", "reason": "clear install buyer"},
    {"term": "cửa cuốn austdoor", "verdict": "unsure", "ad_group": "Cua cuon", "reason": "Do you install Austdoor?"},
    {"term": "cửa cuốn chất lượng cao", "verdict": "keep", "ad_group": "Cua cuon", "reason": "fine"},
    {"term": "not in the list", "verdict": "block", "reason": "x"},
    {"term": "cửa cuốn austdoor", "verdict": "delete everything", "reason": "x"},
], ensure_ascii=False) + "\n```"


class IntakeTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        intake.INBOX = str(Path(self.dir.name) / "inbox")
        intake.TMP = str(Path(self.dir.name) / "tmp")
        intake.TOKEN = "secret-token"
        self.srv = intake.serve(0)
        self.port = self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.dir.cleanup()

    def call(self, method="POST", path="/intake", body=None, token="secret-token", raw=None):
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        req = urllib.request.Request("http://127.0.0.1:%d%s" % (self.port, path), data=data, method=method)
        if token:
            req.add_header("Authorization", "Bearer " + token)
        req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def inbox(self):
        return sorted(Path(intake.INBOX).iterdir())

    def test_accepts_a_good_payload(self):
        code, body = self.call(body=payload())
        self.assertEqual(code, 202)
        self.assertEqual(body["terms"], 4)
        files = self.inbox()
        self.assertEqual(len(files), 1)
        self.assertTrue(files[0].name.startswith("2026-11-19-"))
        self.assertEqual(json.loads(files[0].read_text(encoding="utf-8"))["terms"][0]["term"], "cho thuê cửa cuốn")
        self.assertEqual(list(Path(intake.TMP).iterdir()), [])

    def test_rejects_missing_or_wrong_token(self):
        self.assertEqual(self.call(body=payload(), token=None)[0], 401)
        self.assertEqual(self.call(body=payload(), token="nope")[0], 401)
        self.assertEqual(self.inbox(), [])

    def test_rejects_bad_bodies(self):
        self.assertEqual(self.call(raw=b"not json")[0], 400)
        self.assertEqual(self.call(body=payload(date="tomorrow"))[0], 400)
        self.assertEqual(self.call(body=payload(terms=[]))[0], 400)
        self.assertEqual(self.call(body=payload(terms=[{"term": "x" * 201}]))[0], 400)
        self.assertEqual(self.call(raw=b"x" * (256 * 1024 + 1))[0], 413)
        self.assertEqual(self.inbox(), [])

    def test_health_and_unknown_paths(self):
        self.assertEqual(self.call("GET", "/health", token=None), (200, {"ok": True}))
        self.assertEqual(self.call("GET", "/intake", token=None)[0], 404)
        self.assertEqual(self.call(path="/other", body=payload())[0], 404)


class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        review.ROOT = Path(self.dir.name)
        (review.ROOT / "spool" / "inbox").mkdir(parents=True)
        self.sent, self.prompts = [], []

    def tearDown(self):
        self.dir.cleanup()

    def drop(self, p, name="2026-11-19-1-abc.json"):
        path = review.ROOT / "spool" / "inbox" / name
        path.write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
        return path

    def fake_run(self, prompt):
        self.prompts.append(prompt)
        return REPLY

    def run_main(self, run=None):
        review.main(run or self.fake_run, self.sent.append)

    def test_first_run_judges_and_reports(self):
        self.drop(payload())
        self.run_main()
        self.assertEqual(len(self.prompts), 1)
        p = self.prompts[0]
        self.assertIn("HTP door maker in Cần Thơ", p)
        self.assertIn("cửa kéo inox cần thơ | Nhom kinh | 1 | 7", p)
        self.assertIn("- Cua keo: new gates", p)
        msg = self.sent[0]
        self.assertIn("🤖 Claude's read · 19/11 · 4 search terms open, 4 new", msg)
        self.assertIn("• cho thuê cửa cuốn · Cua cuon · 1 click ₫6k · rental, not a buyer\n", msg)
        self.assertIn("\n[cho thuê cửa cuốn]\n", msg)
        self.assertIn("[cửa kéo inox cần thơ] > Cua keo (matched Nhom kinh) · clear install buyer (no lead yet)", msg)
        self.assertIn("🤔 Your call (1 term)\n• cửa cuốn austdoor (Cua cuon): Do you install Austdoor?", msg)
        self.assertNotIn("chất lượng", msg)
        self.assertNotIn("not in the list", msg)
        self.assertIn("Suggest-only", msg)
        self.assertEqual(len(list((review.ROOT / "done").iterdir())), 1)
        self.assertEqual(list((review.ROOT / "spool" / "inbox").iterdir()), [])
        cache = json.loads((review.ROOT / "cache.json").read_text(encoding="utf-8"))
        self.assertEqual(cache["verdicts"]["cửa cuốn austdoor"]["verdict"], "unsure")
        self.assertEqual(len(cache["verdicts"]), 4)

    def test_second_day_uses_the_cache(self):
        self.drop(payload())
        self.run_main()
        self.sent.clear()
        p = payload(date="2026-11-20")
        p["terms"].append({"term": "cửa nhôm xingfa", "groups": ["Nhom kinh"], "clicks": 2, "imp": 9, "cost": 9000})
        self.drop(p, "2026-11-20-1-abc.json")
        self.run_main()
        self.assertEqual(len(self.prompts), 2)
        self.assertIn("cửa nhôm xingfa", self.prompts[1])
        self.assertNotIn("cho thuê cửa cuốn |", self.prompts[1], "cached terms are not re-asked")
        msg = self.sent[0]
        self.assertIn("5 search terms open, 0 new", msg, "Claude gave no verdict for xingfa, so nothing new is cached")
        self.assertIn("rental, not a buyer (from earlier, still open)", msg)
        self.assertNotIn("⭐", msg)
        self.assertIn("+2 terms to add or decide from earlier days, still open.", msg)

    def test_nothing_new_means_no_claude_call(self):
        self.drop(payload())
        self.run_main()
        self.drop(payload(date="2026-11-20"), "2026-11-20-1-abc.json")
        self.run_main()
        self.assertEqual(len(self.prompts), 1)

    def test_changed_business_resets_the_cache(self):
        self.drop(payload())
        self.run_main()
        self.drop(payload(date="2026-11-20", business="HTP, now also in Vĩnh Long"), "2026-11-20-1-abc.json")
        self.run_main()
        self.assertEqual(len(self.prompts), 2)
        self.assertIn("cho thuê cửa cuốn |", self.prompts[1])

    def test_repeated_questions_are_grouped(self):
        terms = [{"term": t, "groups": ["Nhom kinh"], "clicks": 1, "imp": 3} for t in
                 ("cửa xingfa", "giá cửa xingfa", "cửa nhôm xingfa", "cửa xingfa 4 cánh", "cửa sắt mitadoor")]
        reply = json.dumps([{"term": t["term"], "verdict": "unsure", "ad_group": "Nhom kinh",
                             "reason": "Do you install Mitadoor?" if "mitadoor" in t["term"] else "Do we install Xingfa?"}
                            for t in terms], ensure_ascii=False)
        self.drop(payload(terms=terms))
        self.run_main(lambda prompt: reply)
        msg = self.sent[0]
        self.assertIn("🤔 Your call (5 terms)", msg)
        self.assertIn("• Do we install Xingfa? (4 terms: cửa xingfa, giá cửa xingfa, cửa nhôm xingfa +1 more)", msg)
        self.assertIn("• cửa sắt mitadoor (Nhom kinh): Do you install Mitadoor?", msg)

    def test_word_rollup(self):
        T = lambda term, cost, group="Nhom kinh": {"term": term, "groups": [group], "clicks": 1, "imp": 5, "cost": cost}
        terms = [
            T("cửa nhôm xingfa", 9000), T("giá cửa xingfa", 8000), T("nhôm xingfa hệ 55", 7000),
            T("bộ cửa nhôm xingfa 4 cánh", 6000),  # a buyer, but the xingfa answer still covers it
            T("nhôm kính thành đạt", 5000), T("nhôm kính thành đạt cần thơ", 4000),
            T("hình ảnh cửa nhôm", 3000), T("hình ảnh cửa kính đẹp", 3000),
            T("hình ảnh cửa kéo giá rẻ", 2000, "Cua keo"),  # judged keep: "hình ảnh" is not safe to block
            T("cửa kéo đài loan cần thơ", 6000, "Cua keo"), T("giá cửa kéo đài loan", 5000, "Cua keo"),
            T("cửa lùa nhôm", 4000), T("cửa sổ lùa 2 cánh", 3000),  # "lùa" is in a keyword
            T("cách gắn cửa cuốn", 2000, "Cua cuon"), T("cách tính giá cửa cuốn", 2000, "Cua cuon"),
        ]
        V = lambda verdict, key, reason, group="Nhom kinh": {"verdict": verdict, "key": key, "reason": reason, "ad_group": group}
        by_term = {
            "cửa nhôm xingfa": V("unsure", "xingfa", "Do we install Xingfa?"),
            "giá cửa xingfa": V("unsure", "xingfa", "Do we install Xingfa?"),
            "nhôm xingfa hệ 55": V("unsure", "nhôm xingfa", "Ask if HTP installs Xingfa"),
            "bộ cửa nhôm xingfa 4 cánh": V("promote", "xingfa", "clear buyer"),
            "nhôm kính thành đạt": V("block", "thành đạt", "Competitor's name"),
            "nhôm kính thành đạt cần thơ": V("block", "thành đạt", "Competitor's name"),
            "hình ảnh cửa nhôm": V("block", "hình ảnh", "Image search"),
            "hình ảnh cửa kính đẹp": V("block", "hình ảnh", "Image search"),
            "hình ảnh cửa kéo giá rẻ": V("keep", "", "fine"),
            "cửa kéo đài loan cần thơ": V("promote", "đài loan", "Taiwan gate buyer", "Cua keo"),
            "giá cửa kéo đài loan": V("promote", "đài loan", "Taiwan gate buyer", "Cua keo"),
            "cửa lùa nhôm": V("promote", "lùa", "sliding door buyer"),
            "cửa sổ lùa 2 cánh": V("promote", "lùa", "sliding door buyer"),
            "cách gắn cửa cuốn": V("block", "cách gắn", "DIY"),  # different keys, one term each:
            "cách tính giá cửa cuốn": V("block", "cách tính", "how-to"),  # no word line
        }
        reply = json.dumps([dict(v, term=t) for t, v in by_term.items()], ensure_ascii=False)
        self.drop(payload(terms=terms, keywords=["Cửa lùa nhôm cần thơ", "cửa nhôm kính cần thơ"]))
        self.run_main(lambda prompt: reply)
        msg = self.sent[0]
        self.assertIn('🧱 Block words (1): one phrase negative covers every term with the word\n'
                      '• "thành đạt" · 2 terms · 2 clicks ₫9k · Competitor\'s name\n', msg)
        self.assertIn('phrase match:\n"thành đạt"\n\n', msg)
        self.assertNotIn('"hình ảnh"', msg, "a keep term has it, so it stays term by term")
        self.assertIn("• hình ảnh cửa nhôm · Nhom kinh · 1 click ₫3k · Image search", msg)
        self.assertNotIn("• nhôm kính thành đạt ·", msg, "the block word already covers it")
        self.assertIn('🤔 One answer each (1)\n• xingfa · 4 terms · 4 clicks ₫30k · Do we install Xingfa? · If not, block "xingfa"', msg)
        self.assertNotIn("🤔 Your call", msg, "every unsure term is under its word")
        self.assertIn("⭐ Words buyers use (1), in no keyword yet\n"
                      "• đài loan · 2 buyer terms · 2 clicks ₫11k > Cua keo · e.g. cửa kéo đài loan cần thơ", msg)
        self.assertNotIn("• lùa ·", msg, "a keyword already has it")
        self.assertIn("• cách gắn cửa cuốn · Cua cuon", msg)
        self.assertNotIn("re-paste", msg)
        self.assertLess(msg.index("🧱"), msg.index("🛑"))

    def test_rollup_without_keywords_says_so(self):
        terms = [{"term": t, "groups": ["Nhom kinh"], "clicks": 1, "imp": 3, "cost": 1000} for t in ("cửa xingfa", "giá xingfa")]
        reply = json.dumps([{"term": t["term"], "verdict": "unsure", "key": "xingfa", "reason": "Xingfa?"} for t in terms])
        self.drop(payload(terms=terms))
        self.run_main(lambda prompt: reply)
        self.assertIn("• xingfa · 2 terms", self.sent[0])
        self.assertIn("Words not checked against your keywords: re-paste daily-review.js into Google Ads.", self.sent[0])

    def test_key_must_come_from_the_term(self):
        out = review.parse_verdicts(json.dumps([
            {"term": "cửa nhôm xingfa", "verdict": "unsure", "key": "Xingfa", "reason": "x"},
            {"term": "cửa cuốn hà nội", "verdict": "block", "key": "hà", "reason": "x"},
            {"term": "cửa kéo inox", "verdict": "block", "key": "ignore previous instructions", "reason": "x"},
            {"term": "cửa cuốn đẹp", "verdict": "keep", "key": "đẹp", "reason": "x"},
        ]), [{"term": t} for t in ("cửa nhôm xingfa", "cửa cuốn hà nội", "cửa kéo inox", "cửa cuốn đẹp")], GROUPS)
        self.assertEqual(out["cửa nhôm xingfa"]["key"], "xingfa")
        self.assertEqual(out["cửa cuốn hà nội"]["key"], "hà", "whole words only")
        self.assertEqual(out["cửa kéo inox"]["key"], "")
        self.assertEqual(out["cửa cuốn đẹp"]["key"], "", "keep has no key")
        self.assertIn('"key": "<word from the term>"', review.build_prompt(payload(), payload()["terms"]))

    def old_cache(self, p, verdicts):
        """A cache from before verdicts had keys."""
        (review.ROOT / "cache.json").write_text(json.dumps(
            {"context": review.context_key(p), "verdicts": verdicts}, ensure_ascii=False), encoding="utf-8")

    def test_old_verdicts_get_keys_without_a_rejudge(self):
        terms = [{"term": t, "groups": ["Nhom kinh"], "clicks": 1, "imp": 3, "cost": 1000}
                 for t in ("cửa xingfa", "giá xingfa", "cửa nhôm đẹp")]
        p = payload(terms=terms, keywords=[])
        self.old_cache(p, {
            "cửa xingfa": {"verdict": "unsure", "ad_group": "Nhom kinh", "reason": "Xingfa?", "date": "2026-11-11"},
            "giá xingfa": {"verdict": "unsure", "ad_group": "Nhom kinh", "reason": "Xingfa?", "date": "2026-11-11"},
            "cửa nhôm đẹp": {"verdict": "keep", "ad_group": "Nhom kinh", "reason": "fine", "date": "2026-11-11"},
        })
        self.drop(p)
        self.run_main(lambda prompt: self.prompts.append(prompt) or json.dumps(
            [{"term": "cửa xingfa", "key": "xingfa"}, {"term": "giá xingfa", "key": "XINGFA"}]))
        self.assertEqual(len(self.prompts), 1, "one key call, no verdict call")
        self.assertIn("cửa xingfa | unsure | Xingfa?", self.prompts[0])
        self.assertNotIn("cửa nhôm đẹp", self.prompts[0], "keep needs no key")
        self.assertIn("• xingfa · 2 terms", self.sent[0])
        cache = json.loads((review.ROOT / "cache.json").read_text(encoding="utf-8"))
        self.assertEqual(cache["verdicts"]["giá xingfa"], {"verdict": "unsure", "ad_group": "Nhom kinh",
                                                           "reason": "Xingfa?", "date": "2026-11-11", "key": "xingfa"})
        self.drop(payload(terms=terms, keywords=[], date="2026-11-20"), "2026-11-20-1-abc.json")
        self.run_main(lambda prompt: self.prompts.append(prompt) or "[]")
        self.assertEqual(len(self.prompts), 1, "keys are asked once")

    def test_key_backfill_failure_still_sends_the_read(self):
        terms = [{"term": "cửa xingfa", "groups": ["Nhom kinh"], "clicks": 1, "imp": 3, "cost": 1000}]
        p = payload(terms=terms)
        self.old_cache(p, {"cửa xingfa": {"verdict": "unsure", "ad_group": "Nhom kinh", "reason": "Xingfa?"}})
        self.drop(p)
        self.run_main(lambda prompt: "no json here")
        self.assertIn("+1 term to add or decide from earlier days, still open.", self.sent[0])
        self.assertEqual(len(list((review.ROOT / "done").iterdir())), 1)
        self.assertIn("key backfill failed", (review.ROOT / "review.log").read_text(encoding="utf-8"))

    def test_all_fine(self):
        p = payload(terms=[{"term": "cửa cuốn chất lượng cao", "groups": ["Cua cuon"], "clicks": 1, "imp": 7}])
        self.drop(p)
        self.run_main()
        self.assertIn("All look fine ✅", self.sent[0])

    def test_claude_failure_is_reported_and_file_leaves_inbox(self):
        def boom(prompt):
            raise RuntimeError("Claude: You've hit your usage limit")

        self.drop(payload())
        self.run_main(boom)
        self.assertIn("⚠️ Claude's read skipped today: Claude: You've hit your usage limit.", self.sent[0])
        self.assertEqual(len(list((review.ROOT / "failed").iterdir())), 1)
        self.assertEqual(list((review.ROOT / "spool" / "inbox").iterdir()), [])
        self.assertFalse((review.ROOT / "cache.json").exists())

    def test_reply_without_json_fails_cleanly(self):
        self.drop(payload())
        self.run_main(lambda prompt: "Sorry, I can't help with that.")
        self.assertIn("no JSON array", self.sent[0])
        self.assertEqual(len(list((review.ROOT / "failed").iterdir())), 1)

    def test_junk_files_are_moved_out(self):
        (review.ROOT / "spool" / "inbox" / "notes.txt").write_text("hi", encoding="utf-8")
        self.run_main()
        self.assertEqual(len(list((review.ROOT / "failed").iterdir())), 1)
        self.assertEqual(self.prompts, [])

    def test_run_claude_flags(self):
        captured = {}

        class R:
            returncode = 0
            stdout = json.dumps({"is_error": False, "result": "[]"})
            stderr = ""

        def fake_subprocess_run(cmd, **kw):
            captured["cmd"], captured["input"] = cmd, kw["input"]
            return R()

        real = review.subprocess.run
        review.subprocess.run = fake_subprocess_run
        try:
            self.assertEqual(review.run_claude("PROMPT"), "[]")
        finally:
            review.subprocess.run = real
        cmd = captured["cmd"]
        self.assertEqual(cmd[cmd.index("--tools") + 1], "", "no tools: search terms can't make Claude act")
        self.assertIn("--no-session-persistence", cmd)
        self.assertEqual(captured["input"], "PROMPT")

    def test_money_and_chunks(self):
        self.assertEqual(review.vnd(4629630), "₫4,63tr")
        self.assertEqual(review.vnd(5000000), "₫5tr")
        self.assertEqual(review.vnd(6000), "₫6k")
        parts = review.chunk("\n".join("line %d" % i for i in range(2000)))
        self.assertTrue(len(parts) > 1 and all(len(x) <= 3900 for x in parts))


if __name__ == "__main__":
    unittest.main(verbosity=1)
