import sys, os, subprocess, venv
from pathlib import Path

B = Path(__file__).resolve().parent
if sys.version_info[:2] != (3, 12):
    raise SystemExit("Install 64-bit Python 3.12 first. / 请先安装 64 位 Python 3.12。")
os.chdir(B)


def install(name, *packages):
    target = B / name
    venv.EnvBuilder(with_pip=True).create(target)
    py = target / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    subprocess.run([py, "-m", "pip", "install", *packages], check=True)
    return py


backend = "onnx" if os.name == "nt" else "torch"
p = install(
    ".reader",
    "mineru==4.2.1" if os.name == "nt" else "mineru[torch]==4.2.1",
    "python-docx==1.2.0",
    "pypdfium2==5.15.2",
    "Pillow",
)
kit = p.parent / ("mineru-kit.exe" if os.name == "nt" else "mineru-kit")
os.environ["MINERU_HOME"] = str(B / ".state")
os.environ["MINERU_TELEMETRY_DISABLED"] = "1"
os.environ["PYTHONUTF8"] = "1"
state = B / ".state"
state.mkdir(exist_ok=True)
if not (state / "config.yaml").exists():
    (state / "config.yaml").write_text(
        "model:\n  base_dir: "
        + str(state / "models").replace(chr(92), "/")
        + "\n  small_backend: "
        + backend
        + "\n  vlm:\n    engine: llama-cpp\n    max_concurrency: 1\n",
        encoding="utf8",
    )
for act in ("download", "verify"):
    subprocess.run(
        [
            kit,
            "models",
            act,
            "--tier",
            "standard",
            "--small-backend",
            backend,
            "--vlm-engine",
            "llama-cpp",
        ],
        check=True,
    )
print("Installing the second engine. / 主引擎已安装。正在准备第二引擎。")
q = install(".check", "paddleocr==3.7.0", "paddlepaddle==3.3.1")
subprocess.run([q, "secondary.py", "--setup"], check=True)
(B / ".dual-ready").touch()
print("Ready. Run Start to open Shuye. / 安装完成，请运行启动文件。")
