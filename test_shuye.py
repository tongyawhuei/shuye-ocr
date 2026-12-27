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

    def test_queue(self):
        from unittest.mock import patch
        import subprocess, sys

        with tempfile.TemporaryDirectory() as tmp:
            os.environ["SHUYE_DATA"] = tmp
            import engine as e

            root = Path(tmp)

            def add(n):
                d = root / f"{n:016x}"
                d.mkdir()
                e.dump(
                    d / "job.json",
                    dict(
                        id=d.name,
                        status="queued",
                        created=n,
                        pages=[1, 2],
                        done=[],
                        flags={},
                    ),
                )
                return d

            with patch.object(e, "DATA", root):
                d = add(1)
                self.assertTrue(e.control(d, "/delete")["busy"])
                self.assertEqual(e.control(d, "/cancel")["status"], "cancelled")
                self.assertTrue(e.control(d, "/delete")["deleted"])
                self.assertTrue((root / "已删除任务" / d.name / "job.json").exists())
                self.assertFalse(e.jobs())
                d = add(2)
                with patch.object(e, "IDLE_LIMIT", 0.1):
                    with self.assertRaises(subprocess.TimeoutExpired):
                        e.run(
                            [sys.executable, "-c", "import time; time.sleep(30)"],
                            d,
                            d / "test.log",
                        )

                def cancel(d, j, nums):
                    e.control(d, "/cancel")
                    e.check_cancel(d)

                with patch.object(e, "batch", cancel):
                    e.run_next()
                self.assertEqual(e.jobs()[0]["status"], "cancelled")
                d = add(3)

                def moved(d, j, nums):
                    d.rename(root / "moved")
                    raise FileNotFoundError()

                with patch.object(e, "batch", moved):
                    e.run_next()
                d = add(4)
                with patch.object(
                    e, "batch", side_effect=subprocess.TimeoutExpired("OCR", 1)
                ) as b:
                    e.run_next()
                    self.assertEqual(
                        [c.args[2] for c in b.call_args_list], [[1, 2], [1], [1], [1]]
                    )
                self.assertEqual(e.jobs()[-1]["status"], "error")
                d = add(5)
                calls = []

                def transient(d, j, nums):
                    calls.append(nums)
                    if len(calls) <= 3:
                        raise subprocess.TimeoutExpired("OCR", 1)
                    j["done"].extend(nums)
                    e.dump(d / "job.json", j)

                with patch.object(e, "batch", transient), patch.object(e, "export"):
                    e.run_next()
                self.assertEqual(calls, [[1, 2], [1], [1], [1], [2]])
                self.assertEqual(e.jobs()[-1]["status"], "done")


if __name__ == "__main__":
    unittest.main()
