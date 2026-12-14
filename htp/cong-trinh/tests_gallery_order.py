"""Run with python htp/cong-trinh/tests_gallery_order.py."""
import tempfile
import unittest
from pathlib import Path

from build_cong_trinh import images


class GalleryOrderTest(unittest.TestCase):
    def test_selection_replaces_the_legacy_gallery_in_editorial_order(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            for name in ("00-closeup.jpg", "01-after.jpg", "02-before.jpg"):
                (folder / name).touch()
            self.assertEqual(images(folder), ["00-closeup.jpg", "01-after.jpg", "02-before.jpg"])

            selection = folder / "_anh-dang.txt"
            selection.write_text("02-before.jpg\n01-after.jpg\n", encoding="utf-8")
            self.assertEqual(images(folder), ["02-before.jpg", "01-after.jpg"])

            (folder / "02-before.jpg").unlink()
            with self.assertRaisesRegex(ValueError, "02-before"):
                images(folder)


if __name__ == "__main__":
    unittest.main()
