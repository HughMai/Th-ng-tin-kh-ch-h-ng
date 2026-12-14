"""Unit tests for tools/dot_orca.py (no live browser required)."""
import base64
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dot_orca  # noqa: E402


def critic_reply(page, prompt, *, until, **kwargs):
    return [{"text": "DOT_VERDICT: FAIL\nDOT_SCORE: 1/10"},
            {"text": f"Solid.\n{until}\nDOT_OPENING: track detail\nDOT_VERDICT: PASS\nDOT_SCORE: 8.6/10\nDOT_FIXES: none"}]


class TestDotOrca(unittest.TestCase):
    def test_orca_retries_transient_error(self):
        fail = mock.Mock(
            stdout=json.dumps({"ok": False, "error": {"code": "browser_focus_guard_unavailable", "message": "busy"}}),
            stderr="",
        )
        ok = mock.Mock(stdout=json.dumps({"ok": True, "result": {"tabs": []}}), stderr="")
        with mock.patch("dot_orca.subprocess.run", side_effect=[fail, ok]) as m_run, mock.patch("dot_orca.time.sleep"):
            res = dot_orca.orca("tab", "list")
        self.assertEqual(res, {"tabs": []})
        self.assertEqual(m_run.call_count, 2)

    def test_find_dot_tab_matches_profile_and_url(self):
        tabs = [
            {"browserPageId": "p1", "profileId": "default", "url": "https://chatgpt.com/dots/abc"},
            {"browserPageId": "p2", "profileId": dot_orca.PROFILE, "url": "https://google.com"},
            {"browserPageId": "p3", "profileId": dot_orca.PROFILE, "url": "https://chatgpt.com/dots/123"},
        ]
        with mock.patch("dot_orca.orca", return_value={"tabs": tabs}):
            self.assertEqual(dot_orca.find_dot_tab(), "p3")

    def test_ensure_page_reuses_ready_tab(self):
        with (
            mock.patch("dot_orca.find_dot_tab", return_value="p3"),
            mock.patch("dot_orca.js", side_effect=["https://chatgpt.com/dots/123", {"ready": True, "loggedOut": False}]),
        ):
            page, created = dot_orca.ensure_page()
        self.assertEqual((page, created), ("p3", False))

    def test_ensure_page_triggers_auto_login_when_logged_out(self):
        with (
            mock.patch("dot_orca.find_dot_tab", return_value=None),
            mock.patch("dot_orca.orca", return_value={"browserPageId": "p9"}),
            mock.patch("dot_orca._wait_ready", return_value={"ready": False, "loggedOut": True}),
            mock.patch("dot_orca._login_google", return_value={"ready": True}) as m_login,
        ):
            page, created = dot_orca.ensure_page()
        self.assertEqual((page, created), ("p9", True))
        m_login.assert_called_once_with("p9")

    def test_send_message_and_wait(self):
        m_before = [{"id": "m1", "sender": "dot", "text": "hi", "options": [], "files": [], "images": []}]
        m_after = m_before + [
            {"id": "m2", "sender": "You", "text": "ping", "options": [], "files": [], "images": []},
            {"id": "m3", "sender": "dot", "text": "pong", "options": [], "files": [], "images": []},
        ]
        with (
            mock.patch("dot_orca.get_messages", side_effect=[m_before, m_after, m_after]),
            mock.patch("dot_orca.js", side_effect=[{"sendDisabled": False}, {"generating": False}, {"generating": False}]),
            mock.patch("dot_orca.orca") as m_orca,
            mock.patch("dot_orca.time.sleep"),
        ):
            replies = dot_orca.send_message("p3", "ping", wait=True, timeout=10, settle=0)
        self.assertEqual(len(replies), 1)
        self.assertEqual(replies[0]["text"], "pong")
        calls = [c.args for c in m_orca.call_args_list]
        self.assertIn(("inserttext", "--text", "ping"), calls)
        self.assertIn(("click", "--selector", dot_orca.SEND_SEL), calls)

    def test_choose_option_raises_when_missing(self):
        with mock.patch("dot_orca.get_messages", return_value=[]), mock.patch("dot_orca.js", return_value=None):
            with self.assertRaises(dot_orca.DotError):
                dot_orca.choose_option("p3", "Nonexistent")

    def test_download_image_via_canvas(self):
        png_bytes = b"\x89PNG\r\n\x1a\nfake"
        data_url = "data:image/png;base64," + base64.b64encode(png_bytes).decode()
        with tempfile.TemporaryDirectory() as td:
            dest = Path(td) / "out.png"
            with mock.patch("dot_orca.js", return_value={"alt": "shot.png", "w": 1080, "h": 1920, "dataUrl": data_url}):
                res = dot_orca.download_attachment("p3", "shot.png", dest=str(dest))
            self.assertEqual(res["kind"], "image")
            self.assertEqual(dest.read_bytes(), png_bytes)

    def test_download_file_card_copies_to_dest(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "reel.mp4"
            src.write_bytes(b"mp4data")
            dest = Path(td) / "copied.mp4"
            with (
                mock.patch("dot_orca.js", side_effect=[None, "reel.mp4"]),
                mock.patch("dot_orca.orca", return_value={"effects": {"downloads": [{"path": str(src)}]}}),
            ):
                res = dot_orca.download_attachment("p3", "reel.mp4", dest=str(dest))
            self.assertEqual(res["kind"], "file")
            self.assertEqual(dest.read_bytes(), b"mp4data")

    def test_wait_for_reply_until_ignores_progress_updates(self):
        m0 = [{"id": "m1", "sender": "dot", "text": "old", "options": [], "files": [], "images": []}]
        m1 = m0 + [{"id": "m2", "sender": "dot", "text": "Working on it...", "options": [], "files": [], "images": []}]
        m2 = m1 + [
            {
                "id": "m3",
                "sender": "dot",
                "text": "Done.\nDOT_VERDICT: PASS\nDOT_SCORE: 8.4/10\nDOT_FIXES: none",
                "options": [],
                "files": [],
                "images": [],
            }
        ]
        with (
            mock.patch("dot_orca.get_messages", side_effect=[m1, m2, m2]),
            mock.patch("dot_orca.js", return_value={"generating": False}),
            mock.patch("dot_orca.time.sleep"),
        ):
            replies = dot_orca.wait_for_reply("p3", after_ids={"m1"}, timeout=10, settle=0, poll=0, until=r"DOT_VERDICT:")
        self.assertEqual([r["id"] for r in replies], ["m2", "m3"])

    def test_parse_review_pass_threshold_and_fail(self):
        ok = dot_orca.parse_review("Great hook.\nDOT_VERDICT: PASS\nDOT_SCORE: 8.2/10\nDOT_FIXES: none", min_score=7.5)
        self.assertTrue(ok["passed"])
        self.assertEqual((ok["verdict"], ok["score"], ok["fixes"]), ("PASS", 8.2, []))

        low = dot_orca.parse_review("DOT_VERDICT: PASS\nDOT_SCORE: 7.0/10\nDOT_FIXES: Tighten 0-2s hook", min_score=7.5)
        self.assertFalse(low["passed"])
        self.assertEqual(low["fixes"], ["Tighten 0-2s hook"])

        bad = dot_orca.parse_review(
            "DOT_VERDICT: FAIL\nDOT_SCORE: 6.1/10\nDOT_FIXES: 0:01 hook too slow; 0:06 phone clipped",
            min_score=7.5,
        )
        self.assertFalse(bad["passed"])
        self.assertEqual(bad["fixes"], ["0:01 hook too slow", "0:06 phone clipped"])

    def test_review_video_and_create_film(self):
        with tempfile.TemporaryDirectory() as td:
            mp4 = Path(td) / "reel.mp4"
            mp4.write_bytes(b"fake-mp4")
            src = Path(td) / "door.jpg"
            src.write_bytes(b"photo")
            dot_orca.cleanup.select([dot_orca.cleanup.prepare(src, "after")])
            with mock.patch("dot_orca.send_message", side_effect=critic_reply) as m_send:
                rev = dot_orca.review_video("p3", str(mp4), job_dir=td)
            self.assertTrue(rev["passed"])
            self.assertEqual(rev["score"], 8.6)
            self.assertIn(m_send.call_args.kwargs["until"], m_send.call_args.args[1])
            self.assertEqual(dot_orca.reels.checked_review(Path(td), mp4)["opening"], "track detail")

            with mock.patch(
                "dot_orca.send_message",
                return_value=[{"text": r"Built.\nDOT_DONE: C:\Users\mth97\Enki\out\reel.mp4"}],
            ) as m_create:
                cr = dot_orca.create_film("p3", td, mode="build", direction="A · Cuốn xuống")
            self.assertTrue(cr["done"])
            self.assertIn(r"C:\Users\mth97\Enki\out\reel.mp4", cr["paths"])
            self.assertEqual(m_create.call_args.kwargs["until"], r"DOT_DONE:")
            self.assertIn("door.jpg", m_create.call_args.args[1])

    def test_cleanup_required_and_pitch_optional(self):
        with tempfile.TemporaryDirectory() as td, mock.patch(
            "dot_orca.send_message", return_value=[{"text": "DOT_DONE: preview"}]
        ) as send:
            with self.assertRaises(dot_orca.DotError):
                dot_orca.create_film("p", td, mode="build")
            send.assert_not_called()
            src = Path(td) / "track.jpg"
            src.write_bytes(b"track")
            dot_orca.cleanup.select([dot_orca.cleanup.prepare(src, "detail")])
            dot_orca.create_film("p", td, mode="plan", approach="hooks")
            self.assertIn("two 2", send.call_args.args[1])
            self.assertNotIn("keyframe PNG", send.call_args.args[1])
            dot_orca.create_film("p", td, mode="directions")
            self.assertIn("keyframe PNG", send.call_args.args[1])
            src.write_bytes(b"changed")
            with self.assertRaises(dot_orca.DotError):
                dot_orca.create_film("p", td, mode="build")

    def test_review_cannot_be_assigned_to_another_export(self):
        with tempfile.TemporaryDirectory() as td:
            mp4 = Path(td) / "reel.mp4"
            mp4.write_bytes(b"version one")
            with mock.patch("dot_orca.send_message", return_value=[{"text": "DOT_VERDICT: PASS\nDOT_SCORE: 9/10"}]):
                with self.assertRaises(dot_orca.DotError):
                    dot_orca.review_video("p", mp4, job_dir=td)

            def overwrite(*args, **kwargs):
                mp4.write_bytes(b"version two")
                return critic_reply(*args, **kwargs)

            with mock.patch("dot_orca.send_message", side_effect=overwrite):
                with self.assertRaisesRegex(ValueError, "changed during review"):
                    dot_orca.review_video("p", mp4, job_dir=td)
            self.assertFalse(dot_orca.reels.review_path(mp4).exists())

    def test_wait_for_reply_recovers_from_closed_tab(self):
        m_done = [{"id": "m2", "sender": "dot", "text": "DOT_VERDICT: PASS\nDOT_SCORE: 8.0/10\nDOT_FIXES: none", "options": [], "files": [], "images": []}]
        with (
            mock.patch(
                "dot_orca.get_messages",
                side_effect=[dot_orca.DotError("orca eval: browser_tab_not_found: gone"), m_done, m_done],
            ),
            mock.patch("dot_orca.ensure_page", return_value=("p_new", True)) as m_ensure,
            mock.patch("dot_orca.js", return_value={"generating": False}),
            mock.patch("dot_orca.time.sleep"),
        ):
            replies = dot_orca.wait_for_reply("p_old", after_ids={"m1"}, timeout=10, settle=0, poll=0, until=r"DOT_VERDICT:")
        self.assertEqual(len(replies), 1)
        m_ensure.assert_called_once()

    def test_review_video_uses_forward_slash_paths(self):
        with tempfile.TemporaryDirectory() as td:
            sub = Path(td) / "_editor"
            sub.mkdir()
            mp4 = sub / "reel.mp4"
            mp4.write_bytes(b"fake-mp4")
            with mock.patch("dot_orca.send_message", side_effect=critic_reply) as m_send:
                dot_orca.review_video("p3", str(mp4), job_dir=td)
            prompt_sent = m_send.call_args.args[1]
            self.assertNotIn(r"\_editor", prompt_sent)
            self.assertIn("/_editor/reel.mp4", prompt_sent)

    def test_cli_parser_subcommands(self):
        p = dot_orca.build_parser()
        a1 = p.parse_args(["--json", "send", "-a", "a.jpg", "-a", "b.jpg", "--wait", "--until", "DONE", "hello"])
        self.assertTrue(a1.json)
        self.assertEqual(a1.attach, ["a.jpg", "b.jpg"])
        self.assertEqual((a1.message, a1.until), ("hello", "DONE"))
        a2 = p.parse_args(["read", "-n", "3"])
        self.assertEqual((a2.cmd, a2.limit), ("read", 3))
        a3 = p.parse_args(["download", "clip.mp4", "-o", "out.mp4"])
        self.assertEqual((a3.cmd, a3.name, a3.output), ("download", "clip.mp4", "out.mp4"))
        a4 = p.parse_args(["review", "reel.mp4", "--job", "job_dir", "--min-score", "8.0"])
        self.assertEqual((a4.cmd, a4.mp4, a4.job, a4.min_score), ("review", "reel.mp4", "job_dir", 8.0))
        a5 = p.parse_args(["create", "job_dir", "--mode", "build", "--direction", "A"])
        self.assertEqual((a5.cmd, a5.job_dir, a5.mode, a5.direction), ("create", "job_dir", "build", "A"))


if __name__ == "__main__":
    unittest.main()
