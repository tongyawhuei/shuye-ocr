import os, sys, re, subprocess, shutil, zipfile, json, io, tempfile, difflib, threading, time, secrets, unicodedata
from pathlib import Path
import pypdfium2 as pdf
from PIL import Image
from docx import Document
from docx.shared import Mm, Pt
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

B = Path(__file__).resolve().parent
DATA = Path(os.getenv("SHUYE_DATA", B / "library"))
DATA.mkdir(mode=0o700, parents=True, exist_ok=True)
kit = Path(sys.executable).parent / (
    "mineru-kit.exe" if os.name == "nt" else "mineru-kit"
)
WORK = Path(os.getenv("SHUYE_WORK", B))
pp = WORK / ".check" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
if not (WORK / ".dual-ready").is_file():
    pp = B / ".not-ready"
env = dict(
    os.environ,
    HF_HUB_OFFLINE="1",
    MINERU_TELEMETRY_DISABLED="1",
    PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK="True",
    PYTHONUTF8="1",
)
# Avoid concurrent safetensors initialization without disabling MPS inference.
if sys.platform == "darwin":
    env["HF_DEACTIVATE_ASYNC_LOAD"] = "1"
lock = threading.RLock()
pdf_lock = threading.Lock()


def dump(p, v):
    tmp = p.with_suffix(".new")
    tmp.write_text(json.dumps(v, ensure_ascii=False), encoding="utf8")
    os.replace(tmp, p)


def read(p):
    return json.loads(p.read_text(encoding="utf8"))


def render(path, num=None, target=None, height=1550):
    with pdf_lock:
        with pdf.PdfDocument(path) as doc:
            if num is None:
                return len(doc)
            a = doc[num - 1]
            scale = min(height / a.get_height(), 3000 / a.get_width())
            im = a.render(scale=scale).to_pil().convert("RGB")
            if target:
                im.save(target)
            return im


def select(spec, n):
    if not spec.strip():
        return list(range(1, n + 1))
    pages = set()
    for item in spec.replace("，", ",").replace("–", "-").split(","):
        m = re.fullmatch(r"\s*(\d+)(?:\s*-\s*(\d+))?\s*", item)
        if not m:
            raise ValueError("页码请写成 1-5,9")
        a, b = int(m[1]), int(m[2] or m[1])
        if not 1 <= a <= b <= n:
            raise ValueError("页码范围应在 1 到 %d 之间" % n)
        pages.update(range(a, b + 1))
    return sorted(pages)


def safe(s):
    s = re.sub(r"\$([0-9.]+)\s*\\mathrm\{[~ ]*([a-zA-Z]+)\}\$", r"\1 \2", s)
    return re.sub(r'[\x00-\x1f\\/:*?"<>|]+', "_", s).strip(" .")[:64] or "未命名"


def ingest(path, name, spec, mode, layout, autostart=True, lang="zh"):
    try:
        n = render(path)
    except Exception:
        raise ValueError("无法读取 PDF，请确认文件完整且未加密")
    if not n:
        raise ValueError("PDF 为空")
    pages = select(spec, n)
    if mode == "dual" and not pp.is_file():
        raise ValueError("尚未安装复核引擎，请先选择单引擎")
    ident = secrets.token_hex(8)
    d = DATA / ident
    d.mkdir()
    os.replace(path, d / "原书.pdf")
    j = dict(
        id=ident,
        lang="en" if lang == "en" else "zh",
        name=safe(name.removesuffix(".pdf").removesuffix(".PDF")),
        total=n,
        pages=pages,
        mode=mode,
        layout=layout,
        done=[],
        checked=[],
        flags={},
        status="queued" if autostart else "paused",
        msg="",
        created=time.time(),
        out="",
        updated=False,
    )
    dump(d / "job.json", j)
    return j


def check_diff(a, b):
    def norm(t):
        out = []
        idx = []
        for k, c in enumerate(t):
            if c.isalnum():
                out.append(unicodedata.normalize("NFKC", c))
                idx.append(k)
        return out, idx + [len(t)]

    x, ix = norm(a)
    y, iy = norm(b)
    if len(x) + len(y) > 18000:
        return [{"at": 0, "a": "", "b": "超长页面，建议逐段复核"}]
    dif = []
    for kind, i, j, u, v in difflib.SequenceMatcher(
        None, x, y, autojunk=False
    ).get_opcodes():
        if kind == "equal":
            continue
        dif.append(
            dict(
                at=ix[i],
                a=a[ix[i] : ix[j - 1] + 1] if j > i else "",
                b=b[iy[u] : iy[v - 1] + 1] if v > u else "",
            )
        )
    return dif


def secondary(r, layout, w):
    rows = list(zip(r["rec_boxes"], r["rec_texts"], r["rec_scores"]))
    vertical = layout == "vertical" or (
        layout == "auto"
        and sum(len(t) for (x, y, z, l), t, _ in rows if l - y > 2 * (z - x))
        > sum(len(t) for _, t, _ in rows) * 0.48
    )
    if vertical:
        # Keep the main columns right-to-left. Group short interlinear notes with their nearest column.
        tall = [
            (x + z) / 2 for (x, y, z, h), t, c in rows if h - y > max(220, 6 * (z - x))
        ]

        def column(item):
            (x, y, z, h), t, c = item
            center = (x + z) / 2
            near = min(tall, key=lambda u: abs(center - u), default=center)
            return (
                -(near if abs(near - center) < w * 0.018 else center),
                round(y / 18),
                -center,
            )

        rows.sort(key=column)
    t = "\n".join(t for _, t, _ in rows)
    return t, vertical, [t for _, t, c in rows if c < 0.82]


def clean(s):
    s = re.sub(r"\$\^\{\((\d+)\)\}\$", r"〔\1〕", s).replace(r"\~", "～")
    s = re.sub(r"\$([0-9.]+)\s*\\mathrm\{[~ ]*([a-zA-Z]+)\}\$", r"\1 \2", s)
    return re.sub(r"[\x00-\x08\x0b-\x0c\x0e-\x1f]", "", s).strip()


def primary(page, z, sub, im):
    lines = []
    figs = []
    omitted = []
    warn = []
    for b in page["blocks"]:
        kind = b["type"]
        t = clean(str(b.get("content") or ""))
        if kind in ("header", "footer", "page_number", "page_footnote_number"):
            omitted.append(t)
            continue
        if kind in ("image", "figure", "table", "chart", "seal", "code") or b.get(
            "image_source"
        ):
            key = b.get("image_source", "")
            file = "figure%d.png" % (len(figs) + 1)
            if key and key in z.namelist():
                with Image.open(io.BytesIO(z.read(key))) as pic:
                    pic.convert("RGB").save(sub / file)
            elif b.get("bbox"):
                box = [
                    round(x * (im.width if k % 2 == 0 else im.height))
                    for k, x in enumerate(b["bbox"])
                ]
                im.crop(box).save(sub / file)
                warn.append("版面截图请核对边缘")
            if (sub / file).exists():
                figs.append(file)
                lines.append("〔Fig. %d〕" % len(figs))
            else:
                warn.append("插图未提取，请核对原页")
            for item in b.get("captions", []):
                lines.append(clean(item.get("content", "")))
            if t and kind != "table":
                lines.append(t)
            for item in b.get("footnotes", []):
                lines.append(clean(item.get("content", "")))
        elif t:
            lines.append(("# " if kind in ("title", "paragraph_title") else "") + t)
        elif kind not in ("discarded",):
            warn.append("存在未解析版块")
    if not lines:
        warn.append("本页未识别出正文，请检查是否为空页")
    return "\n\n".join(lines), figs, omitted, warn


IDLE_LIMIT = 300
HARD_LIMIT = 1200
STALL_LIMIT = 75
MAX_RETRIES = 3


def cpu_time(pid):
    try:
        return subprocess.check_output(
            ["/bin/ps", "-p", str(pid), "-o", "time="],
            timeout=2, stderr=subprocess.DEVNULL,
        ).strip() or None
    except (OSError, subprocess.SubprocessError):
        return None



class Cancelled(Exception):
    pass


def stop_process(proc):
    import signal

    if proc.poll() is not None:
        return
    if os.name == "nt":
        try:
            subprocess.run(
                ["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                creationflags=subprocess.CREATE_NO_WINDOW,
                timeout=8,
                check=True,
            )
        except (OSError, subprocess.SubprocessError):
            proc.kill()
    else:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                pass
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    proc.wait(timeout=10)


def check_cancel(d):
    if read(d / "job.json")["status"] == "cancelling":
        raise Cancelled()


def run(args, tmp, log):
    d = Path(log).parent
    check_cancel(d)
    with open(log, "ab") as f:
        proc = subprocess.Popen(
            list(map(str, args)),
            stdout=f,
            stderr=f,
            env=env,
            cwd=tmp,
            start_new_session=os.name != "nt",
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        start = active = time.monotonic()
        marker = last_cpu = None
        watch_cpu = sys.platform == "darwin" and args[0] == kit
        next_probe = cpu_changed = start
        try:
            while proc.poll() is None:
                check_cancel(d)
                now = time.monotonic()
                counts = (
                    os.fstat(f.fileno()).st_size,
                    tuple(
                        sorted(
                            (p.name, p.stat().st_size) for p in Path(tmp).glob("*.json")
                        )
                    ),
                )
                if counts != marker:
                    marker = counts
                    active = now
                if watch_cpu and now >= next_probe:
                    current = cpu_time(proc.pid)
                    if not current or current != last_cpu:
                        cpu_changed = now
                    last_cpu = current
                    next_probe = now + 10
                stalled = watch_cpu and last_cpu and now - max(active, cpu_changed) > STALL_LIMIT
                if stalled or now - active > IDLE_LIMIT or now - start > HARD_LIMIT:
                    if proc.poll() is not None:
                        break
                    reason = "CPU and output idle" if stalled else (
                        "hard limit" if now - start > HARD_LIMIT else "output idle"
                    )
                    f.write(f"\n{time.strftime('%F %T')} {Path(args[0]).name}: {reason}, elapsed {now-start:.1f}s\n".encode())
                    f.flush()
                    raise subprocess.TimeoutExpired(args, now - start)
                time.sleep(0.35)
            if proc.returncode:
                raise subprocess.CalledProcessError(proc.returncode, args)
        finally:
            stop_process(proc)


def batch(d, j, nums):
    with tempfile.TemporaryDirectory(dir=d, prefix="batch-") as temp:
        t = Path(temp)
        src = d / "原书.pdf"
        with pdf_lock:
            with pdf.PdfDocument(src) as doc:
                x = pdf.PdfDocument.new()
                x.import_pages(doc, [n - 1 for n in nums])
                x.save(t / "part.pdf")
                x.close()
        log = d / "run.log"
        run(
            [
                kit,
                "parse",
                t / "part.pdf",
                "-o",
                t / "result.zip",
                "--tier",
                "standard",
                "--ocr-mode",
                "ocr",
                "--format",
                "zip",
                "--pages",
                "all",
            ],
            t,
            log,
        )
        pics = []
        for n in nums:
            p = t / f"{n}.png"
            render(src, n, p)
            pics.append(p)
        if j["mode"] == "dual":
            run([pp, B / "secondary.py", *pics], t, log)
        with zipfile.ZipFile(t / "result.zip") as z:
            pages = json.loads(z.read("structured_content.json"))["pages"]
            if len(pages) != len(nums) or [a["page_idx"] for a in pages] != list(
                range(len(nums))
            ):
                raise ValueError("解析页码不连续，已停止以免错页")
            for n, page, pic in zip(nums, pages, pics):
                sub = t / str(n)
                sub.mkdir()
                with Image.open(pic) as im:
                    a, figs, omit, warn = primary(page, z, sub, im)
                    raw_main = "\n\n".join(
                        str(it.get("content") or "") for it in page["blocks"]
                    )
                    b = ""
                    low = []
                    vertical = False
                    diff = []
                    if j["mode"] == "dual":
                        raw = read(Path(str(pic) + ".json"))
                        dump(sub / "校对坐标.json", raw)
                        b, vertical, low = secondary(raw, j["layout"], im.width)
                        diff = check_diff(a, b)
                        if vertical:
                            warn.append("复核稿按右起竖排，双行夹注请对照原页")
                        if not b:
                            warn.append("校对引擎未找到文字")
                dump(sub / "版面.json", page)
                rec = dict(
                    num=n,
                    base=raw_main,
                    text=a,
                    other=b,
                    figs=figs,
                    omit=omit,
                    warn=warn,
                    low=low,
                    diff=diff,
                    version=0,
                )
                dump(sub / "page.json", rec)
                with lock:
                    sub.rename(d / str(n))
                    v = read(d / "job.json")
                    v["done"].append(n)
                    v["flags"][str(n)] = len(diff) + len(warn) + len(low)
                    dump(d / "job.json", v)


def edit(d, n, text, version, checked):
    with lock:
        j = read(d / "job.json")
        p = d / str(n) / "page.json"
        r = read(p)
        if r["version"] != version:
            raise ValueError("另一页面已更新此稿，请先复制改动再刷新")
        text = clean(text)
        if sorted(map(int, re.findall("〔Fig[.] ([0-9]+)〕", text))) != list(
            range(1, len(r["figs"]) + 1)
        ):
            raise ValueError("请保留每个插图编号各一次，可移动到相应段落")
        if r["text"] != text:
            dump(p.with_name(f"修订前_{version}.json"), r)
            r["text"] = text
            if j["mode"] == "dual":
                r["diff"] = check_diff(text, r["other"])
        r["version"] += 1
        dump(p, r)
        j["checked"] = sorted((set(j["checked"]) - {n}) | ({n} if checked else set()))
        j["flags"][str(n)] = len(r["diff"]) + len(r["warn"]) + len(r["low"])
        j["updated"] = True
        dump(d / "job.json", j)
        return r


def export(d, lang=None):
    with lock:
        j = read(d / "job.json")
        nums = sorted(j["done"])
        en = (lang or j.get("lang")) == "en"
        if not nums:
            raise ValueError("还没有识别完成的页面")
        if nums != j["pages"]:
            raise ValueError("整批完成后才能导出，避免漏页")
        docs = Document()
        sec = docs.sections[0]
        sec.page_width = Mm(210)
        sec.page_height = Mm(297)
        sec.left_margin = sec.right_margin = Mm(22)
        normal = docs.styles["Normal"]
        normal.font.name = "Times New Roman"
        normal.font.size = Pt(12)
        normal.element.rPr.rFonts.set(
            qn("w:eastAsia"), "宋体" if os.name == "nt" else "Songti SC"
        )
        normal.paragraph_format.line_spacing = 1.45
        name = j["name"]
        docs.add_heading(name, 0)
        stem = ("Book_" if en else "书稿_") + name
        with tempfile.TemporaryDirectory(dir=d, prefix="make-") as tmp:
            t = Path(tmp)
            (t / "figures").mkdir()
            texts = []
            marks = ["# " + name]
            checks = []
            for n in nums:
                r = read(d / str(n) / "page.json")
                title = ("PDF page %d" if en else "PDF 第 %d 页") % n
                docs.add_heading(title, 1)
                texts.append("【" + title + "】\n" + r["text"].replace("# ", ""))
                marks.append("## " + title)
                checks.append(
                    {
                        "页": n,
                        "已核": n in j["checked"],
                        "差异": r["diff"],
                        "提示": r["warn"],
                        "低置信文本": r["low"],
                        "已排除页眉页脚": r["omit"],
                    }
                )
                for part in re.split(r"(〔Fig[.] [0-9]+〕)|\n\n+", r["text"]):
                    if not part or not part.strip():
                        continue
                    part = part.strip()
                    m = re.fullmatch("〔Fig[.] ([0-9]+)〕", part)
                    if m:
                        pic = d / str(n) / r["figs"][int(m[1]) - 1]
                        rel = "figures/P%04d_%s" % (n, pic.name)
                        shutil.copyfile(pic, t / rel)
                        with Image.open(pic) as im:
                            width = min(148, 175 * im.width / im.height)
                        docs.add_picture(str(pic), width=Mm(width))
                        p = docs.paragraphs[-1]
                        p.alignment = 1
                        p.paragraph_format.keep_with_next = True
                        marks.append("![" + part + "](" + rel + ")")
                    else:
                        marks.append(part)
                        if part.startswith("# "):
                            docs.add_heading(part[2:], 2)
                        else:
                            p = docs.add_paragraph(part)
                            if re.match(r"^图\s*\d", part):
                                p.alignment = 1
            docs.save(t / (stem + ".docx"))
            (t / (stem + ".txt")).write_text("\n\n".join(texts), encoding="utf-8-sig")
            (t / (stem + ".md")).write_text("\n\n".join(marks), encoding="utf8")
            if en:
                checks = [
                    dict(
                        zip(
                            [
                                "page",
                                "reviewed",
                                "differences",
                                "warnings",
                                "low_confidence",
                                "removed",
                            ],
                            row.values(),
                        )
                    )
                    for row in checks
                ]
            dump(t / ("review.json" if en else "校对清单.json"), checks)
            with zipfile.ZipFile(t / "bundle.zip", "w", 8) as z:
                for p in t.rglob("*"):
                    if p.is_file() and p.name != "bundle.zip":
                        z.write(p, p.relative_to(t))
            out = d / (
                "export_" + time.strftime("%Y%m%d_%H%M%S") + "_" + secrets.token_hex(2)
            )
            t.rename(out)
        j["out"] = out.name
        j["updated"] = False
        dump(d / "job.json", j)


LOG_NAME = "run.log"


def jobs():
    items = []
    with lock:
        for p in DATA.glob("*/job.json"):
            try:
                j = read(p)
                if (
                    j.get("id") == p.parent.name
                    and re.fullmatch("[0-9a-f]{16}", j["id"])
                    and not p.parent.is_symlink()
                ):
                    items.append(j)
            except (OSError, ValueError, AttributeError):
                continue
    return sorted(items, key=lambda j: j.get("created", 0))


def control(d, action):
    with lock:
        p = d / "job.json"
        j = read(p)
        status = j["status"]
        if action == "/delete":
            if status not in ("done", "cancelled", "paused", "error"):
                return {"busy": True}
            trash = DATA / "已删除任务"
            trash.mkdir(exist_ok=True)
            if trash.is_symlink() or d.is_symlink():
                raise ValueError("Invalid folder")
            d.rename(trash / d.name)
            return {"deleted": True}
        if status in ("running", "pausing", "queued", "paused", "error"):
            j.update(
                status="cancelling"
                if status in ("running", "pausing")
                else "cancelled",
                msg="",
            )
            dump(p, j)
        return j


def process_job(d):
    p = d / "job.json"
    retry = 0
    while True:
        with lock:
            j = read(p)
            check_cancel(d)
            completed = set(j["done"])
            todo = [n for n in j["pages"] if n not in completed]
            if not todo:
                export(d)
                j = read(p)
                j.update(status="done", msg="")
                dump(p, j)
                return
            if j["status"] == "pausing":
                j.update(status="paused", msg="")
                dump(p, j)
                return
            nums = todo[: 1 if retry else 4]
            j["msg"] = (
                f"超时自动重试 {retry}/{MAX_RETRIES}，PDF 页 " if retry else "正在处理 PDF 页 "
            ) + ", ".join(map(str, nums))
            dump(p, j)
        try:
            batch(d, j, nums)
            retry = 0
        except subprocess.TimeoutExpired:
            if retry >= MAX_RETRIES:
                raise
            retry += 1
            with open(d / LOG_NAME, "a", encoding="utf8") as f:
                print("OCR timeout. Retrying one page:", nums[0], retry, "of", MAX_RETRIES, file=f)


def run_next():
    import traceback

    with lock:
        j = next((j for j in jobs() if j["status"] == "queued"), None)
        if not j:
            return False
        d = DATA / j["id"]
        p = d / "job.json"
        j.update(status="running", msg="")
        dump(p, j)
    try:
        process_job(d)
    except Exception as exc:
        with lock:
            if not p.is_file():
                return True
            j = read(p)
            if j["status"] == "cancelling" or isinstance(exc, Cancelled):
                j.update(status="cancelled", msg="")
            else:
                msg = (
                    "识别超时，自动重试仍未完成。请点继续。"
                    if isinstance(exc, subprocess.TimeoutExpired)
                    else "处理未完成，请检查模型、文件和空间，再点继续。详见任务目录运行日志。"
                )
                j.update(status="error", msg=msg)
                try:
                    with open(d / LOG_NAME, "a", encoding="utf8") as f:
                        traceback.print_exc(file=f)
                except OSError:
                    pass
            dump(p, j)
    return True


def worker():
    while True:
        try:
            if run_next():
                continue
        except Exception:
            import traceback

            traceback.print_exc()
        time.sleep(0.5)


def recover():
    for j in jobs():
        d = DATA / j["id"]
        if j["status"] in ("running", "pausing", "cancelling", "queued", "error"):
            try:
                j["done"] = [
                    n for n in j["pages"] if (d / str(n) / "page.json").exists()
                ]
                for n in j["done"]:
                    if str(n) not in j["flags"]:
                        r = read(d / str(n) / "page.json")
                        j["flags"][str(n)] = (
                            len(r["diff"]) + len(r["warn"]) + len(r["low"])
                        )
                if j["status"] == "cancelling":
                    j.update(status="cancelled", msg="")
                elif j["status"] in ("running", "pausing"):
                    j.update(status="paused", msg="中断后已保留完整页，点继续接着做")
                dump(d / "job.json", j)
            except (OSError, ValueError, KeyError):
                continue
