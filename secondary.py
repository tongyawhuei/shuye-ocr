import sys, json, os, time
from pathlib import Path
from paddleocr import PaddleOCR

m = Path.home() / ".paddlex/official_models"
kw = {}
for t, s in [("detection", "det"), ("recognition", "rec")]:
    name = "PP-OCRv6_medium_" + s
    kw["text_" + t + "_model_name"] = name
    if (m / name).is_dir():
        kw["text_" + t + "_model_dir"] = str(m / name)
    elif "--setup" not in sys.argv:
        raise RuntimeError("Install verification models. / 请安装校对模型")
if os.name == "nt":
    # Paddle 3.3.1 oneDNN fails on the PP-OCRv6 detection graph on Windows.
    kw["enable_mkldnn"] = False
model = PaddleOCR(
    **kw,
    device="cpu",
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False,
    cpu_threads=3,
)
for filename in sys.argv[1:]:
    if filename == "--setup":
        continue
    r = next(iter(model.predict(filename))).json["res"]
    Path(filename + ".json").write_text(
        json.dumps(
            {k: r[k] for k in ("rec_texts", "rec_scores", "rec_boxes")},
            ensure_ascii=False,
        ),
        encoding="utf8",
    )
