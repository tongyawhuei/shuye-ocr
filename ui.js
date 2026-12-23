const lang = localStorage.getItem("shuye.language") === "zh" ? "zh" : "en";
const tr = (zh, en) => (lang === "en" ? en : zh);
const labels = {取消任务:"Cancel job",删除任务:"Delete job",
  "书页研读 · 本地电子书识别与整理": "Shuye OCR · Local book digitization",
  书页研读: "Shuye OCR",
  本地电子书识别与整理: "Local book digitization",
  正在连接本机: "Connecting",
  "书库文件夹 ↗": "Library folder ↗",
  使用说明: "Help",
  "＋　导入扫描书": "＋ Import PDFs",
  我的书库: "My library",
  "卷 一　　书 稿 整 理": "CHAPTER ONE · DIGITIZATION",
  "把扫描书，读成可编辑的文字。": "Turn scans into editable books.",
  "整本或选页识别，保留插图和页码。原件只读，校对与导出都在本机完成。":
    "Read selected pages or a whole book. Keep figures and page references, proofread locally and leave the original untouched.",
  "拖入 PDF，或点此选书": "Drop PDFs here or choose files",
  "可多选文件，按加入顺序逐本处理": "Books are processed in the order added",
  "01　版面识别": "01   Read the layout",
  "按页取字，分离页眉和插图": "Separate text, headers and figures.",
  "02　双引擎校对": "02   Compare readings",
  "对照原页，逐处查看文字差异": "Check differences against the scan.",
  "03　整理成书": "03   Export your book",
  "输出 Word、纯文本和 Markdown": "Create Word, text and Markdown files.",
  暂停: "Pause",
  "打开目录 ↗": "Open folder ↗",
  导出书稿: "Export",
  "‹ 上一页": "‹ Previous",
  "下一页 ›": "Next ›",
  下一待核页: "Next unreviewed",
  原书扫描: "Original scan",
  适宽: "Fit width",
  "整理稿 · 可编辑": "Editable draft",
  主识别原稿: "Primary reading",
  复核引擎原稿: "Second reading",
  已分离页眉与页脚: "Headers and footers",
  复制本页: "Copy page",
  本页正在等待识别: "Waiting for OCR",
  已核对本页: "Reviewed",
  保存修改: "Save changes",
  新建识别任务: "Import scanned books",
  识别范围: "Pages",
  "不填即整本，按 PDF 页序计数": "Leave blank for the whole PDF",
  识别方式: "OCR mode",
  "双引擎复核　MinerU ＋ PaddleOCR": "Compare · MinerU + PaddleOCR",
  "单引擎快读　MinerU": "Quick read · MinerU",
  复核稿排版: "Second reading layout",
  按页判断横排或竖排: "Detect layout per page",
  "竖排，右栏先读（含夹注）": "Vertical · right column first",
  "横排，沿用复核引擎原序": "Horizontal · preserve engine order",
  "先试 3–5 页再跑全书。每四页存一次进度，任务完成后自动导出。将保留一份原书副本。":
    "Try 3–5 pages first. Shuye keeps a copy of the original, checkpoints batches of up to four pages and exports a draft on completion.",
  取消: "Cancel",
  开始识别: "Start OCR",
  "先选少量有代表性的页码。多本同时加入时，页码范围应用于每本书。范围留空即整本，页码均从 1 开始。每本上限 5 GB。":
    "Start with a few typical pages. Page numbers start at 1 and follow the PDF. The same range applies to all selected books. Leave it blank for every page. Maximum 5 GB per book.",
  "主引擎处理段落、页码与插图。复核引擎独立识别，差异列表仅比较字母、汉字和数字，未覆盖标点。点差异可定位到整理稿，结合原图手动修改。两套都读错时也可能没有提示。夹注、剂量、药名及跨页断句请另核。":
    "MinerU reads paragraphs and figures. PaddleOCR reads the page independently. Click a difference to locate it in the draft. Comparison ignores punctuation and cannot catch shared mistakes. Check names, doses, annotations and page breaks yourself.",
  "插图标记可随文字移动，请保留每个编号一次。文字修改后先保存，再导出新版。Word 内嵌原图，Markdown 请和插图目录一起使用。自动导出的第一版未经人工校勘。":
    "Keep each figure marker exactly once. Move it with the relevant paragraph. Save changes before exporting again. Word embeds figures. Keep Markdown next to the figures folder. The first export is an unreviewed draft.",
  "运行中可关闭网页，电脑和本地服务须保持运行。暂停在当前批次完成后生效。服务重开后，点“继续”从未完成的页接着处理。每次导出保留旧版。取消会保留已完成页，可点继续。删除会将任务和导出稿移入书库的“已删除任务”文件夹。":
    "Keep the computer awake and the server running. You may close the browser. Pause takes effect after the current batch. After restarting, select Resume. Earlier exports remain available. Cancel keeps completed pages for Resume. Delete moves the job and exports into 已删除任务 in the library.",
  知道了: "Got it",
  按书名查找: "Search by title",
  页码: "Page",
  原书扫描页: "Scanned page",
  文字版本: "Reading",
  本页文字: "Page text",
  "例如 1-8,12,16-20": "e.g. 1-8,12,16-20",
};
const notices = {
  "超时后自动重试 PDF 页 ":"Timeout. Retrying PDF page ",
  "识别超时，自动重试仍未完成。请点继续。":"Retry timed out. Select Resume to try again.",
  "处理未完成，请检查模型、文件和空间，再点继续。详见任务目录运行日志。":"Check models, files, disk space and run.log before resuming.",
  请先选择一本书: "Choose a book first",
  仅接受本机页面: "Local requests only",
  暂无导出: "No exports yet",
  超出范围: "Out of range",
  "本地服务已重开，请先复制未保存文字再刷新":
    "Server restarted. Copy unsaved edits before refreshing.",
  "请检查剩余空间，单本上限 5 GB": "Check free space and the 5 GB file limit.",
  传输中断: "Transfer interrupted",
  "请选择 PDF": "Choose a PDF",
  单页太长: "Page too long",
  此页尚未完成: "Page still processing",
  等待选定的全部页面完成: "Wait for all pages to finish",
  "任务状态已变化，请刷新": "Job changed. Refresh the page.",
  "操作失败，请检查本地权限、空间和文件。":
    "Check permissions, disk space and files. ",
  "页码请写成 1-5,9": "Use a page range like 1-5,9",
  "无法读取 PDF，请确认文件完整且未加密":
    "Check that the PDF is complete and unlocked",
  "PDF 为空": "Empty PDF",
  "尚未安装复核引擎，请先选择单引擎":
    "Second engine unavailable. Select Quick read.",
  版面截图请核对边缘: "Check the edges of the page crop",
  "插图未提取，请核对原页": "Figure missing. Check the scan.",
  存在未解析版块: "Unparsed region",
  "本页未识别出正文，请检查是否为空页":
    "No body text found. Check for a blank page.",
  "复核稿按右起竖排，双行夹注请对照原页":
    "Right-to-left columns. Check annotations against the scan.",
  校对引擎未找到文字: "No text in second reading",
  "另一页面已更新此稿，请先复制改动再刷新":
    "This page changed elsewhere. Copy your edits before refreshing.",
  "请保留每个插图编号各一次，可移动到相应段落":
    "Keep each figure marker exactly once",
  "正在处理 PDF 页 ": "Reading PDF pages ",
  "处理未完成，请检查模型、文件和空间，再点继续。详见任务目录 run.log。":
    "Check models, files, disk space and run.log, then resume.",
  "中断后已保留完整页，点继续接着做":
    "Completed pages retained. Select Resume.",
  还没有识别完成的页面: "No pages ready",
  "整批完成后才能导出，避免漏页": "Wait for all pages to finish",
};
function message(s) {
  if (!s || lang === "zh") return s;
  for (const [key, value] of Object.entries(notices))
    if (s.startsWith(key)) return value + s.slice(key.length);
  return s.replace(/页码范围应在 1 到 (\d+) 之间/, "Valid pages: 1–$1");
}
if (lang === "en") {
  document.documentElement.lang = "en";
  const walker = document.createTreeWalker(
    document.documentElement,
    NodeFilter.SHOW_TEXT,
  );
  while (walker.nextNode()) {
    const n = walker.currentNode,
      k = n.data.trim();
    if (Object.hasOwn(labels, k)) n.data = n.data.replace(k, labels[k]);
  }
  for (const attr of ["aria-label", "alt", "placeholder"])
    for (const e of document.querySelectorAll("[" + attr + "]")) {
      const k = e.getAttribute(attr);
      if (labels[k]) e.setAttribute(attr, labels[k]);
    }
}
document.getElementById("language").textContent = tr("English", "简体中文");
document.getElementById("language").onclick = () => {
  if (!guard()) return;
  dirty = false;
  localStorage.setItem("shuye.language", tr("en", "zh"));
  location.reload();
};
const $ = (id) => document.getElementById(id),
  key = document.querySelector("meta[name=session]").content;
let jobs = [],
  id = "",
  num = 0,
  rec = null,
  files = [],
  dirty = false,
  seq = 0,
  zoom = 1,
  timer,
  reloading = false,
  editing = false;
const statusText={
  cancelled:tr("已取消","Cancelled"), cancelling:tr("正在取消","Cancelling"),
  queued: tr("排队中", "Queued"),
  running: tr("识别中", "Reading"),
  paused: tr("已暂停", "Paused"),
  pausing: tr("本批结束后暂停", "Pausing after this batch"),
  done: tr("已完成", "Complete"),
  error: tr("处理异常", "Error"),
};
function toast(t) {
  $("toast").textContent = t;
  $("toast").hidden = false;
  clearTimeout(timer);
  timer = setTimeout(() => ($("toast").hidden = true), 4800);
}
window.addEventListener("unhandledrejection", (e) => toast(e.reason.message));
async function api(a, v = {}, file = null) {
  const r = await fetch("/" + a, {
    method: "POST",
    headers: { "X-Shuye": key },
    body: file || JSON.stringify(v),
  });
  const res = await r.json();
  if (!r.ok) throw Error(message(res.error) || tr("请重试", "Try again"));
  return res;
}
function el(t, s) {
  let k = document.createElement(t);
  k.textContent = s;
  return k;
}
function current() {
  return jobs.find((j) => j.id === id);
}
function guard() {
  return (
    !editing &&
    (!dirty ||
      confirm(tr("有尚未保存的修改，确定放弃？", "Discard unsaved changes?")))
  );
}
function changed(v) {
  dirty = v;
  $("dirty").textContent = v ? tr("未保存", "Unsaved") : "";
  $("save").disabled = !v || editing;
}
window.onbeforeunload = (e) => {
  if (dirty) {
    e.preventDefault();
    e.returnValue = "";
  }
};
function list() {
  let fl = jobs.filter((j) =>
    j.name.toLowerCase().includes($("search").value.toLowerCase()),
  );
  $("list").replaceChildren();
  $("count").textContent = jobs.length + tr(" 本", " total");
  if (!fl.length)
    $("list").append(
      el(
        "p",
        jobs.length
          ? tr("没有匹配的书名", "No matching titles")
          : tr(
              "导入第一本书后，可在这里查看进度和历史任务。",
              "Import a PDF to track progress and revisit drafts here.",
            ),
      ),
    );
  for (const j of fl) {
    let b = el("button", j.name);
    b.className = "book" + (j.id === id ? " on" : "");
    b.append(
      el(
        "small",
        statusText[j.status] +
          "　" +
          j.done.length +
          "/" +
          j.pages.length +
          tr(" 页", " pages"),
      ),
    );
    b.onclick = () => openJob(j.id);
    $("list").append(b);
  }
}
$("search").oninput = list;
async function refresh() {
  if (reloading) return;
  reloading = true;
  try {
    let r = await api("list");
    $("quit").hidden=!r.desktop;
    jobs = r.jobs;
    $("health").textContent = r.dual
      ? tr("双引擎就绪　·　本机运行", "Two engines · Local")
      : tr("单引擎　·　本机运行", "Single engine · Local");
    $("mode").options[0].disabled = !r.dual;
    if (!r.dual) $("mode").value = "single";
    if (!id && jobs.length) {
      openJob(jobs[0].id);
      return;
    }
    list();
    if (current()) {
      state();
      if (!rec && current().done.includes(num)) load();
    }
  } finally {
    reloading = false;
  }
}
function openJob(k) {
  if (!guard()) return;
  id = k;
  const j = current();
  num = j.done[0] || j.pages[0];
  $("start").hidden = true;
  $("desk").hidden = false;
  list();
  $("pages").replaceChildren(...j.pages.map((n) => new Option("PDF " + n, n)));
  state();
  load();
}
function state() {
  const j = current();
  $("title").textContent = j.name;
  $("progress").value = j.done.length / j.pages.length;
  $("state").textContent = [
    j.mode === "dual" ? tr("双引擎", "Dual OCR") : tr("主引擎", "Primary OCR"),
    statusText[j.status],
    j.done.length + " / " + j.pages.length + tr(" 页", " pages"),
    message(j.msg),
  ]
    .filter(Boolean)
    .join("　");
  $("cancelJob").hidden=!["running","pausing","queued","paused","error"].includes(j.status);
  $("deleteJob").hidden=!["cancelled","done","error","paused"].includes(j.status);
  $("pause").hidden=["done","cancelling"].includes(j.status);
  $("pause").disabled = j.status === "pausing";
  $("pause").textContent = ["queued", "running", "pausing"].includes(j.status)
    ? tr("暂停", "Pause")
    : tr("继续", "Resume");
  $("folder").textContent = j.out
    ? tr("打开导出目录 ↗", "Open exports ↗")
    : tr("任务目录 ↗", "Job folder ↗");
  $("export").disabled = j.status !== "done";
  $("export").textContent = j.updated
    ? tr("导出修订稿", "Export revision")
    : tr("重新导出", "Export again");
  const box = $("exports");
  box.replaceChildren();
  if (j.out) {
    box.append(
      el(
        "span",
        j.updated
          ? tr("旧版下载（不含新修订）　", "Previous export (edits pending) ")
          : tr("最近导出　", "Latest export "),
      ),
    );
    for (const [f, s] of [
      ["docx", "Word"],
      ["txt", "TXT"],
      ["md", "Markdown"],
      ["zip", tr("全套含插图 ↓", "All files + figures ↓")],
    ]) {
      let a = el("a", s);
      a.href = "/download?id=" + id + "&format=" + f;
      box.append(a);
    }
  }
  $("nums").textContent =
    tr("已核 ", "Reviewed ") +
    j.checked.length +
    " / " +
    j.pages.length +
    tr(" 页", " pages");
  const done = new Set(j.done),
    checked = new Set(j.checked);
  for (let op of $("pages").options) {
    let n = +op.value;
    const t =
      "PDF " +
      n +
      (checked.has(n)
        ? "　✓"
        : done.has(n)
          ? "　" + (j.flags[n] || 0) + tr(" 提示", " flags")
          : tr("　等待", " pending"));
    if (op.text !== t) op.text = t;
  }
  $("pages").value = num;
  $("prev").disabled = num === j.pages[0];
  $("next").disabled = num === j.pages.at(-1);
}
async function load() {
  const stamp = ++seq;
  changed(false);
  rec = null;
  $("editor").hidden = true;
  $("pending").hidden = false;
  $("copy").disabled = true;
  $("tab").value = "text";
  $("tab").options[2].disabled = current().mode !== "dual";
  $("scan").src = "/image?id=" + id + "&page=" + num;
  $("view").scrollTo(0, 0);
  scale(1);
  if (!current().done.includes(num)) return;
  const row = await api("page", { id, page: num });
  if (stamp !== seq) return;
  rec = row;
  show();
}
function show() {
  $("copy").disabled = false;
  $("editor").hidden = false;
  $("pending").hidden = true;
  $("checked").checked = current().checked.includes(num);
  $("warnings").textContent =
    rec.warn.map(message).join("\n") +
    (rec.low.length
      ? tr("\n低置信文字　", "\nLow confidence  ") +
        rec.low.join(tr("、", ", ")).slice(0, 250)
      : "");
  $("diff").replaceChildren();
  if (current().mode === "dual") {
    $("diff").append(
      el(
        "b",
        tr("字词差异 ", "Differences: ") +
          rec.diff.length +
          tr(" 处　·　整理稿 / 复核稿", " · Draft / Second reading"),
      ),
      el("br", ""),
    );
    for (let x of rec.diff) {
      let short = (s) => (s || "∅").slice(0, 14) + (s.length > 14 ? "…" : "");
      let b = el("button", short(x.a) + " / " + short(x.b));
      b.title = (x.a || tr("空", "empty")) + " / " + (x.b || tr("空", "empty"));
      b.onclick = () => {
        if (dirty)
          return toast(
            tr(
              "请先保存修改，刷新差异位置",
              "Save your edits to refresh the differences.",
            ),
          );
        $("tab").value = "text";
        viewText();
        let t = $("txt");
        t.focus();
        t.setSelectionRange(x.at, x.at + x.a.length);
        let mirror = t.cloneNode();
        mirror.removeAttribute("id");
        mirror.style.cssText =
          "position:absolute;left:-10000px;top:0;height:1px;width:" +
          t.offsetWidth +
          "px";
        document.body.appendChild(mirror);
        mirror.value = t.value.slice(0, x.at);
        t.scrollTop = Math.max(0, mirror.scrollHeight - t.clientHeight / 2);
        mirror.remove();
      };
      $("diff").append(b);
    }
  }
  $("figs").replaceChildren();
  rec.figs.forEach((f, i) => {
    let im = el("img", "");
    im.src = "/figure?id=" + id + "&page=" + num + "&idx=" + i;
    im.alt = tr("插图", "Figure ") + (i + 1);
    $("figs").append(el("b", tr("插图 ", "Figure ") + (i + 1)), im);
  });
  viewText();
  $("editor").scrollTop = 0;
}
function viewText() {
  if (!rec) return;
  let v = $("tab").value,
    t = $("txt");
  t.readOnly = v !== "text";
  t.value = v === "omit" ? rec.omit.join("\n") : rec[v];
  t.scrollTop = 0;
}
$("tab").onchange = viewText;
$("txt").oninput = () => {
  rec.text = $("txt").value;
  $("checked").checked = false;
  changed(true);
};
$("checked").onchange = () => changed(true);
$("save").onclick = async () => {
  if (!rec || editing) return;
  editing = true;
  $("txt").disabled = $("checked").disabled = $("save").disabled = true;
  try {
    let checked = $("checked").checked;
    rec = await api("edit", {
      id,
      page: num,
      text: rec.text,
      version: rec.version,
      checked,
    });
    changed(false);
    current().checked = current().checked.filter((n) => n !== num);
    if (checked) current().checked.push(num);
    show();
    await refresh();
    toast(
      tr(
        "校改已保存，请重新导出修订稿",
        "Edits saved. Export again to include your changes.",
      ),
    );
  } finally {
    editing = false;
    $("txt").disabled = $("checked").disabled = false;
    changed(dirty);
  }
};
$("copy").onclick = async () => {
  await navigator.clipboard.writeText($("txt").value);
  toast(tr("本页已复制", "Page copied"));
};
function go(n) {
  if (!n || !guard()) {
    $("pages").value = num;
    return;
  }
  num = n;
  state();
  load();
}
$("pages").onchange = (e) => go(+e.target.value);
$("prev").onclick = () => go(current().pages[current().pages.indexOf(num) - 1]);
$("next").onclick = () => go(current().pages[current().pages.indexOf(num) + 1]);
$("review").onclick = () => {
  const j = current(),
    ns = j.done.filter((n) => !j.checked.includes(n) && n !== num);
  if (!ns.length)
    return toast(
      tr("没有其他已完成的待核页", "No other processed pages to review"),
    );
  go(ns.find((n) => n > num) || ns[0]);
};
function scale(z) {
  zoom = Math.min(4, Math.max(0.5, z));
  $("scan").style.width = zoom * 100 + "%";
}
$("more").onclick = () => scale(zoom + 0.25);
$("less").onclick = () => scale(zoom - 0.25);
$("fit").onclick = () => scale(1);
$("lib").onclick = () => api("library");
$("folder").onclick = () => api("folder", { id });
async function jobAction(action){
  const target=current();
  if(!target || editing) return;
  const del=action==="delete";
  if(del && dirty) return toast(tr("请先保存当前修改","Save edits first."));
  const promptText=del?tr("把此任务、书库副本和导出稿移到书库的「已删除任务」？原始文件不受影响。","Move this job, its library copy and exports to 已删除任务? The original file stays in place."):tr("取消识别？已完成的页面会保留，稍后可以继续。","Cancel recognition? Completed pages are kept for Resume.");
  if(!confirm(target.name+"\n"+promptText))return;
  const result=await api(action,{id:target.id});
  if(result.busy)toast(tr("请先取消并等待任务停止","Cancel and wait for the job to stop first."));
  if(result.deleted && id===target.id){
    id="";seq++;rec=null;changed(false);
    $("desk").hidden=true;$("start").hidden=false;
    toast(tr("已移至书库的「已删除任务」","Moved to 已删除任务 in the library."));
  }
  while(reloading)await new Promise(resolve=>setTimeout(resolve,60));
  await refresh();
}
$("cancelJob").onclick=()=>jobAction("cancel");
$("deleteJob").onclick=()=>jobAction("delete");
$("pause").onclick = async () => {
  await api(
    ["paused", "error","cancelled"].includes(current().status) ? "resume" : "pause",
    { id },
  );
  await refresh();
};
$("export").onclick = async () => {
  if (dirty) return toast(tr("请先保存当前修改", "Save your changes first"));
  $("export").disabled = true;
  try {
    await api("export", { id, lang });
    toast(
      tr(
        "新版已导出，旧版保留",
        "New export ready. Earlier versions are retained.",
      ),
    );
  } finally {
    await refresh();
  }
};
$("help").onclick = () => $("manual").showModal();
$("close").onclick = () => $("manual").close();
$("new").onclick = $("drop").onclick = () => {
  if (guard()) $("file").click();
};
$("drop").onkeydown = (e) => {
  if (e.key === "Enter") $("drop").click();
};
function choose(arr) {
  files = [...arr].filter((f) => f.name.toLowerCase().endsWith(".pdf"));
  if (!files.length) return toast(tr("请选 PDF 文件", "Choose a PDF file"));
  $("files").textContent = files.map((f) => f.name).join(tr("、", ", "));
  $("range").value = "";
  $("dialog").showModal();
}
$("file").onchange = (e) => {
  choose(e.target.files);
  e.target.value = "";
};
window.ondragover = (e) => {
  e.preventDefault();
  $("drop").classList.add("over");
};
window.ondragleave = () => $("drop").classList.remove("over");
window.ondrop = (e) => {
  e.preventDefault();
  $("drop").classList.remove("over");
  if (!$("dialog").open && guard()) choose(e.dataTransfer.files);
};
$("cancel").onclick = () => $("dialog").close();
$("mode").onchange = () =>
  ($("layout").disabled = $("mode").value === "single");
$("options").onsubmit = async (e) => {
  e.preventDefault();
  let added = [],
    errors = [];
  $("submit").disabled = $("cancel").disabled = true;
  $("dialog").oncancel = (e) => e.preventDefault();
  try {
    for (const f of files) {
      $("submit").textContent = tr("正在加入 ", "Adding ") + f.name;
      try {
        let q = new URLSearchParams({
          lang,
          name: f.name,
          pages: $("range").value,
          layout: $("layout").value,
          mode: $("mode").value,
        });
        added.push((await api("upload?" + q, {}, f)).id);
      } catch (e) {
        errors.push(f.name + "　" + e.message);
      }
    }
    $("dialog").close();
    if (errors.length) alert(errors.join("\n"));
    if (added.length) {
      $("search").value = "";
      while (reloading) await new Promise((r) => setTimeout(r, 80));
      await refresh();
      openJob(added[0]);
    }
  } finally {
    $("submit").textContent = tr("开始识别", "Start OCR");
    $("submit").disabled = $("cancel").disabled = false;
    $("dialog").oncancel = null;
  }
};
refresh();
setInterval(() => {
  if (!document.hidden && !editing)
    refresh().catch(() => {
      $("health").textContent = tr(
        "连接中断，请重新打开",
        "Disconnected. Restart Shuye.",
      );
    });
}, 3500);

$("quit").textContent=tr("退出","Quit");
$("quit").onclick=async()=>{
 if(!guard()||!confirm(tr("退出本机服务？请先保存其他标签页的修改。","Stop Shuye? Save changes in other tabs first.")))return;
 if((await api("quit")).busy)return toast(tr("请先暂停任务并等待本批结束","Pause jobs and wait for the current batch to finish."));
 dirty=false;
 document.body.textContent=tr("服务已退出，可以关闭本页。","Shuye is closed. You can close this tab.");
};
