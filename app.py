import http.server as http, urllib.parse as url, webbrowser, mimetypes
from engine import *

PORT = int(os.getenv("SHUYE_PORT", "18766"))
HOST = "127.0.0.1"
addr = f"{HOST}:{PORT}"
token = secrets.token_urlsafe()


def job(q):
    k = q.get("id", "")
    if not re.fullmatch("[0-9a-f]{16}", k):
        raise ValueError("请先选择一本书")
    d = DATA / k
    with lock:
        return d, read(d / "job.json")


def reveal(p):
    if sys.platform == "darwin":
        subprocess.Popen(["/usr/bin/open", str(p)])
    elif os.name == "nt":
        os.startfile(p)
    else:
        subprocess.Popen(["xdg-open", str(p)])


class Handler(http.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(
        self, x, mime="application/json; charset=utf-8", status=200, download=None
    ):
        if isinstance(x, Path):
            size = x.stat().st_size
        else:
            if not isinstance(x, bytes):
                x = json.dumps(x, ensure_ascii=False).encode()
            size = len(x)
        self.send_response(status)
        for a, b in [
            ("Content-Type", mime),
            ("Content-Length", str(size)),
            ("Cache-Control", "no-store"),
            ("X-Content-Type-Options", "nosniff"),
            ("Referrer-Policy", "no-referrer"),
            (
                "Content-Security-Policy",
                "default-src 'self'; frame-ancestors 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'none'",
            ),
        ]:
            self.send_header(a, b)
        if download:
            self.send_header(
                "Content-Disposition",
                "attachment; filename*=UTF-8''" + url.quote(download),
            )
        self.end_headers()
        if isinstance(x, Path):
            with x.open("rb") as f:
                shutil.copyfileobj(f, self.wfile)
        else:
            self.wfile.write(x)

    def handle_api(self):
        path = url.urlsplit(self.path)
        q = dict(url.parse_qsl(path.query))
        a = path.path
        if (
            self.headers.get("Host") != addr
            or self.headers.get("Origin", "http://" + addr) != "http://" + addr
        ):
            return self.send({"error": "仅接受本机页面"}, status=403)
        if self.command == "GET":
            if a == "/":
                return self.send(
                    (B / "index.html")
                    .read_text(encoding="utf8")
                    .replace("SESSION_KEY", token)
                    .encode(),
                    "text/html; charset=utf-8",
                )
            if a in ["/ui.js", "/ui.css"]:
                return self.send(
                    B / a[1:], "text/javascript" if a.endswith("js") else "text/css"
                )
            if a == "/favicon.ico":
                return self.send(b"", status=204)
            if a == "/health":
                return self.send(dict(app="shuye-1"))
            if a in ["/image", "/figure", "/download"]:
                if self.headers.get("Sec-Fetch-Site", "same-origin") not in (
                    "same-origin",
                    "none",
                ):
                    return self.send({}, status=403)
                d, j = job(q)
                if a == "/download":
                    fmt = q["format"]
                    if fmt not in ["zip", "md", "txt", "docx"] or not j["out"]:
                        raise ValueError("暂无导出")
                    f = next((d / j["out"]).glob("*." + fmt))
                    return self.send(
                        f, "application/octet-stream", download=j["name"] + "." + fmt
                    )
                n = int(q["page"])
                if n not in j["pages"]:
                    raise ValueError("超出范围")
                if a == "/figure":
                    r = read(d / str(n) / "page.json")
                    return self.send(d / str(n) / r["figs"][int(q["idx"])], "image/png")
                buf = io.BytesIO()
                render(d / "原书.pdf", n, height=2300).save(buf, "PNG")
                return self.send(buf.getvalue(), "image/png")
            return self.send({}, status=404)
        if self.headers.get("X-Shuye") != token:
            return self.send(
                {"error": "本地服务已重开，请先复制未保存文字再刷新"}, status=403
            )
        length = int(self.headers.get("Content-Length", 0))
        if a == "/upload":
            if (
                not 0 < length <= 5 * 1024**3
                or length + 200000000 > shutil.disk_usage(DATA).free
            ):
                raise ValueError("请检查剩余空间，单本上限 5 GB")
            with tempfile.TemporaryDirectory(dir=DATA) as tmp:
                p = Path(tmp) / "incoming.pdf"
                with p.open("wb") as f:
                    while length:
                        chunk = self.rfile.read(min(1024 * 1024, length))
                        if not chunk:
                            raise ValueError("传输中断")
                        length -= len(chunk)
                        f.write(chunk)
                with p.open("rb") as f:
                    if b"%PDF-" not in f.read(1024):
                        raise ValueError("请选择 PDF")
                j = ingest(
                    p,
                    q["name"],
                    q.get("pages", ""),
                    q["mode"],
                    q["layout"],
                    lang=q.get("lang", "zh"),
                )
                return self.send(j)
        if length > 10000000:
            raise ValueError("单页太长")
        v = json.loads(self.rfile.read(length) or b"{}")
        if a == "/list":
            return self.send(
                dict(
                    desktop=os.getenv("SHUYE_DESKTOP") == "1",
                    jobs=jobs()[::-1],
                    dual=pp.is_file(),
                    primary=kit.is_file(),
                )
            )
        if a == "/quit" and os.getenv("SHUYE_DESKTOP") == "1":
            with lock:
                if any(
                    j["status"] in ("queued", "running", "pausing", "cancelling")
                    for j in jobs()
                ):
                    return self.send({"busy": True})
                self.send({"busy": False})
                threading.Thread(target=self.server.shutdown, daemon=True).start()
                return
        if a == "/library":
            reveal(DATA)
            return self.send({})
        d, j = job(v)
        if a in ("/cancel", "/delete"):
            return self.send(control(d, a))
        n = int(v.get("page", 0))
        if a in ("/page", "/edit"):
            if n not in j["done"]:
                raise ValueError("此页尚未完成")
            if a == "/edit":
                return self.send(edit(d, n, v["text"], v["version"], v["checked"]))
            with lock:
                return self.send(read(d / str(n) / "page.json"))
        if a == "/folder":
            reveal(d / j["out"] if j["out"] and j["status"] == "done" else d)
            return self.send({})
        if a == "/export":
            if j["status"] != "done":
                raise ValueError("等待选定的全部页面完成")
            export(d, v.get("lang"))
            return self.send({})
        with lock:
            j = read(d / "job.json")
            if a == "/pause" and j["status"] in ["queued", "running"]:
                j["status"] = "paused" if j["status"] == "queued" else "pausing"
            elif a == "/resume" and j["status"] in ["error", "paused", "cancelled"]:
                j.update(status="queued", msg="")
            else:
                raise ValueError("任务状态已变化，请刷新")
            dump(d / "job.json", j)
        self.send(j)

    def do_GET(self):
        try:
            self.handle_api()
        except (ConnectionError, BrokenPipeError):
            pass
        except ValueError as e:
            self.send({"error": str(e)}, status=400)
        except Exception as e:
            self.send(
                {"error": "操作失败，请检查本地权限、空间和文件。" + type(e).__name__},
                status=500,
            )

    do_POST = do_GET


def main():
    os.umask(0o077)
    server = http.ThreadingHTTPServer((HOST, PORT), Handler)
    recover()
    threading.Thread(target=worker, daemon=True).start()
    if "--open" in sys.argv:
        webbrowser.open("http://" + addr + "/")
    server.serve_forever()


if __name__ == "__main__":
    main()
