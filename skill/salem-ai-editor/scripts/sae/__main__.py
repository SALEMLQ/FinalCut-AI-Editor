import argparse, sys
from .common import *


def main():
    p = argparse.ArgumentParser(prog="sae", description="FinalCut AI Editor — محرك المونتاج لـ Final Cut Pro"); p.add_argument("--version", action="version", version=f"FinalCut AI Editor {VERSION} — SALEM ALAWBATHANI"); s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("doctor", help="فحص البيئة")
    a = s.add_parser("analyze", help="تحليل اللقطات"); a.add_argument("inputs", nargs="+"); a.add_argument("--project", required=True); a.add_argument("--language"); a.add_argument("--no-transcript", action="store_true")
    a = s.add_parser("draft", help="مسودة خطة من التحليل"); a.add_argument("analysis"); a.add_argument("--style", default="youtube"); a.add_argument("--name", default="مسودة"); a.add_argument("--fps", type=float); a.add_argument("--music"); a.add_argument("--subtitles", action="store_true"); a.add_argument("-o", required=True)
    a = s.add_parser("build", help="plan.json إلى FCPXML متحقق منه"); a.add_argument("plan"); a.add_argument("--fcpxml-approved", action="store_true")
    a = s.add_parser("test", help="استيراد/تصدير عبر محرك FCP ومقارنة"); a.add_argument("fcpxml")
    a = s.add_parser("import", help="استيراد إلى مكتبة FCP"); a.add_argument("fcpxml"); a.add_argument("--library", required=True); a.add_argument("--open", action="store_true"); a.add_argument("--fcpxml-approved", action="store_true")
    a = s.add_parser("qc", help="فحص الجودة"); a.add_argument("plan"); a.add_argument("fcpxml")
    a = s.add_parser("look", help="معاينة إطارات من FCPXML بكل الطبقات"); a.add_argument("fcpxml"); a.add_argument("times", nargs="*", type=float); a.add_argument("-o")
    a = s.add_parser("reels", help="ترشيح مقاطع عمودية"); a.add_argument("plan"); a.add_argument("--count", type=int, default=3)
    a = s.add_parser("track", help="تتبع عنصر"); a.add_argument("video"); a.add_argument("start", type=float); a.add_argument("duration", type=float); a.add_argument("box", nargs=4, type=float)
    a = s.add_parser("sfx", help="توليد مؤثرات صوتية بلا حقوق"); a.add_argument("dest")
    a = s.add_parser("backup", help="نسخة احتياطية خفيفة للمكتبة (APFS clone)"); a.add_argument("library")
    a = s.add_parser("readback", help="قراءة مشاريع مكتبة ولو كانت مفتوحة، ومقارنتها"); a.add_argument("library"); a.add_argument("--before"); a.add_argument("-o")
    a = s.add_parser("model", help="حالة نموذج التفريغ، وتنزيله بطلب صريح فقط"); a.add_argument("--download", action="store_true")
    x = p.parse_args()
    if x.cmd in ("build", "import") and not x.fcpxml_approved:
        raise SaeError("Native Editing Mode: المونتاج يتم داخل Final Cut Pro. مسار FCPXML يحتاج موافقة المستخدم الصريحة، ثم --fcpxml-approved")
    if x.cmd in ("backup", "readback"):
        from . import native
        getattr(native, x.cmd)(x); return
    if x.cmd == "doctor":
        import shutil, plistlib; ok = True
        def c(n, v): nonlocal ok; ok &= bool(v); print("✓" if v else "✗", n, v or "غير موجود")
        try: t = fcptool(); c("Final Cut Pro", plistlib.load(open(t.parents[1] / "Info.plist", "rb"))["CFBundleShortVersionString"]); c("fcptool", fcp("--version")[1])
        except SaeError as e: c(str(e), None)
        for t in ("ffmpeg", "ffprobe"): c(t, shutil.which(t))
        c("sae-vision", VISION.exists() and str(VISION)); print("✓ نموذج التفريغ" if model_path() else "• نموذج التفريغ غير منزّل (اختياري): sae model --download"); sys.exit(not ok)
    if x.cmd == "model":
        if x.download and not model_path():
            import huggingface_hub.constants as k; k.HF_HUB_OFFLINE = False
            from huggingface_hub import snapshot_download
            snapshot_download(MODEL, revision=MODEL_REV)
        print(model_path() or "غير منزّل. التنزيل: sae model --download (نحو 1.6 GB من Hugging Face)")
    if x.cmd == "analyze":
        from .analyze import analyze
        r = analyze(x.inputs, x.project, x.language, x.no_transcript); print(r); print(r.parent / "report.md")
    if x.cmd == "draft":
        from .draft import draft, duck, subtitles
        pl = draft(x.analysis, x.style, x.name, fps=x.fps, music=x.music)
        if x.subtitles: pl["titles"] = subtitles(pl)
        save(x.o, duck(pl)); print(x.o, f"{len(pl['primary'])} مقطع، حُذفت {len(pl['_dropped'])} إعادة")
    if x.cmd == "build":
        from .build import build
        from .draft import duck
        pl = load(x.plan)
        if any(c.get("duck") for c in pl.get("connected", [])): save(x.plan, duck(pl))
        d, dur, w = build(x.plan); print(f"صالح: {d}\nالمدة {tc(dur)}"); [print("تنبيه:", i) for i in w]
    if x.cmd == "test":
        from .verify import roundtrip
        ok, diff, w, b = roundtrip(x.fcpxml); print("نجح: كل ما كُتب عاد من Final Cut Pro كما هو" if ok else "فروق:"); [print(" -", d) for d in diff + w]; print(json.dumps(b["counts"], ensure_ascii=False)); print("الأدوار:", "، ".join(b["roles"])); sys.exit(not ok)
    if x.cmd == "import":
        from .verify import import_library
        b, w = import_library(x.fcpxml, x.library); print("استُورد إلى", x.library); b and print("نسخة احتياطية:", b); [print(i) for i in w]
        if x.open: run(["open", "-b", "com.apple.FinalCutApp", Path(x.library).expanduser().resolve()])
    if x.cmd == "qc":
        from .verify import qc, dialogue_levels
        ok, w, bad = qc(x.plan, x.fcpxml); lv = dialogue_levels(load(x.plan))
        if lv:
            v = [l for _, l in lv]; (w if max(v) - min(v) > 4 else ok).append(f"مستوى الحوار من {min(v)} إلى {max(v)} LUFS")
        for t, L in (("سليم", ok), ("راجع", w), ("خطأ", bad)): [print(f"[{t}] {i}") for i in L]
        sys.exit(bool(bad))
    if x.cmd == "look":
        from .look import look
        from .verify import shape
        d = shape(x.fcpxml)["duration"]; print(look(x.fcpxml, x.times or [d * (k + .5) / 9 for k in range(9)], x.o or Path(x.fcpxml).with_name("look.jpg")))
    if x.cmd == "reels":
        from .draft import reels
        d = Path(x.plan).resolve().parent
        for i, r in enumerate(reels(load(x.plan), x.count), 1): q = d / f"reel_{i}.json"; save(q, r); print(q, r["_score"], r["_text"][:90])
    if x.cmd == "track": print(run([VISION, "track", Path(x.video).resolve(), x.start, x.duration, *x.box])[0])
    if x.cmd == "sfx":
        from .graphics import sfx
        print("\n".join(sfx(x.dest)))


try: main()
except SaeError as e: print("خطأ:", e, file=sys.stderr); sys.exit(1)
