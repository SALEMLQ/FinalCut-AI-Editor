"""أدوات مشتركة. كل العمليات محلية؛ ملفات المصدر تُقرأ فقط ولا تُعدَّل أبداً.
Copyright © 2026 SALEM ALAWBATHANI. MIT License."""
import json, os, subprocess
from pathlib import Path

HOME = Path.home()
ROOT = Path(os.environ.get("SAE_HOME") or HOME / ".local/share/salem-ai-editor").expanduser()   # يضبطه install.sh
SKILL = Path(__file__).resolve().parents[2]
VISION = ROOT / "bin/sae-vision"
VERSION = "1.0.0"
MODEL = "mlx-community/whisper-large-v3-turbo"
MODEL_REV = "a4aaeec0636e6fef84abdcbe3544cb2bf7e9f6fb"
os.environ.setdefault("HF_HUB_OFFLINE", "1")   # لا اتصال شبكي أثناء العمل
os.environ["PATH"] = f"{ROOT / 'bin'}:{os.environ.get('PATH', '')}"
VIDEO = {".mov", ".mp4", ".m4v", ".mxf", ".mts", ".avi"}
AUDIO = {".wav", ".aif", ".aiff", ".mp3", ".m4a", ".caf"}
STILL = {".png", ".jpg", ".jpeg", ".heic", ".tif", ".tiff"}


class SaeError(RuntimeError):
    pass


def fcptool() -> Path:
    for n in ("Final Cut Pro Creator Studio", "Final Cut Pro"):
        p = Path(f"/Applications/{n}.app/Contents/MacOS/fcptool")
        if p.exists():
            return p
    raise SaeError("fcptool غير موجود: يلزم Final Cut Pro 13 أو أحدث")


def model_path():
    """مسار نموذج التفريغ إن كان منزّلاً، وإلا None. لا يتصل بالشبكة أبداً."""
    from huggingface_hub import snapshot_download
    try: p = Path(snapshot_download(MODEL, revision=MODEL_REV, local_files_only=True))
    except Exception: return None
    return p if any(p.glob("*.safetensors")) else None


def run(cmd, timeout=600, check=True, binary=False):
    p = subprocess.run([str(c) for c in cmd], capture_output=True, timeout=timeout)
    err = p.stderr.decode("utf-8", "replace")
    if check and p.returncode:
        raise SaeError(f"{Path(str(cmd[0])).name} فشل ({p.returncode}): {err[-800:]}")
    return (p.stdout if binary else p.stdout.decode("utf-8", "replace")), err, p.returncode


def fcp(*args, timeout=600):
    """يشغّل fcptool الرسمي ويعيد (رمز الخروج، الرسائل بلا ضجيج objc). المسارات يجب أن تكون مطلقة."""
    out, err, rc = run([fcptool(), *args], timeout=timeout, check=False)
    text = "\n".join(l for l in (out + "\n" + err).splitlines() if l.strip() and not l.startswith("objc["))
    return rc, text


def save(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=1), "utf-8")


def load(path):
    return json.loads(Path(path).read_text("utf-8"))


def tc(s):
    s = float(s)
    return f"{int(s // 60):02d}:{s % 60:05.2f}"
