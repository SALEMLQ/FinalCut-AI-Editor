"""إطار إبراز رفيع + تعتيم خفيف كصور شفافة يحركها FCP نفسه (Transform/Opacity) فتبقى قابلة للتعديل."""
import hashlib
from pathlib import Path


def _png(work, kind, W, H, bw, bh, radius, line, dim):
    from PIL import Image, ImageDraw
    k = hashlib.md5(f"{kind}{W}{H}{bw}{bh}{radius}{line}{dim}".encode()).hexdigest()[:8]; p = Path(work) / f"hl_{kind}_{k}.png"
    if p.exists(): return p
    p.parent.mkdir(parents=True, exist_ok=True); s = 1 if kind == "dim" else 2
    if kind == "dim":   # لوحة بضعف الإطار حتى لا تظهر الحواف أثناء التتبع
        im = Image.new("RGBA", (2 * W, 2 * H), (0, 0, 0, int(255 * dim))); x, y = W - bw / 2, H - bh / 2
        m = Image.new("L", (bw * 4, bh * 4), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, bw * 4 - 1, bh * 4 - 1], radius * 4, fill=255); m = m.resize((bw, bh))
        im.paste(Image.new("RGBA", (bw, bh), (0, 0, 0, 0)), (round(x), round(y)), m)
    else:
        big = Image.new("RGBA", (W * s, H * s), (255, 255, 255, 0)); x, y = (W - bw) * s / 2, (H - bh) * s / 2
        ImageDraw.Draw(big).rounded_rectangle([x, y, x + bw * s, y + bh * s], radius * s, outline=(255, 255, 255, 235), width=line * s); im = big.resize((W, H), Image.LANCZOS)
    im.save(p); return p


def highlight(h, rel, W, H, work):
    """يعيد (حركات المقطع الأم، عناصر متصلة). box = [x,y,w,h] نسبية من أعلى اليسار؛ track = [[t,x,y,w,h],...] بزمن الإبراز."""
    D, z1, ease = float(h["duration"]), float(h.get("zoom", 1.08)), min(.8, float(h["duration"]) / 3); tr = h.get("track") or [[0, *h["box"]]]; pad = h.get("pad", .012)
    x, y, w, b = tr[0][1:]; bw, bh = int((w + 2 * pad) * W) // 2 * 2, int((b + 2 * pad * W / H) * H) // 2 * 2; rad = max(8, int(min(bw, bh) * .08)); line = max(2, round(min(W, H) / 540 * 1.5))
    fx, fy = x + w / 2, y + b / 2
    def cam(t):     # تقريب هادئ نحو العنصر ثم عودة؛ الإزاحة لا تكشف حواف الصورة
        u = min(1, t / ease, (D - t) / ease); u = max(0, u); u = u * u * (3 - 2 * u); z = 1 + (z1 - 1) * u; lim = (z - 1) / 2
        return z, max(-lim, min(lim, (.5 - fx) * (z - 1) * 1.6)), max(-lim, min(lim, (.5 - fy) * (z - 1) * 1.6))
    def at(t):
        for p, q in zip(tr, tr[1:]):
            if p[0] <= t <= q[0]: k = (t - p[0]) / (q[0] - p[0] or 1); return [m + (n - m) * k for m, n in zip(p[1:], q[1:])]
        return tr[-1][1:] if t > tr[-1][0] else tr[0][1:]
    ts = sorted({round(ease * k / 5, 3) for k in range(6)} | {round(D - ease * k / 5, 3) for k in range(6)} | {round(p[0], 3) for p in tr if 0 <= p[0] <= D})
    ts = [t for t in ts if t < D - .02] + [D - .04]; base, over = [], []
    for t in ts:
        z, px, py = cam(t); a = at(t); cx, cy = a[0] + a[2] / 2, a[1] + a[3] / 2
        base.append({"t": rel + t, "scale": z, "position": [px * W / H * 100, -py * 100]})
        over.append({"t": t, "scale": z * a[2] / w, "position": [(z * (cx - .5) + px) * W / H * 100, -(z * (cy - .5) + py) * 100]})
    items = [{"src": str(_png(work, "frame", W, H, bw, bh, rad, line, 0)), "name": "إطار إبراز", "at": h["at"], "duration": D, "lane": 3, "moves": over, "fade_in": .35, "fade_out": .35}]
    if h.get("dim", .28): items.append({"src": str(_png(work, "dim", W, H, bw, bh, rad, line, h.get("dim", .28))), "name": "تعتيم الخلفية", "at": h["at"], "duration": D, "lane": 2, "conform": "none", "moves": over, "fade_in": .35, "fade_out": .35})
    return (base if z1 != 1 else []), items


def sfx(dest, seed=7):
    """مؤثرات مولّدة محلياً: لا حقوق لطرف ثالث."""
    import numpy as np, soundfile as sf
    from scipy.signal import butter, sosfilt
    r, sr = np.random.default_rng(seed), 48000; dest = Path(dest); dest.mkdir(parents=True, exist_ok=True); out = []
    def w(n, x, peak): x = x / np.abs(x).max() * 10 ** (peak / 20); p = dest / n; sf.write(p, np.stack([x, x], 1), sr, subtype="PCM_24"); out.append(str(p))
    t = np.arange(int(.7 * sr)) / sr; w("soft_whoosh.wav", sosfilt(butter(2, [180, 1400], "band", fs=sr, output="sos"), r.normal(size=len(t))) * np.sin(np.pi * t / .7) ** 3, -18)
    t = np.arange(int(.12 * sr)) / sr; w("soft_tick.wav", np.sin(2 * np.pi * 1250 * t) * np.exp(-t * 70) * np.minimum(1, t * 900), -20)
    t = np.arange(int(1.4 * sr)) / sr; w("low_swell.wav", (np.sin(2 * np.pi * 62 * t) + .4 * np.sin(2 * np.pi * 124 * t)) * np.sin(np.pi * t / 1.4) ** 2, -16)
    return out
