"""Build and exercise an Apple silicon release locally with a disposable library."""

import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

ROOT = Path(__file__).resolve().parent
CODEX = Path.home() / "Documents/Codex"


def run(*args, **kwargs):
    subprocess.run(list(map(str, args)), check=True, **kwargs)


def launch(app, home, env):
    for port in (18768, 18769):
        with socket.socket() as sock:
            if sock.connect_ex(("127.0.0.1", port)) == 0:
                raise RuntimeError("Shuye port in use. Quit the desktop app before testing.")
    proc = subprocess.Popen(
        [app / "Contents/MacOS/Shuye"], env=dict(env, HOME=str(home), BROWSER="/usr/bin/true"),
        start_new_session=True,
    )
    try:
        http = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for _ in range(120):
            if proc.poll() is not None:
                raise RuntimeError("Desktop exited before startup")
            try:
                with http.open("http://127.0.0.1:18769/health", timeout=2) as response:
                    if json.load(response).get("app") == "shuye-1":
                        assert Path(env["SHUYE_DATA"]).is_dir()
                        print("Installed launcher and isolated library OK")
                        return
            except OSError:
                pass
            time.sleep(0.5)
        raise RuntimeError("Desktop startup timed out")
    finally:
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGTERM)
            proc.wait(timeout=15)


def check(tmp, out, source):
    build = tmp / "candidate"
    build.mkdir()
    for file in subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0"):
        if file and "/" not in file:
            shutil.copy2(ROOT / file, build / file)
    (build / "build").mkdir()
    for name in ("notices.zip", "runtime.tgz"):
        cached = ROOT / "build" / name
        if cached.is_file():
            shutil.copy2(cached, build / "build")
    env = dict(os.environ, TMPDIR=str(tmp), PIP_NO_CACHE_DIR="1", PYTHONUTF8="1")
    env.pop("PYTHONOPTIMIZE", None)
    run(sys.executable, "package_desktop.py", cwd=build, env=env)
    run(sys.executable, "package_desktop.py", "--test", cwd=build, env=env)
    dmg, = (build / "dist").glob("*.dmg")
    mount = tmp / "mount"
    mount.mkdir()
    app = tmp / "Applications/Shuye OCR.app"
    app.parent.mkdir()
    import test_upgrade as upgrade
    old = ROOT / "dist/verified-v1.1.2/Shuye-OCR-1.1.2-Mac-arm64.dmg"
    assert upgrade.digest(old) == upgrade.OLD["dmg"]

    def install(previous):
        image = old if previous else dmg
        run("hdiutil", "attach", "-readonly", "-nobrowse", "-mountpoint", mount, image)
        try:
            if app.exists():
                shutil.rmtree(app)
            run("ditto", mount / app.name, app)
        finally:
            run("hdiutil", "detach", mount)
        run("codesign", "--verify", "--deep", "--strict", app)

    home = tmp / "home"
    data = home / "Library/Application Support/Shuye OCR"
    work = data / "runtime-1.1"
    work.mkdir(parents=True)
    resources = app / "Contents/Resources"
    for name, target in [(".reader", "mineru"), (".check", "paddleocr")]:
        path = CODEX / "envs" / target
        if not (path / "bin/python").is_file():
            raise RuntimeError(f"Missing local environment: {target}")
        (work / name).symlink_to(path)
    (work / ".dual-ready").touch()
    (work / "ready").write_text(str(resources / "python/bin/python3.12"))
    (work / ".state").mkdir()
    shutil.copyfile(CODEX / "tools/mineru/state/config.yaml", work / ".state/config.yaml")
    env.update(SHUYE_WORK=str(work), SHUYE_DATA=str(data / "library"),
               MINERU_HOME=str(work / ".state"), HF_HUB_OFFLINE="1")
    env.update(HOME=str(home), BROWSER="/usr/bin/true")
    upgrade.upgrade(tmp, resources, env, install)
    launch(app, home, env)
    env.update(HOME=str(Path.home()), SHUYE_DATA=str(tmp / "clean-library"))
    env["SHUYE_TEST_RESOURCES"] = str(resources)
    run(work / ".reader/bin/python", "-B", build / "test_windows_ocr.py",
        "--read", cwd=tmp, env=env)
    out.mkdir(parents=True, exist_ok=False)
    shutil.copy2(dmg, out / dmg.name)
    digest = hashlib.sha256(dmg.read_bytes()).hexdigest()
    (out / "SHA256SUMS.txt").write_text(f"{digest}  {dmg.name}\n")
    print("Verified Mac", source, out / dmg.name, digest)


if __name__ == "__main__":
    if platform.system() != "Darwin" or platform.machine() != "arm64" or os.getenv("CI"):
        raise SystemExit("Run on the local Apple silicon Mac only.")
    if not __debug__ or subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT):
        raise SystemExit("Use a clean checkout and keep assertions enabled.")
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    parent = CODEX / "work/临时文件" / (time.strftime("%Y-%m-%d") + "-shuye-mac-" + sha[:8])
    parent.mkdir(parents=True, exist_ok=True)
    dest = ROOT / "dist" / ("mac-" + sha) / time.strftime("%Y%m%d-%H%M%S")
    with tempfile.TemporaryDirectory(dir=parent) as folder:
        check(Path(folder), dest, sha)
    if not any(parent.iterdir()):
        parent.rmdir()
