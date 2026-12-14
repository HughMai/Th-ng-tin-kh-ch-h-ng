"""Offline checks for the Editor → Page Keeper handoff. No network or real jobs."""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "content-machine"))
import cleanup
import reels
import check_post
import publish
from PIL import Image


class ReelWorkflow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.content = root / "content-machine"
        (self.content / "queue").mkdir(parents=True)
        (self.content / "posted").mkdir()
        self.job = root / "cong-trinh" / "projects" / "test-job"
        self.mp4 = self.job / "_editor" / "test-motion" / "out" / "cut-v1.mp4"
        self.mp4.parent.mkdir(parents=True)
        self.mp4.write_bytes(b"first cut")
        self.enterContext(patch.multiple(reels, PROJECTS=self.job.parent, CONTENT=self.content))
        self.enterContext(patch.multiple(publish, ROOT=self.content, POSTED=self.content / "posted"))
        self.photo = self.job / "original.jpg"
        Image.new("RGB", (128, 96), "gray").save(self.photo)
        self.shot = cleanup.prepare(self.photo, "wide")
        cleanup.select([self.shot])
        self.draft = self.content / "queue" / "job.md"
        self.verdict = dict(passed=True, verdict="PASS", score=8.1, minScore=7.5, fixes=[])

    def prepare_draft(self, channel):
        reels.save_review(self.job, self.mp4, cleanup.sha256(self.mp4), self.verdict,
                          channel, "close-up of track", cleanup.selected(self.job))
        handoff = reels.handoff(self.job, self.mp4)
        media = "media: original.jpg\n" if channel == "zalo" else ""
        draft = f"# DRAFT\nproject: test-job\n{media}{handoff}\n\n## Facebook Page\nText\n"
        self.draft.write_text(draft, encoding="utf-8")
        return draft

    def test_removal_and_stale_selection(self):
        edited = self.job / "_editor" / "download.png"
        Image.new("RGB", (128, 96), "white").save(edited)
        take = cleanup.prepare(self.photo, "after", remove="ladder")
        result = cleanup.receive(take, edited, "flow-nano-banana")
        cleanup.select([take])
        self.assertIn("cleanup/", cleanup.selected(self.job)[0]["result"])
        text = self.prepare_draft("zalo")
        result.write_bytes(b"changed")
        self.assertTrue(any("changed" in p for p in check_post.problems_of(text)))

    def test_nested_export_and_review_identity(self):
        draft = self.prepare_draft("facebook+zalo")
        reels.check_draft(reels.draft_header(draft))
        _, ids, _ = publish.parse_draft(self.draft)
        self.assertEqual(publish.resolve_media(ids, self.job.name)[0][1], self.mp4)
        with self.assertRaisesRegex(ValueError, "zalo"):
            reels.check_draft(reels.draft_header(draft.replace("media:", "story:")))
        with self.assertRaisesRegex(ValueError, "handoff"):
            reels.check_draft(reels.draft_header(draft.replace("reel-sha256:", "old:")))
        self.mp4.write_bytes(b"replacement")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            reels.check_draft(reels.draft_header(draft))

    def test_failure_and_replacement(self):
        data = self.prepare_draft("zalo")
        self.verdict.update(verdict="FAIL", passed=False)
        reels.save_review(self.job, self.mp4, cleanup.sha256(self.mp4), self.verdict,
                          "zalo", "close-up of track", cleanup.selected(self.job))
        with self.assertRaisesRegex(ValueError, "passing"):
            reels.check_draft(reels.draft_header(data))
        self.assertEqual(reels.media_ids("m0001 m0012 (m0017)"), ["m0001", "m0012"])
        reels.check_draft({"project": self.job.name, "media": "original.jpg"})

    def test_story_is_not_facebook_video(self):
        draft = self.prepare_draft("zalo")
        reels.check_draft(reels.draft_header(draft))
        post = publish.archive(self.draft, "test")
        with self.assertRaises(ValueError):
            reels.record_results(post, "facebook", 50, 80, 2)
        with self.assertRaises(ValueError):
            reels.record_results(post, "zalo", None, None, 0)
        reels.record_results(post, "zalo", None, None, 0, date.today())
        fields = reels.post_info(post)["fields"]
        self.assertEqual(json.loads(fields["reel-results-zalo"])["messages"], 0)
        self.assertNotIn("hold3_pct", fields["reel-results-zalo"])

    def test_archived_copy_matches_export_and_results(self):
        self.prepare_draft("facebook+zalo")
        post = publish.archive(self.draft, "test")
        reels.record_results(post, "facebook", 55, 102, 2)
        with redirect_stdout(io.StringIO()) as report:
            reels.results("facebook", 4)
        self.assertIn("close-up of track", report.getvalue())
        self.assertIn('"avg_watch_pct": 102', report.getvalue())
        (self.job / "copy.mp4").write_bytes(self.mp4.read_bytes())
        post.write_text("# APPROVED\nproject: test-job\nmedia: copy.mp4 (old post)\n\n---\n"
                        "posted: 2026-12-13\nfacebook: example\n", encoding="utf-8")
        with redirect_stdout(io.StringIO()) as output:
            reels.status()
        self.assertIn("cut-v1.mp4 | Facebook example", output.getvalue())


if __name__ == "__main__":
    unittest.main()
