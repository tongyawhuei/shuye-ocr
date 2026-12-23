import os, sys, subprocess, webbrowser, urllib.request, json
from pathlib import Path

B = Path(__file__).resolve().parent
p = B / ".reader" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if not p.is_file():
    raise SystemExit("Run Install first. / 请先运行首次安装。")
os.chdir(B)
os.environ.update(
    SHUYE_PORT="18766",
    MINERU_HOME=str(B / ".state"),
    PYTHONUTF8="1",
    SHUYE_DATA=str(B / "library"),
)
address = "http://127.0.0.1:18766/"
try:
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(
        address + "health", timeout=2
    ) as r:
        if json.load(r).get("app") != "shuye-1":
            raise RuntimeError("Port already in use. / 端口被占用")
    webbrowser.open(address)
except OSError:
    print(
        "Keep this window open while processing. / 识别期间请保留此窗口。完成后可关闭。"
    )
    subprocess.run([p, "-B", "app.py", "--open"], check=True)
