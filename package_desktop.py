"""Build a self-contained launcher on a native Windows or Apple silicon runner."""

import hashlib, os, platform, plistlib, shutil, subprocess, sys, zipfile
from pathlib import Path

WIN = os.name == "nt"
BASE = Path(__file__).resolve().parent
os.chdir(BASE)
BUILD = BASE / "build"
DIST = BASE / "dist"
APP = BUILD / "image/Shuye OCR.app/Contents"
DEST = BUILD / "payload" if WIN else APP / "Resources"
FILES = "desktop.py setup_local.py secondary.py app.py engine.py ui.js index.html ui.css LICENSE NOTICE.md test_shuye.py".split()


def run(*args, **kw):
    subprocess.run(list(map(str, args)), check=True, **kw)


def download(name, url, digest):
    path = BUILD / name
    if not path.exists():
        run(
            "curl.exe" if WIN else "curl",
            "--fail",
            "-LsS",
            "--retry",
            "4",
            url,
            "-o",
            path,
        )
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Invalid checksum: " + name)
    return path


def build():
    if not WIN and (sys.platform != "darwin" or platform.machine() != "arm64"):
        raise SystemExit("Use Apple silicon or Windows x64")
    DEST.mkdir(parents=True, exist_ok=False)
    DIST.mkdir(exist_ok=True)
    for f in FILES:
        shutil.copyfile(f, DEST / f)
    arch = "x86_64-pc-windows-msvc" if WIN else "aarch64-apple-darwin"
    digest = (
        "51ce1061f62891598a63d3adefd55d4e6381ac82f2d2dbc7fe352511789831da"
        if WIN
        else "608715a9847420a9928bdf8d2fb8138b85fdd688880a5f957c25513160597255"
    )
    archive = download(
        "runtime.tgz",
        f"https://github.com/astral-sh/python-build-standalone/releases/download/20261215/cpython-3.12.16%2B20261215-{arch}-install_only_stripped.tar.gz",
        digest,
    )
    run("tar", "-xzf", archive, "-C", DEST)
    notices = download(
        "notices.zip",
        "https://codeload.github.com/astral-sh/python-build-standalone/zip/refs/tags/20261215",
        "826ec3680fc1eabfba6f31cd7b5a8c4cb0a4c95ca028460697693f5923ad2e2e",
    )
    lic = DEST / "runtime-licenses"
    lic.mkdir()
    with zipfile.ZipFile(notices) as z:
        for name in z.namelist():
            if name.count("/") == 1 and Path(name).name.startswith("LICENSE"):
                (lic / Path(name).name).write_bytes(z.read(name))
    if WIN:
        (BUILD / "remove.nsh").write_text(
            "\n".join('Delete "$INSTDIR\\' + f + '"' for f in FILES)
            + '\nRMDir /r "$INSTDIR\\runtime-licenses"\n'
        )
        run(
            shutil.which("makensis") or r"C:\Program Files (x86)\NSIS\makensis.exe",
            "/V2",
            "windows.nsi",
        )
    else:
        (APP / "MacOS").mkdir()
        exe = APP / "MacOS/Shuye"
        exe.write_text("""#!/bin/sh
cd "$(dirname "$0")/../Resources" || exit 1
exec "$PWD/python/bin/python3.12" -I -B "$PWD/desktop.py"
""")
        exe.chmod(0o755)
        (APP / "Info.plist").write_bytes(
            plistlib.dumps(
                dict(
                    CFBundleName="Shuye OCR",
                    CFBundleIdentifier="io.github.tongyawhuei.shuye",
                    CFBundleExecutable="Shuye",
                    CFBundleVersion="110",
                    CFBundleShortVersionString="1.1.0",
                    CFBundlePackageType="APPL",
                    LSMinimumSystemVersion="14.0",
                    LSUIElement=True,
                )
            )
        )
        (BUILD / "image/Applications").symlink_to("/Applications")
        run("codesign", "--force", "--deep", "--sign", "-", APP.parent)
        run("codesign", "--verify", "--deep", "--strict", APP.parent)
        run(
            "hdiutil",
            "create",
            "-volname",
            "Shuye OCR",
            "-srcfolder",
            BUILD / "image",
            "-format",
            "UDZO",
            DIST / "Shuye-OCR-1.1.0-Mac-arm64.dmg",
        )


def test():
    root = DEST
    if WIN:
        root = BUILD / "Installed Shuye"
        run(next(DIST.glob("*.exe")), "/S", "/D=" + str(root))
    else:
        run("hdiutil", "verify", next(DIST.glob("*.dmg")))
    py = root / "python" / ("python.exe" if WIN else "bin/python3.12")
    run(py, "-I", "-c", "import sys,ssl,venv;assert sys.version_info[:2]==(3,12)")
    testdir = BUILD / "Test profile"
    run(py, "-I", "-m", "venv", testdir)
    python = testdir / ("Scripts/python.exe" if WIN else "bin/python")
    run(
        python,
        "-m",
        "pip",
        "install",
        "python-docx==1.2.0",
        "pypdfium2==5.15.2",
        "Pillow",
    )
    run(python, "-B", root / "test_shuye.py")


if __name__ == "__main__":
    test() if "--test" in sys.argv else build()
