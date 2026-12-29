"""معاينة تقريبية: يرسم إطارات من FCPXML نفسه (صورة، حركة، شفافية، لقطات متصلة، عناوين عربية).
لا تحاكي: تصحيح اللون، التثبيت، ومحرك نص Motion. الحكم النهائي داخل Final Cut Pro."""
import io, tempfile
import xml.etree.ElementTree as ET
from urllib.parse import unquote, urlparse
from fcp_mcp.timecode import parse_time as pt
from .common import *


def look(fcpxml, times, dest, width=960):
    from PIL import Image, ImageDraw, ImageFont
    root = ET.parse(fcpxml).getroot(); fm = {f.get("id"): f for f in root.iter("format")}; assets = {a.get("id"): a for a in root.iter("asset")}; sq = next(root.iter("sequence")); F = fm[sq.get("format")]; W, H = int(F.get("width")), int(F.get("height")); K = width / W; w, h = width, int(H * K)
    cache = {}
    def anim(el, param, t, dflt):
        if el is None: return dflt
        p = next((p for p in el.findall("param") if p.get("name") == param and p.find("keyframeAnimation") is not None), None)
        if p is None: return [float(x) for x in el.get(param, " ".join(map(str, dflt))).split()]
        k = [(float(pt(x.get("time"))), [float(v) for v in x.get("value").split()]) for x in p.find("keyframeAnimation")]
        if t <= k[0][0]: return k[0][1]
        for a, b in zip(k, k[1:]):
            if t <= b[0]: u = (t - a[0]) / (b[0] - a[0]); return [x + (y - x) * u for x, y in zip(a[1], b[1])]
        return k[-1][1]
    def picture(el, t):
        a = assets[el.get("ref")]; src = unquote(urlparse(a.find("media-rep").get("src")).path)
        if a.get("duration") == "0s": return Image.open(src).convert("RGBA")
        raw, _, _ = run(["ffmpeg", "-v", "error", "-ss", max(0, t - float(pt(a.get("start")))), "-i", src, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], binary=True); return Image.open(io.BytesIO(raw)).convert("RGBA")
    def text(el):
        st = el.find("text-style-def/text-style"); s = "".join(x.text or "" for x in el.iterfind("text/text-style")); key = (s, st.get("fontSize"), st.get("fontFace"))
        if key not in cache:
            p = Path(tempfile.mkstemp(suffix=".png")[1])
            r = json.loads(run([VISION, "text", s, st.get("font"), st.get("fontFace") or "Regular", max(6, float(st.get("fontSize")) * K), ",".join(st.get("fontColor").split()[:3]), w, h, p])[0]); cache[key] = Image.open(p).convert("RGBA").copy(); p.unlink()
            if r["overflow"]: print("تنبيه: عنوان يتجاوز عرض الإطار:", s)
        return cache[key]
    def draw(cv, el, t):
        tr, bl = el.find("adjust-transform"), el.find("adjust-blend"); o = anim(bl, "amount", t, [1])[0]
        if o <= .003: return cv
        x, y = anim(tr, "position", t, [0, 0]); s = anim(tr, "scale", t, [1, 1])[0]
        if el.tag == "title": im = text(el); f = s
        else:
            im = picture(el, t); q = el.find("adjust-conform"); q = q.get("type") if q is not None else "fit"
            f = s * (K if q == "none" else (max if q == "fill" else min)(w / im.width, h / im.height))
        im = im.resize((max(1, round(im.width * f)), max(1, round(im.height * f))), Image.LANCZOS); im.putalpha(im.getchannel("A").point(lambda v: int(v * o)))
        ly = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ly.paste(im, (round(w / 2 + x * h / 100 - im.width / 2), round(h / 2 - y * h / 100 - im.height / 2))); return Image.alpha_composite(cv, ly)
    out = []
    for T in times:
        cv = Image.new("RGBA", (w, h), (0, 0, 0, 255)); L = []
        for c in sq.find("spine"):
            if c.tag == "transition": continue
            o, s, d = (float(pt(c.get(k), )) for k in ("offset", "start", "duration"))
            if o <= T < o + d and c.tag != "gap" and c.get("srcEnable") != "audio": L.append((0, c, s + T - o))
            for e in c:
                if e.get("lane") and e.tag in ("title", "video", "asset-clip") and e.get("srcEnable") != "audio":
                    a = float(pt(e.get("offset"))) - s + o; es = float(pt(e.get("start")))
                    if a <= T < a + float(pt(e.get("duration"))) and int(e.get("lane")) > 0: L.append((int(e.get("lane")), e, es + T - a))
        for _, e, t in sorted(L, key=lambda x: x[0]): cv = draw(cv, e, t)
        out.append((T, cv.convert("RGB")))
    cols = 3 if W > H else 6; font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 18); im = Image.new("RGB", (cols * w, -(-len(out) // cols) * h)); d = ImageDraw.Draw(im)
    for k, (T, f) in enumerate(out): x, y = k % cols * w, k // cols * h; im.paste(f, (x, y)); d.rectangle([x, y, x + 78, y + 24], fill="black"); d.text((x + 5, y + 2), tc(T), fill="white", font=font)
    if im.width > 1920: im = im.resize((1920, im.height * 1920 // im.width))
    Path(dest).parent.mkdir(parents=True, exist_ok=True); im.save(dest, quality=88); return dest
