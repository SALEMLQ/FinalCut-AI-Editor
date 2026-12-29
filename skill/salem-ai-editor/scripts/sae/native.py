"""أدوات مساندة للمونتاج المباشر: نسخة احتياطية وقراءة تحقق. لا تكتب في المكتبة أبداً."""
import subprocess, tempfile, time
import xml.etree.ElementTree as E
from fractions import Fraction
from .common import *

TAGS = {"asset-clip", "title", "video", "clip", "transition", "ref-clip", "sync-clip", "mc-clip", "gap", "caption"}


def lib(p):
    p = Path(p).expanduser().resolve()
    if p.suffix != ".fcpbundle" or not p.is_dir(): raise SaeError(f"ليست مكتبة Final Cut Pro: {p}")
    return p


def clone(src, dst):
    r = subprocess.run(["cp", "-cR", str(src), str(dst)], capture_output=True, text=True)
    if r.returncode: raise SaeError("تعذر النسخ: " + r.stderr.strip()[-300:])


def backup(x):
    src = lib(x.library); d = src.parent / "Backups"; d.mkdir(exist_ok=True)
    dst = d / f"{src.stem}_{time.strftime('%Y%m%d-%H%M%S')}.fcpbundle"
    if dst.exists(): raise SaeError(f"موجود مسبقاً: {dst}")
    clone(src, dst); print("نسخة احتياطية:", dst)


def sec(v): return round(float(Fraction(v.rstrip("s"))), 3) if v else 0


def canon(e, res, ids):
    """محتوى العنصر بلا ضجيج التصدير: FCP يعيد ترقيم r وts ويبدّل ترتيب العلامات المتجاورة في كل مرة."""
    a = {}
    for k, v in e.attrib.items():
        if e.tag in ("text-style", "text-style-def") and k in ("ref", "id"): v = ids.setdefault(v, len(ids))
        elif k in ("ref", "format") and v in res: v = res[v]
        a[k] = v
    kids = [canon(c, res, ids if e.tag != "spine" and c.tag != "title" else {}) for c in e]
    loose = {"marker", "chapter-marker", "keyword", "rating"}
    return (e.tag, tuple(sorted((k, str(v)) for k, v in a.items())), (e.text or "").strip(),
            tuple(k for k in kids if k[0] not in loose), tuple(sorted(k for k in kids if k[0] in loose)))


def projects(path):
    out, root = {}, E.parse(path).getroot(); res = {}
    for r in root.find("resources"):
        m = r.find("media-rep"); res[r.get("id")] = "|".join([r.tag] + [str(r.get(k)) for k in ("name", "uid", "frameDuration", "width", "height")] + [m.get("src") if m is not None else ""])
    for ev in root.iter("event"):
        for pr in ev.findall("project"):
            sq = pr.find("sequence"); rows = []
            for e in sq.find("spine").iter():
                if e.tag not in TAGS: continue
                fx = {f"{f.get('name')}/{q.get('name')}": q.get("value") for f in e.findall("filter-video") + e.findall("filter-audio") for q in f.iter("param") if q.get("name") and q.get("value") not in ("0", None) and len(q.get("value")) < 80}
                rows.append({"نوع": e.tag, "اسم": e.get("name"), "موضع": sec(e.get("offset")), "بداية": sec(e.get("start")), "مدة": sec(e.get("duration")),
                             "نص": "".join(t.text or "" for t in e.findall("text/text-style")), "صوت": [a.get("amount") for a in e.findall("adjust-volume")], "تأثيرات": fx})
            out[f"{ev.get('name')} / {pr.get('name')}"] = {"rows": rows, "raw": canon(sq, res, {}), "dur": sec(sq.get("duration"))}
    return out


def readback(x):
    src = lib(x.library)
    with tempfile.TemporaryDirectory(prefix="sae-read-") as t:
        c = Path(t) / src.name; clone(src, c); o = Path(t) / "out.fcpxml"
        rc, msg = fcp("xml", "export", c, "--output", o)
        if rc or not o.exists(): raise SaeError("تعذرت القراءة: " + str(msg)[-300:])
        now = projects(o)
        if x.o: Path(x.o).expanduser().write_bytes(o.read_bytes()); print("حُفظت القراءة:", x.o)
    if not x.before:
        for k, v in now.items(): print(f"{k}: {v['dur']} ث، {len(v['rows'])} عنصر")
        return
    old = projects(Path(x.before).expanduser())
    for k in [*old, *(k for k in now if k not in old)]:
        if k not in now: print("اختفى:", k); continue
        if k not in old: print("جديد:", k, now[k]["dur"], "ث"); continue
        if old[k]["raw"] == now[k]["raw"]: print("مطابق:", k); continue
        print("تغيّر:", k); a, b = old[k]["rows"], now[k]["rows"]
        if len(a) != len(b): print(f"  عدد العناصر من {len(a)} إلى {len(b)}")
        import difflib
        key = lambda r: (r["نوع"], r["اسم"])
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [key(r) for r in a], [key(r) for r in b], autojunk=False).get_opcodes():
            if op == "equal":
                for p, q in zip(a[i1:i2], b[j1:j2]):
                    for f in p:
                        if p[f] != q[f]:
                            if f == "تأثيرات":
                                for n in sorted({*p[f], *q[f]}):
                                    if p[f].get(n) != q[f].get(n): print(f"  «{p['اسم']}» {n}: من {p[f].get(n, 0)} إلى {q[f].get(n, 0)}")
                            else: print(f"  «{p['اسم']}» {f}: من {p[f]} إلى {q[f]}")
            else:
                for r in a[i1:i2]: print("  حُذف:", r["نوع"], r["اسم"])
                for r in b[j1:j2]: print("  أُضيف:", r["نوع"], r["اسم"], r["موضع"])
