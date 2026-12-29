# Security

## Reporting
Please do not open a public issue for a security problem. Use **Security › Report a vulnerability** on the GitHub page of this repository. Supported version: 1.0.x.

## What the project does and does not do
- It installs at user level. No `sudo`, no background services, no login items.
- It never patches, injects into or re-signs Final Cut Pro, and never disables SIP, Gatekeeper or other macOS protections.
- **Computer Use needs your approval in each session**, for each app. The skill tells Claude not to work around a refusal.
- No MCP server is registered unless you pass `--register-mcp`. That optional server (`fcp-mcp`) can control Final Cut Pro through Apple Events and keystrokes, and macOS asks for Automation permission.
- The `sae` tools do not use the network, except `sae model --download`, which you run yourself. The installer downloads from GitHub, PyPI, Hugging Face (with `--with-model`) and, only if FFmpeg is missing, ffmpeg.martin-riedl.de.
- Files downloaded directly are checked against fixed SHA-256 values. Python packages, and `fcp-mcp` from one fixed GitHub commit, are checked against the hashes in `requirements.lock`.

## Risks you should know
- Claude can make mistakes. Keep backups; the skill makes one before editing, but it does not replace yours.
- Screenshots, contact sheets and transcripts that Claude opens are sent to Claude. Close private projects before a session.
- Text inside footage or project names could try to instruct Claude. The skill tells Claude to treat it as content, which reduces this risk but does not remove it. Review the work before publishing.
- `fcp-mcp` and other dependencies are written by others. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
