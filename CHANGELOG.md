# Changelog

## 1.0.0 — 2026-12-29

First public release.

### Added
- `/salem-ai-editor` skill with Native Editing Mode as the default, 12 production roles and tested Final Cut Pro control recipes.
- `sae` engine: analysis, optional transcription, paper edits, backup, readback, sound effects, preview and quality checks.
- Hybrid Mode (FCPXML), locked until the user agrees.
- Installer and uninstaller at user level, with checksums, backups and an isolated test.
- English and Arabic documentation.

### Changed from the private development version
- No fixed user paths. Work goes to `~/Movies/FinalCut-AI-Editor`.
- PyTorch is no longer installed, which saves about 540 MB.
- One of the two external MCP projects was dropped because it includes optional tools this project forbids.
- The speech model is downloaded only on request.

### Fixed
- `sae readback` reported untouched projects as changed, because Final Cut Pro renumbers identifiers and reorders markers on every export.
