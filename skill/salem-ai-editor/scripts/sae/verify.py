"""إثبات فعلي: استيراد عبر fcptool إلى مكتبة، ثم تصديرها ومقارنتها بما كُتب."""
import re, shutil, tempfile, time
import xml.etree.ElementTree as ET
from fcp_mcp.timecode import parse_time
from .common import *

COLOR_IDS = {str(i) for i in (1, 2, 3, 4, 7, 10, 11, 12, 13, 14, 15, 16, 17)}
UNPROVEN = {"تثبيت"}   # عناصر لا يعيدها fcptool في التصدير، فلا يمكن إثبات وصولها


def shape(path):
    r = ET.parse(path).getroot(); fx = {e.get("id"): e.get("name") for e in r.iter("effect")}; pr = next(r.iter("project")); sq = pr.find("sequence"); clips = []
    for c in sq.find("spine"):
        if c.tag != "transition": clips.append((c.tag, c.get("name"), parse_time(c.get("offset")), parse_time(c.get("start")), parse_time(c.get("duration"))))
    I = lambda t: list(sq.iter(t)); roles = {e.get(k) for e in sq.iter() for k in ("audioRole", "role") if e.get(k)}
    return {"project": pr.get("name"), "duration": float(parse_time(sq.get("duration"))), "clips": clips, "counts": {
        "مقاطع رئيسية": len(clips), "عناصر متصلة": sum(1 for e in sq.iter() if e.get("lane") and e.tag != "title"), "عناوين": len(I("title")), "انتقالات": len(I("transition")),
        "J/L cuts": sum(1 for e in sq.iter() if e.get("audioDuration")), "نقاط حركة": sum(len(p.findall("keyframeAnimation/keyframe")) for t in ("adjust-transform", "adjust-blend") for a in I(t) for p in a.findall("param")),
        "تصحيح لون": sum(1 for f in I("filter-video") if fx.get(f.get("ref")) == "Color Adjustments"), "تثبيت": len(I("adjust-stabilization")), "مستويات صوت": len(I("adjust-volume")),
        "عزل صوت": len(I("adjust-voiceIsolation")), "علامات": len(I("marker")) + len(I("chapter-marker")), "كلمات مفتاحية": len(I("keyword"))},
        "titles": ["".join("".join(x.itertext()) for x in t.findall("text")) for t in I("title")], "roles": sorted(roles),
        "color": [{p.get("name"): float(p.get("value")) for p in f.findall("param") if p.get("key") in COLOR_IDS and float(p.get("value")) != 0} for f in I("filter-video") if fx.get(f.get("ref")) == "Color Adjustments"],
        "media": sorted({m.get("src") for m in r.iter("media-rep")})}


def import_library(fcpxml, library):
    """مكتبة جديدة إن لم توجد؛ وإلا استيراد إضافي بعد نسخة احتياطية. لا يُستبدل أي مشروع قائم."""
    fcpxml, library = Path(fcpxml).resolve(), Path(library).expanduser().resolve(); backup = None
    if library.exists():
        lock = run(["/usr/sbin/lsof", "-t", library / "CurrentVersion.flexolibrary"], check=False)[0].strip()
        if lock: raise SaeError("المكتبة مفتوحة في Final Cut Pro؛ أغلقها أولاً أو استخدم مكتبة جديدة")
        backup = library.parent / "Backups" / f"{library.stem}_{time.strftime('%Y%m%d-%H%M%S')}.fcpbundle"; backup.parent.mkdir(exist_ok=True); run(["cp", "-cR", library, backup])
    rc, msg = fcp("xml", "import", fcpxml, *(["--into", library, "--conflict-resolution", "keep-both"] if library.exists() else ["--new", library]), "--verbose")
    if rc: raise SaeError("فشل الاستيراد: " + msg)
    return backup, sorted(set(l for l in msg.splitlines() if "warning" in l.lower()))


def roundtrip(fcpxml):
    """يستورد إلى مكتبة مؤقتة ويقارن. يعيد (نجاح، فروق، تحذيرات، البنية العائدة)."""
    d = Path(tempfile.mkdtemp(prefix="sae-rt-")).resolve()
    try:
        _, warns = import_library(fcpxml, d / "RT.fcpbundle"); rc, msg = fcp("xml", "export", d / "RT.fcpbundle", "--output", d / "back.fcpxml")
        if rc: raise SaeError("فشل التصدير: " + msg)
        a, b = shape(fcpxml), shape(d / "back.fcpxml")
    finally: shutil.rmtree(d, ignore_errors=True)
    diff = [f"{k}: كُتب {v} وعاد {b['counts'][k]}" for k, v in a["counts"].items() if v != b["counts"][k] and k not in UNPROVEN]
    diff += [f"{k} مختلف" for k in ("clips", "titles", "color") if a[k] != b[k]] + ([f"المدة {a['duration']} ← {b['duration']}"] if abs(a["duration"] - b["duration"]) > .001 else [])
    miss = [r for r in a["roles"] if not any(r.split(".")[0] == q.split(".")[0] for q in b["roles"])]
    note = [f"غير مُثبت: {k} ({a['counts'][k]}) — يلزم التأكد منه داخل FCP" for k in UNPROVEN if a["counts"][k]]
    return not diff and not miss and not warns, diff + [f"دور مفقود {m}" for m in miss] + note, warns, b


def qc(plan_path, fcpxml):
    from .draft import timeline, spoken
    plan, s = load(plan_path), shape(fcpxml); ok, warn, bad = [], [], []; tl = timeline(plan)
    from urllib.parse import unquote, urlparse
    lost = [m for m in s["media"] if not Path(unquote(urlparse(m).path)).exists()]
    (bad if lost else ok).append(f"ملفات مفقودة: {lost}" if lost else f"كل الوسائط موجودة ({len(s['media'])})")
    short = [f"{tc(a)} ({b - a:.2f}s)" for a, b, c in tl if b - a < .5]; (warn if short else ok).append("مقاطع خاطفة: " + "، ".join(short) if short else "لا مقاطع خاطفة (<0.5s)")
    an = {f["path"]: f for f in load(plan["analysis"])["files"]} if plan.get("analysis") else {}
    cutw = []; reuse = {}
    for a, b, c in tl:
        f = an.get(c.get("src"))
        for w in (f or {}).get("transcript", {}).get("words", []) if f else []:
            if w["e"] - w["s"] < 1.2 and any(w["s"] + .12 < e < w["e"] - .12 for e in (c["in"], c["out"])) and not any(x <= e <= y for e in (c["in"], c["out"]) if w["s"] < e < w["e"] for x, y in f["audio_stats"]["silences"]): cutw.append(f"{tc(a)} «{w['w']}»")
        for x, y in (f or {}).get("visual", {}).get("black", []) if f else []:
            if min(y, c["out"]) - max(x, c["in"]) > .04: bad.append(f"إطار أسود داخل المقطع عند {tc(a)}")
        for p, q in reuse.get(c.get("src"), []):
            if "in" in c and min(q, c["out"]) - max(p, c["in"]) > .3: warn.append(f"المادة نفسها مكررة عند {tc(a)}")
        if "in" in c: reuse.setdefault(c["src"], []).append((c["in"], c["out"]))
    (bad if cutw else ok).append("قص داخل كلمة: " + "، ".join(cutw) if cutw else "لا قص داخل الكلمات")
    lim = 40 if plan["format"]["width"] > plan["format"]["height"] else 24
    for t in plan.get("titles", []):
        for line in t["text"].split("\n"):
            if len(line) > lim: warn.append(f"عنوان طويل قد يخرج عن الإطار ({len(line)} حرفاً): «{line[:30]}…»")
        n = len(t["text"].split())
        if t["duration"] < .35 + n * .22 and t.get("preset") != "subtitle": warn.append(f"زمن قراءة قصير: «{t['text'][:24]}»")
        if t.get("y", 0) < -44: warn.append(f"العنوان خارج المنطقة الآمنة: «{t['text'][:24]}»")
    for f in an.values():
        if any(c.get("src") == f["path"] for *_, c in tl):
            for i in f["issues"]:
                if i["severity"] == "مهم": warn.append(f"قرارك مطلوب — {f['name']}: {i['text']}")
    for a, b, c in tl:
        if c.get("_focus") == "تقديري": warn.append(f"تأطير عمودي تقديري عند {tc(a)}: شاهد اللقطة واضبط focus_x ثم احذف _focus")
    for c in plan.get("connected", []):
        if c.get("duration") and c["at"] + c["duration"] > tl[-1][1] + .05: warn.append(f"«{c.get('name') or Path(c['src']).stem}» أطول من الصورة وسيمدّ المشروع بشاشة سوداء")
    if len(tl) > 1:
        lens = [b - a for a, b, _ in tl]; ok.append(f"متوسط اللقطة {sum(lens) / len(lens):.1f}s (أقصر {min(lens):.1f}، أطول {max(lens):.1f})")
    return ok, warn, bad


def dialogue_levels(plan):
    """مستوى كل مقطع حوار بعد الكسب (قياس فعلي من المصدر)، لاكتشاف القفزات."""
    out = []
    for c in plan["primary"]:
        if "gap" in c or c.get("only") == "video" or "in" not in c or c["out"] - c["in"] < 1: continue
        _, e, _ = run(["ffmpeg", "-hide_banner", "-nostats", "-ss", c["in"], "-t", c["out"] - c["in"], "-i", c["src"], "-vn", "-af", "ebur128", "-f", "null", "-"], check=False)
        m = re.findall(r"I:\s+(-?[\d.]+) LUFS", e.split("Summary:")[-1])
        if m: out.append((c.get("name", "")[:24], round(float(m[-1]) + c.get("audio", {}).get("gain_db", 0), 1)))
    return out
