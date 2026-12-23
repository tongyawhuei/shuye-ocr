"""Desktop entry point. Only the bundled standard library is needed at startup."""

import secrets, html, http.server, json, os, subprocess, sys, threading, time, urllib.request, webbrowser, traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WIN = os.name == "nt"
HOME = (
    Path(os.environ["LOCALAPPDATA"])
    if WIN
    else Path.home() / "Library/Application Support"
)
DATA = HOME / "Shuye OCR"
WORK = DATA / "runtime-1.1"
PY = ROOT / "python" / ("python.exe" if WIN else "bin/python3.12")
READER = WORK / ".reader" / ("Scripts/python.exe" if WIN else "bin/python")
LOG = DATA / "setup.log"
PORT = 18768
URL = "http://127.0.0.1:18769/"
STAGE = f"http://127.0.0.1:{PORT}/"
stage = "Starting / 正在启动"
flags = subprocess.CREATE_NO_WINDOW if WIN else 0


def setup_command():
    # Isolated Python ignores PYTHONUTF8. Redirected setup logs need explicit UTF-8.
    return [PY, "-I", "-X", "utf8", "-u", ROOT / "setup_local.py"]


def running():
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(
            URL + "health", timeout=1
        ) as r:
            return json.load(r).get("app") == "shuye-1"
    except Exception:
        return False


retry = threading.Event()
key = secrets.token_urlsafe()


class Progress(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        if (
            self.headers.get("Origin") != STAGE.rstrip("/")
            or self.path != "/retry/" + key
        ):
            return self.send_error(403)
        retry.set()
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()

    def do_GET(self):
        if self.headers.get("Host") != f"127.0.0.1:{PORT}" or self.path != "/":
            return self.send_error(404)
        if running():
            self.send_response(302)
            self.send_header("Location", URL)
            self.end_headers()
            return
        failed = stage.startswith("Setup stopped")
        hint = (
            "Check your connection and free space, then select Retry.<br>检查网络和磁盘空间，点击重试。"
            if failed
            else "First run downloads the OCR engines and models (several GB). Keep your computer awake. This page will open your library automatically.<br><br>首次运行将自动下载识别引擎及模型（数 GB）。请保持电脑唤醒，完成后会自动进入书库。"
        )
        action = (
            f'<form method="post" action="/retry/{key}"><button>Retry / 重新尝试</button></form>'
            if failed
            else ""
        )
        status = WORK / "step.txt"
        label = (
            html.escape(status.read_text(encoding="utf8"))
            if status.exists() and stage.startswith("Installing")
            else stage
        )
        page = f"""<!doctype html><meta charset=utf-8><title>Shuye OCR</title>
        <style>body{{margin:12vh auto;width:min(88%,640px);background:#f4f0e6;color:#24473e;font:17px/1.6 system-ui}}h1{{color:#8a3025;font:36px Georgia}}progress{{width:100%;accent-color:#8a3025}}small{{overflow-wrap:anywhere}}</style>
        <h1>Shuye OCR · 书页研读</h1><h3>{label}</h3>{action}
        {"" if failed else "<meta http-equiv=refresh content=3><progress></progress>"}
        <p>{hint}</p><small>Setup log / 安装日志<br>{html.escape(str(LOG))}</small>"""
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'",
        )
        self.end_headers()
        self.wfile.write(page.encode())


def main():
    global stage
    os.umask(0o077)
    if running():
        webbrowser.open(URL)
        return
    WORK.mkdir(parents=True, exist_ok=True)
    os.chdir(WORK)
    os.environ.update(
        SHUYE_WORK=str(WORK),
        SHUYE_DATA=str(DATA / "library"),
        SHUYE_PORT="18769",
        MINERU_HOME=str(WORK / ".state"),
        PYTHONUTF8="1",
        PYTHONNOUSERSITE="1",
        PYTHONDONTWRITEBYTECODE="1",
        SHUYE_DESKTOP="1",
    )
    for k in ("PYTHONHOME", "PYTHONPATH", "VIRTUAL_ENV"):
        os.environ.pop(k, None)
    os.environ["PATH"] = str(PY.parent) + os.pathsep + os.environ.get("PATH", "")
    try:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Progress)
    except OSError:
        webbrowser.open(STAGE)
        return
    threading.Thread(target=server.serve_forever, daemon=True).start()
    webbrowser.open(STAGE)
    with LOG.open("a", encoding="utf8") as log:
        while True:
            try:
                stamp = WORK / "ready"
                if not (
                    stamp.exists()
                    and stamp.read_text(encoding="utf8") == str(PY)
                    and READER.exists()
                    and (WORK / ".dual-ready").exists()
                ):
                    stage = "Installing OCR engines and models / 正在安装识别引擎及模型"
                    subprocess.run(
                        setup_command(),
                        stdout=log,
                        stderr=log,
                        check=True,
                        creationflags=flags,
                    )
                    stamp.write_text(str(PY), encoding="utf8")
                stage = "Opening library / 正在打开书库"
                proc = subprocess.Popen(
                    [READER, "-B", ROOT / "app.py"],
                    stdout=log,
                    stderr=log,
                    creationflags=flags,
                )
                if proc.wait():
                    raise RuntimeError("Local service stopped unexpectedly")
                break
            except Exception:
                traceback.print_exc(file=log)
                log.flush()
                stage = "Setup stopped / 启动未完成"
                if not retry.wait(900):
                    break
                retry.clear()
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    sys.exit(main())
