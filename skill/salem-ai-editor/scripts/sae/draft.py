"""مسودة أولى من التحليل: نقطة انطلاق للمخرج وليست نسخة نهائية. تحافظ على التنفس الطبيعي حول الكلام."""
from .common import *

STYLES = {   # pause = أطول توقف يُترك كما هو؛ air = هواء قبل/بعد الكلام عند القص
    "youtube": dict(pause=.9, air=(.18, .30)), "tech": dict(pause=.8, air=(.16, .28)), "education": dict(pause=1.2, air=(.22, .42)),
    "realestate": dict(pause=1.6, air=(.35, .6)), "ad": dict(pause=.6, air=(.12, .22)), "interview": dict(pause=1.4, air=(.25, .5)),
    "podcast": dict(pause=1.5, air=(.25, .5)), "vlog": dict(pause=1.1, air=(.2, .35)), "documentary": dict(pause=1.8, air=(.35, .65)),
    "cinematic": dict(pause=2.2, air=(.4, .8)), "short": dict(pause=.45, air=(.1, .16))}


def speech(f):
    """مقاطع الكلام = كل ما ليس صمتاً مقيساً من الموجة الصوتية (أدق من توقيت النموذج)."""
    out, p = [], 0.0
    for a, b in f["audio_stats"]["silences"] + [[f["duration"], f["duration"]]]:
        if a - p > .12: out.append([p, a])
        p = b
    return out


def words_between(f, a, b):
    return " ".join(w["w"] for w in f["transcript"]["words"] if a <= (w["s"] + w["e"]) / 2 < b)


def segments(f, style, drop=True):
    st = STYLES[style]; segs = []
    drops = [r["drop"] for r in f.get("retakes", [])] if drop else []
    for a, b in speech(f):
        if any(min(b, y) - max(a, x) > .5 * (b - a) for x, y in drops): continue
        crossed = segs and any(segs[-1][1] <= x + .6 and y - .6 <= a for x, y in drops)
        if segs and a - segs[-1][1] <= st["pause"] and not crossed: segs[-1][1] = b
        else: segs.append([a, b])
    return [[round(max(0, a - st["air"][0]), 2), round(min(f["duration"], b + st["air"][1]), 2)] for a, b in segs if b - a > .25]


def draft(analysis, style="youtube", project="مسودة", width=1920, height=1080, fps=None, music=None):
    data = load(analysis)["files"]; prim, titles, marks, pos, dropped = [], [], [], 0.0, []
    talk = [f for f in data if f["video"] and f.get("transcript", {}).get("sentences")]
    if not talk: raise SaeError("لا يوجد كلام في اللقطات: اكتب الخطة يدوياً من لوحات اللقطات")
    for f in talk:
        for r in f.get("retakes", []): dropped.append({"file": f["name"], **r})
        lufs = f["audio_stats"]["lufs"]; tp = f["audio_stats"]["true_peak"] if f["audio_stats"]["true_peak"] is not None else 0
        gain = round(max(-12, min(18, -16 - lufs, -1.5 - tp + 6)), 1) if lufs else 0
        for a, b in segments(f, style):
            au = {"gain_db": gain, "fade_in": .04, "fade_out": .06}
            if f["audio_stats"]["snr_db"] < 30: au["voice_isolation"] = 40
            c = {"src": f["path"], "in": a, "out": b, "role": "dialogue", "name": words_between(f, a, b)[:48] or f["name"], "audio": au, "keywords": ["حوار"]}
            if f.get("color_suggestion"): c["color"] = f["color_suggestion"]
            if f["visual"]["shake"] > 1.2: c["stabilize"] = True
            prim.append(c); pos += b - a
    plan = {"project": project, "event": "FinalCut AI Editor", "style": style, "format": {"width": width, "height": height, "fps": fps or talk[0]["fps"] or 25},
            "analysis": str(Path(analysis).resolve()), "primary": prim, "connected": [], "titles": titles, "highlights": [], "markers": marks, "_dropped": dropped}
    if music: plan["connected"].append({"src": str(Path(music).resolve()), "at": 0, "lane": -2, "role": "music.music-1", "only": "audio", "to_end": True, "duck": True, "keywords": ["موسيقى"], "audio": {"gain_db": -14, "fade_in": 1.5, "fade_out": 2.5}})
    return plan


def timeline(plan):
    """[(بداية, نهاية, مقطع)] بالثواني على التايملاين."""
    fd = 1 / float(plan["format"].get("fps", 25)); p, out = 0.0, []
    for c in plan["primary"]:
        d = c.get("gap") or (c["out"] - c.get("in", 0) if c.get("out") is not None else c.get("duration", 4)); d = round(d / fd) * fd; out.append((p, p + d, c)); p += d
    return out


def spoken(plan):
    """مواضع الكلام الفعلية على التايملاين، لخفض الموسيقى وتوليد الترجمة."""
    an = {f["path"]: f for f in load(plan["analysis"])["files"]} if plan.get("analysis") else {}; out = []
    for a, b, c in timeline(plan):
        f = an.get(c.get("src"))
        if f and f.get("transcript"):
            for x, y in speech(f):
                x, y = max(x, c["in"]), min(y, c["out"])
                if y - x > .1: out.append([a + x - c["in"], a + y - c["in"]])
    return out


def duck(plan):
    """خفض تلقائي للموسيقى تحت الكلام كـ keyframes أصلية قابلة للتعديل."""
    sp = []
    for a, b in spoken(plan):
        if sp and a - sp[-1][1] < 1.4: sp[-1][1] = b
        else: sp.append([a, b])
    end = timeline(plan)[-1][1]
    for c in plan.get("connected", []):
        if not c.get("duck"): continue
        g = float(c.get("audio", {}).get("gain_db", -14)); low, off = g - float(c.get("duck_db", 9)), c["at"]; L = [[0, g]]
        for a, b in sp:
            for t, v in ((a - .5, g), (a - .05, low), (b + .25, low), (b + 1.0, g)):
                t = round(min(end, t) - off, 2)
                if t <= 0: L = [[0, v]]
                elif t > L[-1][0]: L.append([t, v])
        c["audio"]["levels"] = L
    return plan


def subtitles(plan, max_chars=34):
    """ترجمة/نص منطوق كعناوين قابلة للتعديل، مشتقة من توقيت الكلمات بعد القص."""
    an = {f["path"]: f for f in load(plan["analysis"])["files"]}; out = []
    for a, b, c in timeline(plan):
        f = an.get(c.get("src")); cur = []
        if not f or not f.get("transcript"): continue
        ws = [w for w in f["transcript"]["words"] if c["in"] <= (w["s"] + w["e"]) / 2 < c["out"]]
        def flush():
            if cur:
                s, e = max(a, a + cur[0]["s"] - c["in"]), min(b, a + cur[-1]["e"] - c["in"] + .15)
                if e - s > .25: out.append({"text": " ".join(w["w"] for w in cur), "at": round(s, 2), "duration": round(e - s, 2), "preset": "subtitle", "lane": 8, "rise": 0, "fade_in": .08, "fade_out": .08, "role": "titles.subtitles"})
                cur.clear()
        for w in ws:
            if cur and (len(" ".join(x["w"] for x in cur)) + len(w["w"]) > max_chars or w["s"] - cur[-1]["e"] > .5): flush()
            cur.append(w)
        flush()
    for x, y in zip(out, out[1:]): x["duration"] = round(min(x["duration"], y["at"] - x["at"] - .02), 2)
    return [t for t in out if t["duration"] > .2]


def reels(plan, count=3, lo=12, hi=58):
    """يرشّح نوافذ مكتملة المعنى (جمل كاملة) للمقاطع العمودية؛ المخرج يختار ويكتب الخطاف."""
    an = {f["path"]: f for f in load(plan["analysis"])["files"]}; c = []
    segs = [x for x in plan["primary"] if an.get(x.get("src"), {}).get("transcript")]
    for i in range(len(segs)):
        d, items = 0, []
        for s in segs[i:]:
            d += s["out"] - s["in"]; items.append(s)
            if d > hi: break
            if d >= lo:
                txt = " ".join(words_between(an[x["src"]], x["in"], x["out"]) for x in items); w = len(txt.split())
                score = w / d + (.8 if any(q in txt[:60] for q in ("؟", "كيف", "لماذا", "هل", "سر", "أول", "لا ")) else 0) - abs(d - 28) / 60
                c.append((round(score, 2), d, txt, items))
    c.sort(key=lambda x: -x[0]); used, out = [], []
    for s, d, txt, items in c:
        k = {(x["src"], x["in"]) for x in items}
        if any(len(k & u) / len(k) > .4 for u in used): continue
        used.append(k); prim = []
        for x in items:
            f = an[x["src"]]
            for a, b in segments(f, "short"):   # إيقاع مستقل أسرع للمقطع القصير
                a, b = max(a, x["in"]), min(b, x["out"])
                if b - a < .3: continue
                y = {k: v for k, v in x.items() if k not in ("moves", "transition_out", "j_cut", "l_cut")}; y |= {"in": a, "out": b, "conform": "fill", "focus_x": .5}
                tr = [(v["t"], max(v["faces"], key=lambda q: q[2] * q[3])) for v in f.get("vision", []) if v.get("faces") and a - 1 <= v["t"] <= b + 1]
                att = [o for v in f.get("vision", []) if a - 1 <= v["t"] <= b + 1 for o in v.get("attention", [])]
                if tr: y["focus_x"] = round(sorted(q[0] + q[2] / 2 for _, q in tr)[len(tr) // 2], 3)
                else:
                    if att: big = max(att, key=lambda q: q[2] * q[3]); y["focus_x"] = round(big[0] + big[2] / 2, 3)
                    y["_focus"] = "تقديري"   # لا وجه في اللقطة: يحسم المخرج مركز الاهتمام
                prim.append(y)
        n = len(out) + 1; p = {**{k: plan[k] for k in ("event", "analysis")}, "project": f"{plan['project']} — ريل {n}", "style": "short", "format": {"width": 1080, "height": 1920, "fps": plan["format"].get("fps", 25)},
             "primary": prim, "connected": [], "titles": [], "highlights": [], "markers": [], "_score": s, "_text": txt}
        p["titles"] = [{**t, "y": -26, "size": 58} for t in subtitles(p, 22)]; out.append(p)
        if len(out) >= count: break
    return out
