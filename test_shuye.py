"""Run with the reader interpreter. No PDF, model or network required."""

import os
import tempfile
import unittest
import zipfile
from pathlib import Path
from PIL import Image


class ShuyeTests(unittest.TestCase):
    def test_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.environ["SHUYE_DATA"] = tmp
            import engine as e

            self.assertEqual(e.select("1-2,4", 4), [1, 2, 4])
            with self.assertRaises(ValueError):
                e.select("5", 4)
            self.assertTrue(e.check_diff("Book 甲", "Book 乙"))
            d = Path(tmp) / "sample"
            page = d / "1"
            page.mkdir(parents=True)
            Image.new("RGB", (160, 80), "green").save(page / "leaf.png")
            text = "A leaf 叶\n\n〔Fig. 1〕"
            e.dump(
                page / "page.json",
                dict(
                    text=text,
                    version=1,
                    figs=["leaf.png"],
                    diff=[],
                    warn=[],
                    low=[],
                    omit=[],
                ),
            )
            e.dump(
                d / "job.json",
                dict(
                    name="Garden",
                    pages=[1],
                    done=[1],
                    checked=[],
                    flags={},
                    mode="single",
                    lang="en",
                ),
            )
            with self.assertRaises(ValueError):
                e.edit(d, 1, "Lost marker", 1, False)
            e.edit(d, 1, text + "\n\nGreen 绿色", 1, True)
            for lang, heading in [("en", "PDF page 1"), ("zh", "PDF 第 1 页")]:
                e.export(d, lang)
                out = d / e.read(d / "job.json")["out"]
                with zipfile.ZipFile(next(out.glob("*.docx"))) as z:
                    self.assertIn(heading, z.read("word/document.xml").decode())
                    self.assertTrue(
                        any(n.startswith("word/media/") for n in z.namelist())
                    )
                with zipfile.ZipFile(out / "bundle.zip") as z:
                    self.assertIsNone(z.testzip())
                    self.assertIn("figures/P0001_leaf.png", z.namelist())
                self.assertIn(
                    "Green 绿色",
                    next(out.glob("*.txt")).read_text(encoding="utf-8-sig"),
                )
            self.assertEqual(len(list(d.glob("export_*"))), 2)


if __name__ == "__main__":
    unittest.main()
