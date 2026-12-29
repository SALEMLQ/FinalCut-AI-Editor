"""تحليل اللقطات الخام: تفريغ بالكلمات، صمت، إعادات، مشاهد، إضاءة، حدة، اهتزاز، وجوه، نصوص، صوت."""
import difflib, hashlib, re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from .common import *


def media_info(path):
    from fcp_mcp.media import probe
    i = probe(path)
    st = Path(path).stat()
    return {"path": str(i.path), "name": i.path.name, "duration": float(i.duration), "video": i.has_video, "audio": i.has_audio,
            "still": i.is_still, "width": i.width, "height": i.height, "fps": round(float(1 / i.frame_duration), 3) if i.frame_duration else None,
            "size": st.st_size, "mtime": st.st_mtime}


def visual_pass(path, dur):
    """تمريرة واحدة مصغّرة بمعدل 5 إطارات/ث: إضاءة وقص للأبيض/الأسود وحدة واهتزاز وتغيّر مشاهد وتجمّد."""
    import cv2
    w, h, fps = 320, 180, 5
    raw, _, _ = run(["ffmpeg", "-v", "error", "-i", path, "-an", "-vf", f"fps={fps},scale={w}:{h}", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"], timeout=1800, binary=True)
    f = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    rows, prev, ph = [], None, None
    win = cv2.createHanningWindow((w, h), cv2.CV_32F)
    for k, im in enumerate(f):
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        hist = cv2.calcHist([im], [0, 1, 2], None, [8, 8, 8], [0, 256] * 3).flatten() / (w * h)
        dx = dy = diff = cut = 0.0
        if prev is not None:
            (dx, dy), _ = cv2.phaseCorrelate(np.float32(prev), np.float32(g), win)
            diff = float(np.abs(g.astype(int) - prev).mean()); cut = float(np.abs(hist - ph).sum() / 2)
        b, gr, r = (float(x) for x in im.reshape(-1, 3).mean(0))
        rows.append((k / fps, float(g.mean()), float(np.percentile(g, 2)), float(np.percentile(g, 98)), float((g > 250).mean()), float((g < 6).mean()),
                     float(cv2.Laplacian(g, cv2.CV_64F).var()), dx, dy, diff, cut, r, gr, b))
        prev, ph = g, hist
    a = np.array(rows)
    if not len(a):
        return {}
    cuts = [round(float(t), 2) for t, c, d in zip(a[:, 0], a[:, 10], a[:, 9]) if c > .45 and d > 12]
    jit = np.hypot(np.diff(a[:, 7]), np.diff(a[:, 8])) if len(a) > 2 else np.zeros(1)
    def ranges(mask, least):
        out, s = [], None
        for t, m in list(zip(a[:, 0], mask)) + [(a[-1, 0] + .2, False)]:
            if m and s is None: s = t
            if not m and s is not None:
                if t - s >= least: out.append([round(float(s), 2), round(float(t), 2)])
                s = None
        return out
    m = np.median(a, 0); rgb = m[11:14]
    return {"luma": round(m[1], 1), "black_level": round(m[2], 1), "white_level": round(m[3], 1), "clipped_white": round(m[4], 4), "crushed_black": round(m[5], 4),
            "sharpness": round(m[6], 1), "shake": round(float(np.median(jit)), 2), "rgb": [round(float(x), 1) for x in rgb],
            "cast_rb": round(float(rgb[0] - rgb[2]), 1), "scene_cuts": cuts, "black": ranges(a[:, 1] < 8, .2), "frozen": ranges(np.r_[False, a[1:, 9] < .02], 1.0)}


def audio_pass(path):
    _, e, _ = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], timeout=900)
    g = lambda p: (lambda m: float(m[-1]) if m else None)(re.findall(p, e.split("Summary:")[-1]))
    raw, _, _ = run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], timeout=900, binary=True)
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    n = 320
    rms = 20 * np.log10(np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)) + 1e-6) if len(x) >= n else np.array([-120.])
    floor, speech = float(np.percentile(rms, 8)), float(np.percentile(rms, 90))
    thr = floor + max(6, (speech - floor) * .35)
    sil, s = [], None
    for k, q in enumerate(np.r_[rms < thr, False]):
        if q and s is None: s = k
        if not q and s is not None:
            if (k - s) * .02 >= .35: sil.append([round(s * .02, 2), round(k * .02, 2)])
            s = None
    return {"lufs": g(r"I:\s+(-?[\d.]+) LUFS"), "true_peak": g(r"Peak:\s+(-?[\d.]+) dBFS"), "noise_floor_db": round(floor, 1), "speech_db": round(speech, 1),
            "snr_db": round(speech - floor, 1), "clipped_samples": int((np.abs(x) > .999).sum()), "silences": sil}


def norm(t):
    t = re.sub(r"[\u064B-\u0652\u0640]", "", t.lower())
    t = re.sub("[إأآ]", "ا", t).replace("ى", "ي").replace("ة", "ه")
    return re.sub(r"[^\w\s]", " ", t).split()


def transcribe(path, language=None, silences=()):
    model = model_path()
    if not model: raise SaeError("نموذج التفريغ غير منزّل. نزّله مرة واحدة بـ `sae model --download` (نحو 1.6 GB) أو استخدم --no-transcript")
    import mlx_whisper
    r = mlx_whisper.transcribe(str(path), path_or_hf_repo=str(model), word_timestamps=True, language=language, condition_on_previous_text=False, hallucination_silence_threshold=2.0)
    words = [{"w": w["word"].strip(), "s": round(float(w["start"]), 2), "e": round(float(w["end"]), 2), "p": round(float(w["probability"]), 2)} for s in r["segments"] for w in s.get("words", [])]
    for w in words:   # محاذاة حدود الكلمات مع الصمت المقيس من الموجة
        for a, b in silences:
            if a - .05 <= w["s"] < b < w["e"]: w["s"] = b
            if w["s"] < a < w["e"] <= b + .05: w["e"] = a
    sents, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        gap = words[i + 1]["s"] - w["e"] if i + 1 < len(words) else 9
        if gap > .55 or re.search(r"[.!?؟…]$", w["w"]):
            sents.append({"text": " ".join(c["w"] for c in cur), "s": cur[0]["s"], "e": cur[-1]["e"], "conf": round(sum(c["p"] for c in cur) / len(cur), 2)}); cur = []
    return {"language": r.get("language"), "words": words, "sentences": sents}


def retakes(sents):
    """جملة أُعيد قولها خلال 90 ثانية: نقترح الأولى للحذف. اقتراح فقط، والقرار للمخرج."""
    out = []
    for i, a in enumerate(sents):
        for j in range(i + 1, min(i + 6, len(sents))):
            b = sents[j]
            if b["s"] - a["e"] > 90: break
            x, y = norm(a["text"]), norm(b["text"])
            if min(len(x), len(y)) < 3: continue
            k = min(len(x), len(y)); r = max(difflib.SequenceMatcher(None, x, y).ratio(), difflib.SequenceMatcher(None, x[:k], y[:k]).ratio())
            if r >= .72:
                out.append({"drop": [a["s"], a["e"]], "keep": [b["s"], b["e"]], "similarity": round(r, 2), "text": a["text"], "repeat": b["text"]}); break
    return out


def frames(path, dur, out, every=None):
    out.mkdir(parents=True, exist_ok=True)
    step = every or max(1.0, dur / 60)
    ts = [round(t, 2) for t in np.arange(min(.5, dur / 2), dur, step)]
    def one(t):
        p = out / f"{t:08.2f}.jpg"
        run(["ffmpeg", "-v", "error", "-y", "-ss", t, "-i", path, "-frames:v", "1", "-vf", "scale=960:-2", "-q:v", "3", p], check=False)
        return (t, p) if p.exists() else None
    with ThreadPoolExecutor(4) as ex:
        return [x for x in ex.map(one, ts) if x]


def sheet(items, dest, cols=4, w=480):
    """لوحة لقطات مرقّمة بالتوقيت ليشاهدها المخرج."""
    from PIL import Image, ImageDraw, ImageFont
    pages = []
    for p in range(0, len(items), 20):
        part = [(t, Image.open(f).convert("RGB")) for t, f in items[p:p + 20]]
        h = int(w * part[0][1].height / part[0][1].width)
        im = Image.new("RGB", (cols * w, -(-len(part) // cols) * h)); d = ImageDraw.Draw(im); font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
        for k, (t, f) in enumerate(part):
            x, y = k % cols * w, k // cols * h
            im.paste(f.resize((w, h)), (x, y)); d.rectangle([x, y, x + 96, y + 28], fill="black"); d.text((x + 6, y + 2), tc(t), fill="white", font=font)
        q = Path(f"{dest}_{p // 20 + 1}.jpg"); im.save(q, quality=85); pages.append(str(q))
    return pages


def suggest_color(v):
    """نقطة بداية محافظة لمنزلقات Color Adjustments؛ يراجعها Colorist بصرياً."""
    c = {}
    if v["luma"] < 90: c["exposure"] = round(min(30, (105 - v["luma"]) * .45), 1); c["shadows"] = round(min(18, (95 - v["luma"]) * .3), 1)
    elif v["luma"] > 175: c["exposure"] = round(-min(20, (v["luma"] - 165) * .4), 1)
    if v["clipped_white"] > .01: c["highlights"] = -20
    if v["white_level"] - v["black_level"] < 130: c["contrast"] = 8
    if abs(v["cast_rb"]) > 28: c["midtones_warmth"] = round(-max(-15, min(15, v["cast_rb"] * .2)), 1)
    return c


def issues(f):
    o, v, a = [], f.get("visual") or {}, f.get("audio_stats") or {}
    add = lambda sev, t: o.append({"severity": sev, "text": t})
    if v:
        if v["luma"] < 60: add("مهم", f"تعريض منخفض (متوسط {v['luma']:.0f}/255)")
        if v["clipped_white"] > .03: add("مهم", "مناطق محترقة قد لا تُستعاد")
        if v["sharpness"] < 12: add("راجع", "حدة منخفضة: احتمال خروج عن التركيز (أو مشهد ناعم)")
        if v["shake"] > 1.2: add("راجع", f"اهتزاز ملحوظ ({v['shake']})")
        if abs(v["cast_rb"]) > 28: add("راجع", "ميل لوني واضح (أو لون مقصود في المشهد)")
        if v["black"]: add("مهم", f"إطارات سوداء: {v['black']}")
        if v["frozen"]: add("راجع", f"صورة ثابتة: {v['frozen'][:4]}")
    if a and f["video"]:
        if a["lufs"] is not None and a["lufs"] < -30: add("مهم", f"صوت منخفض ({a['lufs']} LUFS)")
        if a["snr_db"] < 18: add("مهم", f"ضوضاء عالية نسبة إلى الكلام (SNR {a['snr_db']} dB)")
        if a["clipped_samples"] > 20: add("مهم", "تشوّه قصّ في الصوت (clipping) لا يمكن إصلاحه تماماً")
    return o


def analyze(inputs, project, language=None, skip_transcript=False):
    files = []
    for i in map(lambda p: Path(p).expanduser().resolve(), inputs):
        files += sorted(p for p in i.rglob("*") if p.suffix.lower() in VIDEO | AUDIO | STILL and not p.name.startswith(".")) if i.is_dir() else [i]
    if not files: raise SaeError("لا توجد ملفات وسائط")
    out = Path(project).expanduser().resolve() / "analysis"; out.mkdir(parents=True, exist_ok=True)
    old = {f["path"]: f for f in load(out / "analysis.json")["files"]} if (out / "analysis.json").exists() else {}
    res = []
    def signal(p):
        f = media_info(p)
        c = old.get(f["path"])
        if c and c["mtime"] == f["mtime"] and c["size"] == f["size"]: return c
        if f["video"] and not f["still"]:
            f["visual"] = visual_pass(f["path"], f["duration"])
            d = out / "frames" / (Path(f["path"]).stem + "_" + hashlib.md5(f["path"].encode()).hexdigest()[:6])
            fr = frames(f["path"], f["duration"], d); f["sheets"] = sheet(fr, d)
            if fr:
                scan = json.loads(run([VISION, "scan", *[p for _, p in fr]], timeout=900)[0])
                f["vision"] = [{"t": t, **{k: v for k, v in s.items() if k != "path"}} for (t, _), s in zip(fr, scan)]
            f["color_suggestion"] = suggest_color(f["visual"]) if f["visual"] else {}
        if f["audio"]: f["audio_stats"] = audio_pass(f["path"])
        return f
    with ThreadPoolExecutor(2) as ex: res = list(ex.map(signal, files))
    for f in res:
        if f["audio"] and f["video"] and not skip_transcript and "transcript" not in f:
            f["transcript"] = transcribe(f["path"], language, f["audio_stats"]["silences"]); f["retakes"] = retakes(f["transcript"]["sentences"])
        f["issues"] = issues(f)
    save(out / "analysis.json", {"files": res}); report(res, out / "report.md")
    return out / "analysis.json"


def report(res, dest):
    L = ["# تقرير تحليل اللقطات", ""]
    for f in res:
        L += [f"## {f['name']}", f"المدة {tc(f['duration'])}" + (f" · {f['width']}×{f['height']} · {f['fps']} fps" if f["video"] and not f["still"] else "")]
        if f.get("audio_stats"): a = f["audio_stats"]; L.append(f"الصوت: {a['lufs']} LUFS · ذروة {a['true_peak']} dB · SNR {a['snr_db']} dB")
        L += [f"- **{i['severity']}**: {i['text']}" for i in f["issues"]]
        if f.get("vision"):
            n = sum(bool(v.get("faces")) for v in f["vision"]); lab = sorted({l[0] for v in f["vision"] for l in v.get("labels", [])})[:12]
            L.append(f"- وجوه في {n} من {len(f['vision'])} عينة · عناصر: {', '.join(lab) or 'لا شيء مؤكد'}")
        for r in f.get("retakes", []): L.append(f"- إعادة محتملة ({r['similarity']}): {tc(r['drop'][0])} «{r['text']}» ← المقترح إبقاء {tc(r['keep'][0])}")
        long = [s for s in (f.get("audio_stats") or {}).get("silences", []) if s[1] - s[0] > 1.2]
        if f.get("transcript") and long: L.append("- توقفات طويلة: " + "، ".join(f"{tc(a)}–{tc(b)}" for a, b in long))
        if f.get("transcript"): L += ["", *[f"`{tc(s['s'])}` {s['text']}" + ("  ⚠️ ثقة منخفضة" if s["conf"] < .55 else "") for s in f["transcript"]["sentences"]]]
        L += [f"لوحة اللقطات: {p}" for p in f.get("sheets", [])] + [""]
    Path(dest).write_text("\n".join(L), "utf-8")
