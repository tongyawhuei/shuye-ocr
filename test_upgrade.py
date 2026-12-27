"""Exercise an installed 1.1.2 library in a disposable profile only."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from unittest.mock import patch

WIN = os.name == "nt"
BASE = Path(__file__).resolve().parent
OLD = {"exe": "b985ecb99e97f2d279440b0528a15d6944db124064ce1fc27bb430a919403b75",
       "dmg": "06cc123a12a0c056f441382c2a359268f859e43e8d3c1f4101d11d800ef15553"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest(root):
    return {p.relative_to(root).as_posix(): digest(p)
            for p in sorted(root.rglob("*")) if p.is_file()}


def verify(lib, saved, after=False):
    for name, expected in saved.items():
        if after and Path(name).name in ("job.json", "run.log", "运行日志.txt"):
            continue
        assert digest(lib / name) == expected, name


def exercise(root, phase):
    sys.path.insert(0, str(root))
    import engine as e
    from PIL import Image, ImageDraw, ImageFont
    from docx import Document

    lib = e.DATA
    assert e.B.samefile(root), (e.B, root)
    assert lib.samefile(Path(os.environ["SHUYE_DATA"])), lib
    assert (lib.parent / ".upgrade-test").is_file(), lib
    studio = lib.name == "本地书库"
    if phase == "seed":
        assert not list(lib.iterdir())
        # Protect the old Mac loader while creating the fixture.
        if not WIN:
            e.env["HF_DEACTIVATE_ASYNC_LOAD"] = "1"
        font = ImageFont.truetype("font.otf" if WIN else "/System/Library/Fonts/STHeiti Medium.ttc", 70)
        for label, count in [("complete", 2), ("partial", 3)]:
            pages = []
            for i in range(count):
                im = Image.new("RGB", (1200, 1400), "white")
                g = ImageDraw.Draw(im)
                g.text((100, 150), f"山上有树河里有鱼 {i+1}", font=font, fill="black")
                g.ellipse((220, 500, 760, 850), fill="green")
                pages.append(im)
            src = lib / "scan.pdf"
            pages[0].save(src, save_all=True, append_images=pages[1:], resolution=150)
            j = e.ingest(src, label+".pdf", "", "single", "auto", False)
            d = lib / j["id"]
            e.batch(d, j, [1, 2])
            p = d / "1/page.json"
            r = e.read(p)
            assert r["base"] and r["text"]
            # Keep the illustration test deterministic even if layout misses it.
            if not r["figs"]:
                pages[0].crop((220, 500, 760, 850)).save(p.parent / "leaf.png")
                r["figs"] = ["leaf.png"]
                r["text"] += "\n\n" + ("〔插图1〕" if studio else "〔Fig. 1〕")
                e.dump(p, r)
            if count == 2:
                e.process_job(d)
            for i in (1, 2):
                r = e.edit(d, 1, r["text"] + f"\n校改{i}", i-1, True)
            if count == 2:
                e.export(d)
        return

    e.recover()
    jobs = e.jobs()
    assert len(jobs) == 2
    for j in jobs:
        d = lib / j["id"]
        page = d / "1"
        p = page / "page.json"
        r = e.read(p)
        assert j["checked"] == [1] and j["done"] == [1, 2]
        assert r["version"] == 2 and "校改2" in r["text"]
        assert r["figs"] and all((page / name).is_file() for name in r["figs"])
        assert all((page / f"修订前_{i}.json").exists() for i in (0, 1))
        if j["total"] == 3:
            assert j["status"] == "paused"
            j["status"] = "queued"
            e.dump(d / "job.json", j)
            with patch.object(e, "batch", wraps=e.batch) as batches:
                e.process_job(d)
                assert [call.args[2] for call in batches.call_args_list] == [[3]]
        else:
            assert j["status"] == "done"
        e.edit(d, 1, r["text"]+"\n校改3", 2, True)
        assert e.read(page / "修订前_2.json") == r
        assert e.read(p)["version"] == 3
        e.export(d)
        current = e.read(d / "job.json")
        assert current["done"] == j["pages"] and current["checked"] == [1]
        out = d / current["out"]
        for ext in ("txt", "md", "docx"):
            f = next(out.glob("*."+ext))
            body = ("".join(x.text for x in Document(f).paragraphs)
                    if ext == "docx" else f.read_text(encoding="utf-8-sig"))
            assert "校改3" in body
        print("Checked history, figures, resume and exports:", j["name"])


def launch_and_quit(root, env):
    command = ([root / "python/python.exe", "-I", root / "desktop.py"] if WIN
               else [root.parent / "MacOS/Shuye"])
    for port in (18768, 18769):
        with socket.socket() as sock:
            assert sock.connect_ex(("127.0.0.1", port)) != 0, "Desktop in use"
    proc = subprocess.Popen(command, env=env, start_new_session=not WIN)
    http = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    addr = "http://127.0.0.1:18769/"
    try:
        for _ in range(120):
            assert proc.poll() is None
            try:
                with http.open(addr, timeout=2) as response:
                    key = re.search(r'name="session" content="([^"]+)"', response.read().decode())[1]
                break
            except OSError:
                time.sleep(.5)
        else:
            raise RuntimeError("Launcher timeout")
        def post(path):
            req = urllib.request.Request(addr+path, b"{}", {"X-Shuye": key})
            with http.open(req, timeout=5) as res:
                return json.load(res)
        assert {j["name"] for j in post("list")["jobs"]} == {"complete", "partial"}
        assert not post("quit")["busy"]
        assert proc.wait(timeout=20) == 0
    finally:
        if proc.poll() is None:
            if WIN:
                subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"])
            else:
                import signal
                os.killpg(proc.pid, signal.SIGTERM)
            proc.wait(timeout=10)


def upgrade(tmp, root, env, install, studio=False):
    lib = Path(env["SHUYE_DATA"])
    assert __debug__ and lib.resolve().is_relative_to(tmp.resolve()) and not lib.exists()
    work = Path(env["SHUYE_WORK"])
    reader = work / (".reader/Scripts/python.exe" if WIN else ".reader/bin/python")
    lib.parent.mkdir(parents=True, exist_ok=True)
    (lib.parent / ".upgrade-test").touch()
    def phase(mode):
        subprocess.run([reader, "-B", Path(__file__).resolve(), root, mode],
                       cwd=work, env=env, check=True, timeout=600)
    install(True)
    phase("seed")
    if not studio:
        launch_and_quit(root, env)
    backup = tmp / "backup"
    shutil.copytree(lib, backup)
    hashes = manifest(backup)
    assert hashes == manifest(lib)
    print("Pre-upgrade SHA256", json.dumps(hashes, sort_keys=True), flush=True)
    install(False)
    for _ in range(2):
        if not studio:
            launch_and_quit(root, env)
        verify(lib, hashes)
    phase("check")
    immutable = {k:v for k,v in hashes.items() if not k.endswith("/1/page.json")}
    verify(lib, immutable, after=True)
    print("Upgrade passed:", sys.platform, "studio" if studio else "desktop 1.1.2 -> 1.1.3")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("Run through the platform test harness with assertions enabled")
    exercise(Path(sys.argv[1]), sys.argv[2])
