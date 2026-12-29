# Installation

**English** · [العربية](#العربية)

## Before you start

You need an Apple Silicon Mac with macOS 26.6 or later, Final Cut Pro 13 or later in `/Applications`, Claude Code or Claude Desktop, and Apple's Command Line Tools (`xcode-select --install`).

Check without installing anything:

```bash
./install.sh --check
```

## Install

```bash
git clone https://github.com/salemnxi/FinalCut-AI-Editor.git
cd FinalCut-AI-Editor
./install.sh
```

| Option | Effect |
|---|---|
| `--check` | Checks requirements and stops |
| `--yes` | Does not ask for confirmation |
| `--with-model` | Also downloads the speech model (about 1.6 GB). Later: `sae model --download` |
| `--register-mcp` | Registers the optional Hybrid Mode MCP server in Claude Code. Native Editing Mode does not need it |

### What it creates

| Path | Content |
|---|---|
| `~/.claude/skills/salem-ai-editor` | The skill, and your own `memory/lessons.md` |
| `~/.local/share/salem-ai-editor` | Private Python environment and tools |
| `~/.local/bin/sae` | One command |
| `~/Movies/FinalCut-AI-Editor` | Your work folders and skill backups |

If `uv` or FFmpeg is missing, a private copy is downloaded from its publisher and checked against a fixed SHA-256 value. Python packages come from PyPI, and `fcp-mcp` from one fixed GitHub commit. All are checked against the hashes in `requirements.lock`.

## Permissions

1. Start a new Claude Code session, or a local Code session in Claude Desktop, and type `/salem-ai-editor`.
2. Turn on Computer Use when Claude asks for it.
3. In System Settings › Privacy & Security, allow Screen Recording and Accessibility for the app that runs Claude. Restart that app if macOS asks.
4. Approve access to Final Cut Pro. You are asked again in every session, by design.

## Update

```bash
git pull
./install.sh
```

Your lessons are kept, and the previous skill is saved in `~/Movies/FinalCut-AI-Editor/Skill-Backups`.

## Uninstall

```bash
./uninstall.sh
```

This removes the three paths created by the installer. It does not touch libraries, projects, media, backups, other skills or Claude settings. Your lessons are saved first. The speech model stays in the shared Hugging Face cache, `~/.cache/huggingface`, because other programs may use it.

## Problems

| Message | What to do |
|---|---|
| `Command Line Tools are missing` | Run `xcode-select --install`, then install again |
| `has no fcptool` | Update Final Cut Pro to version 13 or later |
| `belongs to another program` | Another `sae` command exists in `~/.local/bin`. Rename it first |
| The skill does not appear | Start a new session; sessions already open do not reload skills |
| Claude cannot see Final Cut Pro | Check the permissions above |
| Something else | Run `sae doctor` |

<div dir="rtl">

## العربية

### قبل البدء

تحتاج جهاز Mac بمعالج Apple Silicon ونظام macOS 26.6 أو أحدث، وFinal Cut Pro 13 أو أحدث داخل `/Applications`، وClaude Code أو Claude Desktop، وأدوات أوامر Apple ‏(`xcode-select --install`). للفحص دون تثبيت أي شيء: ‏`./install.sh --check`.

### التثبيت

</div>

```bash
git clone https://github.com/salemnxi/FinalCut-AI-Editor.git
cd FinalCut-AI-Editor
./install.sh
```

<div dir="rtl">

| الخيار | الأثر |
|---|---|
| `--check` | يفحص المتطلبات ويتوقف |
| `--yes` | لا يطلب التأكيد |
| `--with-model` | ينزّل نموذج التفريغ أيضاً (نحو 1.6 GB). ولاحقاً: `sae model --download` |
| `--register-mcp` | يسجّل خادم MCP الاختياري للوضع الهجين. الوضع المباشر لا يحتاجه |

ينشئ المثبّت: السكيل في `~/.claude/skills/salem-ai-editor`، والبيئة الخاصة في `~/.local/share/salem-ai-editor`، والأمر `~/.local/bin/sae`. وتُحفظ مجلدات العمل والنسخ الاحتياطية للسكيل في `~/Movies/FinalCut-AI-Editor`.

إن لم يجد `uv` أو FFmpeg نزّل نسخة خاصة من ناشرها وتحقق من بصمتها. وتُفحص كل حزم Python ببصمات `requirements.lock`، ومنها `fcp-mcp` المثبّتة على إصدار Git محدد.

### الصلاحيات

1. ابدأ جلسة جديدة في Claude Code أو جلسة Code محلية في Claude Desktop، واكتب `/salem-ai-editor`.
2. فعّل Computer Use عندما يطلبه Claude.
3. من System Settings › Privacy & Security اسمح بـ Screen Recording وAccessibility للتطبيق الذي يشغّل Claude، وأعد تشغيله إن طلب النظام.
4. وافق على الوصول إلى Final Cut Pro. يتكرر الطلب كل جلسة عن قصد.

### التحديث والإزالة

للتحديث: `git pull` ثم `./install.sh`، وتبقى دروسك محفوظة. للإزالة: `./uninstall.sh`. يحذف ما أنشأه المثبّت فقط، ويحفظ دروسك أولاً، ولا يمس المكتبات أو المشاريع أو الوسائط أو السكيلات الأخرى أو إعدادات Claude. ويبقى نموذج التفريغ في `~/.cache/huggingface` لأن برامج أخرى قد تستخدمه.

عند أي مشكلة شغّل `sae doctor`. وإن لم تظهر السكيل فابدأ جلسة جديدة.

</div>
