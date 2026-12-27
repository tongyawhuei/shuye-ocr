# Shuye OCR

**Turn scanned books into editable, illustrated documents on your own computer.**

**[Download Windows x64 (.exe)](https://github.com/tongyawhuei/shuye-ocr/releases/download/v1.1.3/Shuye-OCR-1.1.3-Windows-x64.exe)　·　[Download Mac Apple silicon (.dmg)](https://github.com/tongyawhuei/shuye-ocr/releases/download/v1.1.3/Shuye-OCR-1.1.3-Mac-arm64.dmg)**

[English guide](#getting-started) · [简体中文说明](#中文说明) · [Release notes](https://github.com/tongyawhuei/shuye-ocr/releases/latest)

Shuye puts a scanned page beside an editable draft. MinerU reconstructs the page layout, while optional PaddleOCR supplies an independent reading. Click a difference to jump to the text, check the scan, and save a correction. Recognition runs locally without an API key or per-page cloud charges.

## Getting started

**Choose the installer for your computer under [Releases → Assets](https://github.com/tongyawhuei/shuye-ocr/releases/latest). No separate Python installation or terminal window is needed.** The two source code archives are for developers.

- **Windows x64** — Open the EXE. It installs for the current user and launches automatically. Use the desktop shortcut next time.
- **Mac with Apple silicon (macOS 14+)** — Open the DMG, drag Shuye OCR into Applications, then launch it from there. Intel Macs are not supported by this installer.

The first launch opens a progress page in your browser. Stay online while several GB of OCR components and models download. If setup stops, check your network and free space, then choose Retry. The app opens your library automatically. Use **Quit** to stop the local service. Closing a tab leaves it running.

These builds have no verified publisher signature or Apple notarization. Your OS may block them. Do not disable security protections. Desktop data lives under `%LOCALAPPDATA%\Shuye OCR\library` or `~/Library/Application Support/Shuye OCR/library`. The desktop app uses a separate library from the source edition. To migrate, quit both versions and copy a backup of the old library into an empty desktop library. Keep the originals until you verify your books.

Mac testing covered dual OCR, document export and restart. Windows v1.1.2 fixes Chinese setup logs on non-Chinese systems and disables incompatible oneDNN acceleration in the second reader. Release tests use two synthetic horizontal Chinese scans to check single and dual OCR, page order and TXT, Markdown and Word exports. Historical typefaces and vertical annotations need separate review.

<details>
<summary>Developers only — run from source</summary>

[Download source code](https://github.com/tongyawhuei/shuye-ocr/archive/refs/heads/main.zip)

1. Install **64-bit Python 3.12** from [python.org](https://www.python.org/downloads/). On Windows, include the Python launcher. Extract the ZIP into a writable local folder outside any cloud sync directory.
2. Run **Install** once with internet access. It creates two Python environments and downloads the OCR models separately. Allow several GB of free space plus room for your books. Keep the folder in place after installation.
3. Run **Start** and leave the terminal open. The browser should open at [127.0.0.1:18766](http://127.0.0.1:18766/). Opening index.html alone will not start OCR.

| Platform | Install once | Start each session | Test status |
| --- | --- | --- | --- |
| macOS | Install-Mac.command | Start-Mac.command | Local OCR and browser tested on Apple silicon |
| Windows | Install-Windows.bat | Start-Windows.bat | Launchers included, not yet tested on Windows |

Alternatively, in the extracted directory run `python3.12 setup_local.py` then `python3.12 start.py` on macOS. On Windows use `py -3.12 setup_local.py` then `py -3.12 start.py`. If installation fails, check the Python version, network, disk space and package compatibility before retrying. The ZIP contains source code, not a standalone executable.

Run `.reader/bin/python test_shuye.py` on macOS or `.reader\Scripts\python.exe test_shuye.py` on Windows to test exports without a book.

</details>

## From PDF to book

- **Import PDFs** accepts multiple unlocked PDFs up to 5 GB each. Try a few representative pages first, such as `1-3,8`. Counting starts at the first PDF page. A blank range processes the whole book.
- **Cancel job** stops active OCR and keeps completed pages. **Resume** skips them. **Delete job** moves a stopped job and exports to `library/已删除任务/`. To restore, stop the service and move the job folder back into the library.
- After five minutes without log or review output, or twenty minutes per engine call, Shuye retries the first unfinished page once. A second timeout leaves the job resumable and releases the queue.
- **Compare** reads each page twice. **Quick read** uses MinerU only. For traditional vertical text, try rightmost column first for the second reading. Batches contain up to four pages. Pause takes effect after the current batch.
- **Review** against the scan. Both engines can make the same mistake. Differences ignore punctuation. Check captions, small annotations, numbers, names and reading order manually. The language button changes the interface and export headings, not the source text.
- **Save changes**, then export again. Keep each figure marker such as `〔Fig. 1〕` exactly once. Word embeds recovered images. Keep Markdown with its figures folder. TXT retains text and markers. The bundle includes a JSON review list. Automatic exports are unreviewed drafts.

## Data and licensing

Shuye stores a PDF copy, page data, logs and versioned exports under `library/`. Back up this folder before moving or updating. After a restart, select **Resume** for unfinished work. Use trusted PDFs on a private computer. The server binds to loopback and does not provide account isolation or file encryption. Do not publish your library or logs.

The [MIT license](LICENSE) covers Shuye's original code. [MinerU](https://github.com/opendatalab/MinerU), [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR), their models and other dependencies are installed separately under their own terms. Check upstream terms before redistribution.

---

## 中文说明

**书页研读可以在自己的电脑上把扫描书整理成可编辑、带插图的文档。**

**[下载 Windows x64 安装包](https://github.com/tongyawhuei/shuye-ocr/releases/download/v1.1.3/Shuye-OCR-1.1.3-Windows-x64.exe)　·　[下载苹果芯片 Mac 安装包](https://github.com/tongyawhuei/shuye-ocr/releases/download/v1.1.3/Shuye-OCR-1.1.3-Mac-arm64.dmg)**

[版本说明](https://github.com/tongyawhuei/shuye-ocr/releases/latest) · [返回英文说明](#shuye-ocr)

左边看原书，右边改文字。MinerU 负责识别文字和版面，PaddleOCR 可以独立复读。点击差异即可定位到整理稿，对照原页修改。识别在本机运行，无需 API 密钥，也没有按页收取的云端识别费。

### 安装和启动

**在[最新版本的 Assets 下载区](https://github.com/tongyawhuei/shuye-ocr/releases/latest)选择对应的安装包，无需另装 Python，也不用打开或保留终端窗口。** 普通用户请跳过两个 Source code 源码压缩包。

- **Windows x64** 打开 EXE，安装后会自动启动，以后双击桌面图标。
- **苹果芯片 Mac（macOS 14 及以上）** 打开 DMG，把书页研读拖入「应用程序」，再从那里双击打开。这个安装包不支持英特尔芯片的 Mac。

首次打开会在浏览器显示安装进度，联网下载数 GB 的识别组件和模型后自动进入书库。中断时请检查网络和空间，点击「重新尝试」。点击「简体中文」切换语言。关闭网页后服务会继续运行，点击「退出」即可关闭后台服务。

安装包暂无受信任的发布者签名和苹果公证，系统可能阻止运行。请勿关闭系统安全保护。桌面版书库位于 `%LOCALAPPDATA%\Shuye OCR\library` 或 `~/Library/Application Support/Shuye OCR/library`，与源码版分开。要迁移旧书库，请先退出两个版本，将旧书库备份复制到空的桌面版书库，核实后再处理原件。

Mac 已验证双引擎识别、导出和重启。Windows v1.1.2 修复非中文系统写入中文安装日志时中断的问题，并关闭复核引擎中不兼容的 oneDNN 加速。发布测试使用两页模拟横排中文扫描件，检查单引擎、双引擎识别、页序及 TXT、Markdown 和 Word 导出。古籍字形和竖排夹注仍需另行核对。

<details>
<summary>仅供开发者使用 · 从源码运行</summary>

[下载源码](https://github.com/tongyawhuei/shuye-ocr/archive/refs/heads/main.zip)

1. 从 [Python 官网](https://www.python.org/downloads/) 安装 **64 位 Python 3.12**。Windows 请一并安装 Python 启动器。将压缩包解压到可写的本地文件夹，避开云同步目录。
2. 首次联网运行安装文件。程序会分别建立两套 Python 环境并下载识别模型。除书籍本身外，请另外预留数 GB 空间。装好后请保留原路径。
3. 每次使用时运行启动文件，保持终端窗口开启。浏览器会打开[本机平台](http://127.0.0.1:18766/)。首次默认为英文，点击顶部的「简体中文」即可切换，浏览器会记住选择。只打开网页文件无法启动识别。

| 系统 | 首次安装 | 日常启动 | 验证情况 |
| --- | --- | --- | --- |
| macOS | Install-Mac.command | Start-Mac.command | 已在苹果芯片 Mac 验证本地识别和网页操作 |
| Windows | Install-Windows.bat | Start-Windows.bat | 已提供脚本，尚未在 Windows 实机验证 |

也可以在解压目录执行命令。Mac 先运行 `python3.12 setup_local.py`，再运行 `python3.12 start.py`。Windows 分别运行 `py -3.12 setup_local.py` 和 `py -3.12 start.py`。安装失败时先检查 Python 版本、网络、磁盘空间及依赖兼容性。下载包为源码包，需要安装运行环境。

无需真实书籍即可测试导出，Mac 运行 `.reader/bin/python test_shuye.py`，Windows 运行 `.reader\Scripts\python.exe test_shuye.py`。

</details>

### 从扫描书到图文稿

- **导入扫描书**支持多选未加密的 PDF，每本上限 5 GB。建议先试几页，例如 `1-3,8`。从 PDF 第一页起算，留空识别全书。
- **取消任务**会中止识别并保留完整页，点**继续**可从未完成页接着做。**删除任务**把已停止的任务及导出稿移入 `library/已删除任务/`。如需恢复，停止服务后将对应文件夹移回书库。
- 连续 5 分钟没有日志或复核输出，或单次引擎调用达到 20 分钟，平台会自动单页重试一次。再次超时则保留进度，让下一项任务继续。
- **双引擎复核**让两个引擎独立识别，单引擎快读只使用 MinerU。古籍竖排可将复核稿设为从右栏开始。每批最多四页，暂停在当前批次完成后生效。
- **校对**时请对照原图。两套引擎可能同时读错，差异比较也不含标点。图注、夹注、数字、药名、剂量和阅读顺序要另行核实。切换语言会改变界面和导出页标题，保留书籍原文。
- **保存修改**后重新导出。每个插图标记如 `〔Fig. 1〕` 应保留一次。Word 内嵌提取到的图片，Markdown 需与 figures 文件夹放在一起。TXT 保留文字和插图标记。整套下载包含 JSON 校对清单。自动导出的初稿仍需人工校对。

### 数据和许可

原书副本、逐页记录、日志和历次导出保存在 `library/`。搬迁或更新前请先备份。重启后可点「继续」接着识别。程序仅监听本机地址，没有账户隔离或文件加密。请在私人电脑上处理可信来源的文件，不要公开书库或日志。

书页研读的原创代码采用 [MIT 许可](LICENSE)。[MinerU](https://github.com/opendatalab/MinerU)、[PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR)、模型和其他依赖另行安装，各自遵循上游条款。再分发前请核对相应许可。

## Release checks · 版本验收

GitHub Actions builds and tests Windows only. On the local Apple silicon build Mac, run `python3 test_mac.py` from a clean checkout with the prepared MinerU and PaddleOCR environments and models. It installs a disposable copy of the DMG app, checks startup and exercises OCR and export in an isolated library. The verified DMG is under `dist/mac-<commit>/`.

GitHub 只构建和测试 Windows。Mac 在本机运行 `python3 test_mac.py`，复用已准备好的识别环境与模型，在临时书库验证安装、启动、单引擎与双引擎识别和导出。请先退出桌面版，避免端口冲突。

Publish both verified installers and SHA256SUMS.txt together only after both platforms pass on the same commit. GitHub Actions does not publish releases.
同一提交的双平台测试都通过后，再统一发布两个安装包和校验清单。GitHub 自动测试不会单独发布新版。

### v1.1.3 · Upgrading / 升级与恢复

Mac loads model weights sequentially while retaining GPU inference. On Mac, a stalled MinerU process with no CPU or output changes for over 75 seconds can be restarted. Both platforms retry a timeout on the first missing page up to three times. If the retry limit is reached, check the job log before resuming.

Pause active jobs, save edits, quit the service, and copy the entire desktop library (paths above) to a separate backup. Replace the Mac app in Applications or run the Windows installer over the existing installation as the same user. Reopen twice and check books, original scans, corrections, reviewed pages and exports before resuming. If anything differs, quit, preserve both copies, reinstall the previous version and restore the backup into an empty library. Never merge by overwriting a live library.

Mac 顺序加载模型权重，保留 GPU 推理。MinerU 的 CPU 用时和输出同时超过 75 秒无变化时，Mac 版可提前判定卡顿。两平台超时后都从第一张缺页开始，最多单页重试三次。仍未完成时查阅任务日志，再点继续。

升级前先保存校改，暂停任务，退出服务，把上文桌面版书库整个复制到独立位置。使用同一系统账户，Mac 替换应用程序里的 Shuye OCR，Windows 运行新版安装程序覆盖原安装位置。重开两次，核对书目、原书、逐页文字、修订历史、已核标记、插图及历次导出，再继续未完任务。如有差异，退出并保留两份数据，装回原版，将备份还原到空书库。不要覆盖运行中的书库。工作室本地服务使用独立的“本地书库”目录，安装桌面版不会自动迁移它。工作室版应单独备份并升级程序，沿用原数据目录。

Upgrade regression tests use synthetic PDFs and disposable profiles. For test_mac.py place the official v1.1.2 Apple silicon DMG in dist/verified-v1.1.2/. Windows CI obtains the previous installer from the v1.1.2 release. Both hashes are pinned in test_upgrade.py.
