# Contributing

Thank you for helping. Issues and pull requests are welcome in English or Arabic.

## Rules of the project
1. Native Editing Mode stays the default. FCPXML stays behind the user's agreement.
2. Nothing may patch, inject into or re-sign Final Cut Pro, or weaken macOS protections.
3. Source footage is read-only, and no footage may be sent to an outside service without the user's agreement.
4. Do not describe a feature as working unless you ran it. State the versions you used.
5. Keep it light: no background services, no automatic model download, no dependency without a clear need.

## Reporting a problem
Include the output of `sae doctor`, your macOS, Final Cut Pro and Claude versions, the interface language, and the steps. Do not attach private footage, libraries or screenshots that show personal data.

## Changing the code
```bash
tests/install_test.sh /tmp/sae-home          # install, update and uninstall in an isolated home
tests/engine_test.sh /tmp/sae-engine         # engine, through Apple's fcptool; needs the speech model
~/.local/share/salem-ai-editor/venv/bin/python -B tests/test_readback.py
```
All tests use synthetic footage. If you change a dependency, run `tests/lock.sh`.

New control recipes for Final Cut Pro go in `skill/salem-ai-editor/references/native-control.md`, with the version and interface language you tested.

By contributing you agree that your work is released under the MIT License.
