"""plan.json -> FCPXML قابل للتحرير بالكامل. لا شيء مدموج: كل قص وعنوان ومنزلق لون ومستوى صوت يبقى عنصراً أصلياً في FCP."""
import xml.etree.ElementTree as ET
from fractions import Fraction as Fr
from fcp_mcp.media import probe
from fcp_mcp.timecode import fmt_time, frame_duration_for_rate, snap
from fcp_mcp.fcpxml import _standard_format_name, serialize, validate_file
from .common import *

T = ".../Titles.localized/"
TITLE_UID = T + "Bumper:Opener.localized/Basic Title.localized/Basic Title.moti"
DISSOLVE = "FxPlug:4731E73A-8DAC-4113-9A30-AE85B1761265"
COLOR = "FxPlug:7E2022A5-202B-4EEB-A311-AC2B585D01B0"
# مفاتيح منزلقات Color Adjustments كما صدّرها Final Cut Pro 13.0.1 نفسه
COLOR_KEYS = {"exposure": ("Exposure", 3), "contrast": ("Contrast", 17), "brightness": ("Brightness", 2), "highlights": ("Highlights", 7), "black_point": ("Black Point", 1),
              "shadows": ("Shadows", 4), "saturation": ("Saturation", 16), "highlights_warmth": ("Highlights Warmth", 10), "highlights_tint": ("Highlights Tint", 11),
              "midtones_warmth": ("Midtones Warmth", 12), "midtones_tint": ("Midtones Tint", 13), "shadows_warmth": ("Shadows Warmth", 14), "shadows_tint": ("Shadows Tint", 15)}
# أحجام لارتفاع 1080؛ y نسبة من ارتفاع الإطار (موجب = أعلى)
PRESETS = {
    "title": dict(font="Damascus", face="Semi Bold", size=92, y=0, align="center"),
    "chapter": dict(font="Damascus", face="Medium", size=64, y=0, align="center"),
    "lower_third": dict(font="Damascus", face="Medium", size=46, y=-34, align="center"),
    "callout": dict(font="Damascus", face="Medium", size=38, y=-24, align="center"),
    "kinetic": dict(font="Damascus", face="Bold", size=110, y=0, align="center"),
    "subtitle": dict(font="Damascus", face="Medium", size=44, y=-40, align="center"),
}
num = lambda v: f"{float(v):.4f}".rstrip("0").rstrip(".") or "0"
pair = lambda v: f"{num(v[0])} {num(v[1])}"


def smooth(u):
    return u * u * (3 - 2 * u)


def root_items(tl):
    for x in tl:
        yield x[0]; yield from x[0].findall("asset-clip")


class Builder:
    def __init__(self, plan, workdir):
        f = plan.get("format", {})
        self.plan, self.work = plan, Path(workdir)
        self.w, self.h, self.fd = f.get("width", 1920), f.get("height", 1080), frame_duration_for_rate(f.get("fps", 25))
        self.res, self.n, self.ts = ET.Element("resources"), 0, 0
        self.fmts, self.assets, self.fx, self.warn = {}, {}, {}, []
        self.seq_fmt = self.fmt(self.w, self.h, self.fd)

    # ---- موارد
    def id(self):
        self.n += 1; return f"r{self.n}"

    def fmt(self, w, h, fd, still=False):
        k = (w, h, fd, still)
        if k not in self.fmts:
            a = {"id": self.id()}
            if still: a["name"] = "FFVideoFormatRateUndefined"
            else:
                if n := _standard_format_name(w, h, fd): a["name"] = n
                a["frameDuration"] = fmt_time(fd)
            self.res.insert(len(self.fmts), ET.Element("format", {**a, "width": str(w), "height": str(h), "colorSpace": "1-1-1 (Rec. 709)"})); self.fmts[k] = a["id"]
        return self.fmts[k]

    def asset(self, src):
        p = Path(src).expanduser().resolve()
        if p not in self.assets:
            if not p.exists(): raise SaeError(f"ملف مفقود: {p}")
            i = probe(p); a = {"id": self.id(), "name": p.stem, "start": fmt_time(i.timecode_start)}
            a["duration"] = "0s" if i.is_still else fmt_time(i.duration if i.has_video else Fr(int(i.duration * (i.audio_rate or 48000)), i.audio_rate or 48000))
            if i.has_video: a |= {"hasVideo": "1", "videoSources": "1", "format": self.fmt(i.width, i.height, i.frame_duration, i.is_still)}
            if i.has_audio: a |= {"hasAudio": "1", "audioSources": "1", "audioChannels": str(i.audio_channels or 2), "audioRate": str(i.audio_rate or 48000)}
            ET.SubElement(ET.SubElement(self.res, "asset", a), "media-rep", {"kind": "original-media", "src": p.as_uri()}); self.assets[p] = (a["id"], i)
        return self.assets[p]

    def effect(self, name, uid):
        if uid not in self.fx:
            self.fx[uid] = self.id(); ET.SubElement(self.res, "effect", {"id": self.fx[uid], "name": name, "uid": uid})
        return self.fx[uid]

    def t(self, s):
        return snap(Fr(str(s)), self.fd)

    # ---- خصائص
    def keys(self, parent, name, pts, f):
        """pts: [(زمن محلي, قيمة)]"""
        an = ET.SubElement(ET.SubElement(parent, "param", {"name": name}), "keyframeAnimation"); seen = set()
        for t, v in sorted(pts, key=lambda p: p[0]):
            t = snap(t, self.fd)
            if t not in seen: seen.add(t); ET.SubElement(an, "keyframe", {"time": fmt_time(t), "value": f(v), "curve": "linear"})

    def video_props(self, el, c, start, info=None, dur=None):
        if c.get("crop"): ET.SubElement(ET.SubElement(el, "adjust-crop", {"mode": "crop"}), "crop-rect", {k: num(v) for k, v in c["crop"].items()})
        if c.get("conform"): ET.SubElement(el, "adjust-conform", {"type": c["conform"]})
        pos, sc, moves = list(c.get("position", [0, 0])), float(c.get("scale", 1)), c.get("moves") or []
        if c.get("focus_x") is not None and info and info.width:
            # إعادة تأطير: مركز الاهتمام (0..1) إلى منتصف الإطار بلا كشف الحواف
            f = max(self.w / info.width, self.h / info.height); shown = info.width * f * sc; room = max(0, (shown - self.w) / 2)
            clamp = lambda fx: max(-room, min(room, (.5 - fx) * shown)) / self.h * 100
            pos[0] = clamp(c["focus_x"])
            if c.get("focus_track"): moves = [{"t": t, "position": [clamp(x), pos[1]], "scale": sc} for t, x in c["focus_track"]]
        if moves or pos != [0, 0] or sc != 1 or c.get("rotation"):
            a = {"position": pair(moves[0].get("position", pos) if moves else pos), "scale": pair([moves[0].get("scale", sc) if moves else sc] * 2)}
            if c.get("rotation"): a["rotation"] = num(c["rotation"])
            tr = ET.SubElement(el, "adjust-transform", a)
            for name, dflt in (("position", pos), ("scale", sc)):
                pts = [(start + self.t(m["t"]), m.get(name, dflt)) for m in moves]
                if len({str(v) for _, v in pts}) > 1: self.keys(tr, name, pts, pair if name == "position" else lambda v: pair([v, v]))
        fi, fo, op = c.get("fade_in", 0), c.get("fade_out", 0), c.get("opacity", 1)
        if op != 1 or ((fi or fo) and dur):
            b = ET.SubElement(el, "adjust-blend", {"amount": num(op)})
            if fi or fo:
                pts = ([(start, 0), (start + self.t(fi), op)] if fi else [(start, op)]) + ([(start + dur - self.t(fo), op), (start + dur, 0)] if fo else [])
                self.keys(b, "amount", pts, num)
        if c.get("stabilize"): ET.SubElement(el, "adjust-stabilization", {"type": "automatic" if c["stabilize"] is True else c["stabilize"]})

    def volume(self, el, a, start, dur):
        pts = [(start + self.t(t), v) for t, v in a.get("levels", [])]; g = float(a.get("gain_db", 0)); fi, fo = a.get("fade_in", 0), a.get("fade_out", 0)
        if not (pts or g or fi or fo): return
        v = ET.SubElement(el, "adjust-volume", {"amount": f"{num(pts[0][1] if pts else g)}dB"})
        if fi or fo or pts:
            p = ET.SubElement(v, "param", {"name": "amount"})
            if fi: ET.SubElement(p, "fadeIn", {"type": "easeIn", "duration": fmt_time(self.t(fi))})
            if fo: ET.SubElement(p, "fadeOut", {"type": "easeOut", "duration": fmt_time(self.t(fo))})
            if len(pts) > 1:
                an = ET.SubElement(p, "keyframeAnimation")
                for t, x in pts: ET.SubElement(an, "keyframe", {"time": fmt_time(t), "value": f"{num(x)}dB"})

    def enhance(self, el, a, role, ch):
        """معالجات FCP الأصلية: يمكن تعديلها أو إيقافها من Audio Inspector."""
        if not any(a.get(k) is not None for k in ("loudness", "noise_reduction", "hum", "eq", "voice_isolation")): return
        s = ET.SubElement(el, "audio-channel-source", {"srcCh": ", ".join(str(i + 1) for i in range(ch or 2)), "role": role if "." in role else f"{role}.{role}-1"})
        if a.get("loudness") is not None: ET.SubElement(s, "adjust-loudness", {"amount": num(a["loudness"]), "uniformity": num(a.get("uniformity", 20))})
        if a.get("noise_reduction") is not None: ET.SubElement(s, "adjust-noiseReduction", {"amount": num(a["noise_reduction"])})
        if a.get("hum"): ET.SubElement(s, "adjust-humReduction", {"frequency": str(a["hum"])})
        if a.get("eq"): ET.SubElement(s, "adjust-EQ", {"mode": a["eq"]})
        if a.get("voice_isolation") is not None: ET.SubElement(s, "adjust-voiceIsolation", {"amount": num(a["voice_isolation"])})

    def color(self, el, c):
        if not c: return
        if bad := set(c) - set(COLOR_KEYS): raise SaeError(f"منزلقات لون غير معروفة: {bad}")
        f = ET.SubElement(el, "filter-video", {"ref": self.effect("Color Adjustments", COLOR), "name": "Color Adjustments"})
        ET.SubElement(f, "param", {"name": "Control Range", "key": "19", "value": "0 (SDR)"})
        for k, v in c.items(): ET.SubElement(f, "param", {"name": COLOR_KEYS[k][0], "key": str(COLOR_KEYS[k][1]), "value": num(v)})

    # ---- عناصر
    def media(self, c, dur=None, lane=None):
        aid, i = self.asset(c["src"]); common = {"ref": aid, "name": c.get("name") or i.path.stem} | ({"lane": str(lane)} if lane is not None else {}); role = c.get("role")
        if i.is_still:
            d = self.t(dur or c.get("duration", 4)); s = Fr(3600); el = ET.Element("video", {**common, "start": fmt_time(s), "duration": fmt_time(d)} | ({"role": role} if role else {}))
            self.video_props(el, c, s, i, d); return el, s, d, i
        grid = i.frame_duration or self.fd; a, b = snap(Fr(str(c.get("in", 0))), grid), Fr(str(c["out"])) if c.get("out") is not None else i.duration
        d = self.t(dur) if dur else snap(b - a, self.fd); room = i.duration - a
        if d > room: self.warn.append(f"{i.path.name}: قُصّر المقطع إلى نهاية الملف"); d = room // self.fd * self.fd
        if d <= 0: raise SaeError(f"{i.path.name}: مدى فارغ {c.get('in')}–{c.get('out')}")
        s = i.timecode_start + a; at = {**common, "start": fmt_time(s), "duration": fmt_time(d)}
        if i.has_video: at |= {"format": self.fmt(i.width, i.height, i.frame_duration), "tcFormat": "NDF"}
        only = c.get("only")
        if only: at["srcEnable"] = only
        if i.has_audio and only != "video": at["audioRole"] = role or "dialogue"
        j, l = self.t(c.get("j_cut", 0)), self.t(c.get("l_cut", 0))
        if j or l:
            if a - j < 0 or a + d + l > i.duration: raise SaeError(f"{i.path.name}: لا توجد مادة صوتية كافية لـ J/L cut عند {c.get('in')}")
            at |= {"audioStart": fmt_time(s - j), "audioDuration": fmt_time(d + j + l)}
        el = ET.Element("asset-clip", at)
        if c.get("note"): ET.SubElement(el, "note").text = c["note"]
        if i.has_video and only != "audio": self.video_props(el, c, s, i, d)
        if i.has_audio and only != "video": self.volume(el, c.get("audio", {}), s, d)
        return el, s, d, i

    def finish(self, el, c, start, i):
        """ترتيب DTD: العناصر المتصلة ثم الكلمات المفتاحية ثم الصوت ثم المرشحات."""
        for k in c.get("keywords", []): ET.SubElement(el, "keyword", {"start": el.get("start"), "duration": el.get("duration"), "value": k})
        if el.tag == "asset-clip" and i.has_audio and c.get("only") != "video": self.enhance(el, c.get("audio", {}), c.get("role") or "dialogue", i.audio_channels)
        if i.has_video and c.get("only") != "audio": self.color(el, c.get("color"))

    def title(self, c):
        p = {**PRESETS[c.get("preset", "title")], **{k: c[k] for k in ("font", "face", "size", "y", "align") if k in c}}; d = self.t(c["duration"]); s = Fr(3600); self.ts += 1; k = f"ts{self.ts}"
        el = ET.Element("title", {"ref": self.effect("Basic Title", TITLE_UID), "lane": str(c["lane"]), "name": c["text"].replace("\n", " ")[:40], "start": fmt_time(s), "duration": fmt_time(d), "role": c.get("role", "titles.titles-1")})
        ET.SubElement(ET.SubElement(el, "text"), "text-style", {"ref": k}).text = c["text"]
        rgb = c.get("color", "#F5F5F7").lstrip("#"); q = " ".join(num(int(rgb[x:x + 2], 16) / 255) for x in (0, 2, 4)) + " 1"
        st = {"font": p["font"], "fontSize": num(p["size"] * min(self.w, self.h) / 1080), "fontFace": p["face"], "fontColor": q, "alignment": p["align"]}
        if c.get("shadow", True): st |= {"shadowColor": "0 0 0 0.45", "shadowOffset": "2 315", "shadowBlurRadius": "8"}
        ET.SubElement(ET.SubElement(el, "text-style-def", {"id": k}), "text-style", st)
        # حركة هادئة: تلاشٍ مع صعود طفيف
        x, y = c.get("x", 0), p["y"]; rise = c.get("rise", 1.2)
        moves = [{"t": 0, "position": [x, y - rise]}, {"t": .12, "position": [x, y - rise * .55]}, {"t": .3, "position": [x, y - rise * .12]}, {"t": .5, "position": [x, y]}] if rise and d > 1 else None
        self.video_props(el, {"position": [x, y], "moves": moves, "fade_in": c.get("fade_in", .4), "fade_out": c.get("fade_out", .35)}, s, dur=d); return el, s

    def build(self):
        spine, tl, pos = ET.Element("spine"), [], Fr(0); prim = [dict(c) for c in self.plan["primary"]]
        hl = [dict(h) for h in self.plan.get("highlights", [])]
        # حساب المواقع أولاً حتى تُدمج حركات الإبراز داخل المقطع الأم
        offs, p = [], Fr(0)
        for c in prim:
            if "gap" in c: d = self.t(c["gap"])
            else:
                i = self.asset(c["src"])[1]; d = self.t(c.get("duration", 4)) if i.is_still else snap((Fr(str(c["out"])) if c.get("out") is not None else i.duration) - snap(Fr(str(c.get("in", 0))), i.frame_duration or self.fd), self.fd)
            offs.append((p, d)); p += d
        from .graphics import highlight
        extra = []
        for h in hl:
            k = next((k for k, (o, d) in enumerate(offs) if o <= self.t(h["at"]) < o + d), None)
            if k is None or "gap" in prim[k]: raise SaeError(f"إبراز خارج المقاطع: {h['at']}")
            rel = float(self.t(h["at"]) - offs[k][0])
            if self.t(h["at"]) + self.t(h["duration"]) > offs[k][0] + offs[k][1]: raise SaeError(f"الإبراز عند {h['at']} يتجاوز نهاية المقطع")
            if prim[k].get("moves") or prim[k].get("focus_x") is not None or prim[k].get("scale", 1) != 1: self.warn.append(f"الإبراز عند {h['at']}: المقطع له حركة خاصة؛ عُطّل التقريب"); h["zoom"] = 1
            mv, items = highlight(h, rel, self.w, self.h, self.work); prim[k].setdefault("_hl", []).extend(mv); extra += items
        for c in prim:
            if c.get("_hl"): c["moves"] = [{"t": 0, "position": [0, 0], "scale": 1}] * (c["_hl"][0]["t"] > 0) + c.pop("_hl")
        for c, (o, d) in zip(prim, offs):
            if "gap" in c: el = ET.Element("gap", {"name": "Gap", "start": "3600s", "duration": fmt_time(d)}); s, i = Fr(3600), None
            else: el, s, d2, i = self.media(c); assert d2 == d, (c, d2, d)
            el.set("offset", fmt_time(o)); tl.append([el, s, o, d, c, i]); pos = o + d
        def attach(at, el):
            at = self.t(at); par = next((x for x in tl if x[2] <= at < x[2] + x[3]), None)
            if par is None: raise SaeError(f"عنصر متصل يبدأ خارج التايملاين: {float(at)}")
            el.set("offset", fmt_time(par[1] + at - par[2])); par[0].append(el)
        for c in self.plan.get("connected", []) + extra:
            d = c.get("duration"); 
            if c.get("to_end"): d = float(pos - self.t(c["at"]))
            el, s, dd, i = self.media(c, d, c.get("lane", 1)); self.finish(el, c, s, i); attach(c["at"], el)
            if self.t(c["at"]) + dd > pos: self.warn.append(f"{el.get('name')} يتجاوز نهاية المشروع")
        busy = []
        for c in sorted(self.plan.get("titles", []), key=lambda c: c["at"]):
            a, b, lane = c["at"], c["at"] + c["duration"], c.get("lane", 5)
            while any(l == lane and a < e and b > s0 for l, s0, e in busy): lane += 1   # FCP يُسقط العناوين المتداخلة في المسار نفسه
            busy.append((lane, a, b)); el, _ = self.title({**c, "lane": lane}); attach(a, el)
        for m in self.plan.get("markers", []):
            at = self.t(m["at"]); par = next((x for x in tl if x[2] <= at < x[2] + x[3]), None)
            if par is None: raise SaeError(f"علامة خارج التايملاين: {m['at']}")
            a = {"start": fmt_time(par[1] + at - par[2]), "duration": fmt_time(self.fd), "value": m["text"]}
            ET.SubElement(par[0], "chapter-marker" if m.get("kind") == "chapter" else "marker", a | ({"posterOffset": "0s"} if m.get("kind") == "chapter" else {"completed": "0"} if m.get("kind") == "todo" else {}))
        # التثبيت لا يُثبت عبر fcptool: نجعله مهمة ظاهرة داخل FCP بدل ادعاء تنفيذه
        for el in root_items(tl):
            if el.find("adjust-stabilization") is not None:
                mk = ET.Element("marker", {"start": el.get("start"), "duration": fmt_time(self.fd), "value": "فعّل Stabilization لهذه اللقطة من Video Inspector", "completed": "0"})
                k = next((n for n, x in enumerate(el) if x.tag in ("keyword", "audio-channel-source", "filter-video", "filter-audio")), len(el)); el.insert(k, mk)
                self.warn.append(f"«{el.get('name')}»: تأكد من تفعيل Stabilization داخل FCP (أُضيفت علامة مهمة)")
        for k, (el, s, o, d, c, i) in enumerate(tl):
            if i: self.finish(el, c, s, i)
            spine.append(el); x = c.get("transition_out")
            if x and k + 1 < len(tl):
                q = self.t(x if not isinstance(x, bool) else .6); half = q / 2; n = tl[k + 1]
                if i and not i.is_still and s + d + half > i.timecode_start + i.duration or n[5] and not n[5].is_still and n[1] - half < n[5].timecode_start: self.warn.append(f"الانتقال بعد «{el.get('name')}»: لا توجد حواف كافية فأُلغي"); continue
                tr = ET.SubElement(spine, "transition", {"name": "Cross Dissolve", "offset": fmt_time(o + d - snap(half, self.fd)), "duration": fmt_time(q)}); ET.SubElement(tr, "filter-video", {"ref": self.effect("Cross Dissolve", DISSOLVE), "name": "Cross Dissolve"})
        root = ET.Element("fcpxml", {"version": "1.13"}); root.append(self.res)
        ev = ET.SubElement(ET.SubElement(root, "library"), "event", {"name": self.plan.get("event", "FinalCut AI Editor")})
        sq = ET.SubElement(ET.SubElement(ev, "project", {"name": self.plan["project"]}), "sequence", {"format": self.seq_fmt, "duration": fmt_time(pos), "tcStart": "0s", "tcFormat": "NDF", "audioLayout": "stereo", "audioRate": "48k"}); sq.append(spine)
        for kw in sorted({k for c in self.plan["primary"] + self.plan.get("connected", []) for k in c.get("keywords", [])}): ET.SubElement(ev, "keyword-collection", {"name": kw})
        return root, pos


def build(plan_path):
    plan = load(plan_path); out = Path(plan_path).resolve().parent; b = Builder(plan, out / "graphics"); root, dur = b.build()
    dest = out / f"{plan['project'].replace('/', '-')}.fcpxml"; dest.write_text(serialize(root), "utf-8")
    ok, errs = validate_file(dest)
    if not ok: raise SaeError("FCPXML غير صالح: " + " | ".join(errs[:6]))
    rc, msg = fcp("xml", "validate", dest)
    if rc: raise SaeError("رفضه fcptool: " + msg)
    return dest, float(dur), b.warn
