"""Exercise installed desktop builds on two synthetic Chinese pages."""

import hashlib
import io
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent / "build" / "InstalledShuye"
if sys.platform == "darwin" and "--read" in sys.argv:
    ROOT = Path(os.environ["SHUYE_TEST_RESOURCES"])
sys.path.insert(0, str(ROOT))


def install_and_test(work):
    import desktop
    import test_upgrade as upgrade

    assert desktop.ROOT == ROOT
    # Expand Windows 8.3 aliases before writing the launcher ready stamp.
    tmp = work.resolve(strict=True)
    work = tmp / "Shuye OCR/runtime-1.1"
    work.mkdir(parents=True)
    os.environ.update(
        SHUYE_WORK=str(work),
        SHUYE_DATA=str(work / "library"),
        MINERU_HOME=str(work / ".state"),
        PATH=str(desktop.PY.parent) + os.pathsep + os.environ["PATH"],
    )
    if os.getenv("GITHUB_ACTIONS") != "true":
        raise RuntimeError("Run the installer overwrite test only on a disposable CI runner")
    old = tmp / "old.exe"
    subprocess.run(["curl.exe", "-fsSL", "--retry", "3",
                    "https://github.com/tongyawhuei/shuye-ocr/releases/download/v1.1.2/Shuye-OCR-1.1.2-Windows-x64.exe",
                    "-o", old], check=True)
    assert upgrade.digest(old) == upgrade.OLD["exe"]
    candidate = ROOT.parent.parent / "dist/Shuye-OCR-1.1.3-Windows-x64.exe"
    # NSIS /D= must be last and unquoted. Avoid subprocess quoting the switch.
    target = tmp / "UpgradeShuye"
    assert " " not in str(target)

    def apply_installer(path):
        subprocess.run([path, "/S", "/D=" + str(target)], check=True, timeout=120)
        assert (target / "desktop.py").is_file() and (target / "engine.py").is_file(), target

    apply_installer(old)
    assert upgrade.digest(target / "engine.py") != upgrade.digest(ROOT / "engine.py")
    print("Verified old installation before OCR setup", flush=True)

    def install(previous):
        if previous:
            (work / "ready").write_text(str(target / "python/python.exe"), encoding="utf8")
        else:
            apply_installer(candidate)
            assert upgrade.digest(target / "engine.py") == upgrade.digest(ROOT / "engine.py")

    subprocess.run(desktop.setup_command(), check=True, cwd=work)
    font = work / "font.otf"
    subprocess.run([
        "curl.exe", "-fsSL", "--retry", "3",
        "https://raw.githubusercontent.com/notofonts/noto-cjk/main/Sans/OTF/SimplifiedChinese/NotoSansCJKsc-Regular.otf",
        "-o", str(font),
    ], check=True)
    assert hashlib.sha256(font.read_bytes()).hexdigest() == (
        "2c76254f6fc379fddfce0a7e84fb5385bb135d3e399294f6eeb6680d0365b74b"
    )
    subprocess.run([
        work / ".reader/Scripts/python.exe", "-u", Path(__file__).resolve(), "--read"
    ], cwd=work, check=True)

    env = dict(os.environ, LOCALAPPDATA=str(tmp), SHUYE_DATA=str(work.parent / "library"))
    upgrade.upgrade(tmp, target, env, install)


def read_pages():
    from PIL import Image, ImageFont, ImageDraw
    from docx import Document
    import engine as e

    assert e.B == ROOT
    lines = ["春天到了花园里的花开了", "夜晚的天空有很多星星"]
    common = ["山上有树河里有鱼", "我们每天都在读书"]
    imgs = []
    font = ImageFont.truetype(
        "/System/Library/Fonts/STHeiti Medium.ttc" if sys.platform == "darwin" else "font.otf", 76
    )
    for line in lines:
        im = Image.new("RGB", (1400, 1800), "white")
        g = ImageDraw.Draw(im)
        for i, t in enumerate([line, *common]):
            g.text((120, 340 + 150 * i), t, font=font, fill="black")
        imgs.append(im)
    path = e.DATA / "scan.pdf"
    imgs[0].save(path, save_all=True, append_images=imgs[1:], resolution=160)
    for mode in ("single", "dual"):
        src = e.DATA / (mode + ".pdf")
        shutil.copyfile(path, src)
        job = e.ingest(src, "Sample.pdf", "", mode, "auto")
        d = e.DATA / job["id"]
        try:
            e.process_job(d)
        except Exception:
            if (d / "run.log").exists():
                print((d / "run.log").read_text(encoding="utf8", errors="replace")[-5000:])
            raise
        j = e.read(d / "job.json")
        assert j["done"] == [1, 2] and j["status"] == "done"
        for i, t in enumerate(lines, 1):
            result = e.read(d / str(i) / "page.json")
            for key in (["text", "other"] if mode == "dual" else ["text"]):
                print(mode, i, key, result[key])
                assert all(s in re.sub(r"\s", "", result[key]) for s in [t, *common])
        with zipfile.ZipFile(d / j["out"] / "bundle.zip") as z:
            assert z.testzip() is None
            for ext in [".txt", ".md", ".docx"]:
                raw = z.read(next(f for f in z.namelist() if f.endswith(ext)))
                if ext == ".docx":
                    text = "".join(p.text for p in Document(io.BytesIO(raw)).paragraphs)
                else:
                    text = raw.decode("utf-8-sig")
                text = re.sub(r"\s", "", text)
                assert text.index(lines[0]) < text.index(lines[1])
                assert all(text.count(t) == 2 for t in common)
                print(mode, ext, "OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--read"]:
        read_pages()
    else:
        if os.getenv("GITHUB_ACTIONS") != "true" or os.name != "nt":
            raise RuntimeError("Installer test requires a disposable Windows runner")
        # Edge inherits the launcher's LOCALAPPDATA and may keep its cache open.
        # Own only our test files. The hosted runner disposes of its browser profile.
        tmp = Path(tempfile.mkdtemp(prefix="ShuyeCI-", dir=os.environ["RUNNER_TEMP"]))
        try:
            install_and_test(tmp)
        finally:
            for name in ("Shuye OCR", "UpgradeShuye", "backup"):
                directory = tmp / name
                if directory.exists():
                    shutil.rmtree(directory)
            (tmp / ".upgrade-test").unlink(missing_ok=True)
            (tmp / "old.exe").unlink(missing_ok=True)
            if not any(tmp.iterdir()):
                tmp.rmdir()
