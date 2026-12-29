# Third-party notices

The original parts of FinalCut AI Editor are Copyright © 2026 SALEM ALAWBATHANI, under the MIT License. Everything below belongs to its own authors.

**None of these components is included in this repository.** The installer downloads them from their publishers to your Mac, where their own licences apply.

## Used directly

| Component | Author | Licence | Use |
|---|---|---|---|
| [fcp-mcp](https://github.com/abdulfatiraziz/fcp-mcp), commit `680c82a` | Abdul Fatir Aziz | MIT | FCPXML timing, media probing and validation; optional MCP server |
| [mlx-whisper](https://github.com/ml-explore/mlx-examples) and [MLX](https://github.com/ml-explore/mlx) | Apple Inc. and contributors | MIT | Transcription on Apple Silicon |
| [Whisper](https://github.com/openai/whisper) large-v3-turbo, converted by [mlx-community](https://huggingface.co/mlx-community/whisper-large-v3-turbo) | OpenAI; conversion by mlx-community | MIT for the OpenAI model; the conversion page states no separate licence | Optional speech model |
| [OpenCV](https://opencv.org), [NumPy](https://numpy.org), [SciPy](https://scipy.org), [Pillow](https://python-pillow.org), [python-soundfile](https://github.com/bastibe/python-soundfile) | Their contributors | See the table below | Picture and sound analysis |
| [FFmpeg](https://ffmpeg.org) 9.1, build by [Martin Riedl](https://ffmpeg.martin-riedl.de) | FFmpeg developers | GPL (this build enables GPL and version 3 components) | Reading media; run as a separate program. Your own FFmpeg is used if you have one |
| [uv](https://github.com/astral-sh/uv) | Astral | MIT or Apache-2.0 | Installs the Python environment |
| [Python](https://www.python.org) 3.12, build by [python-build-standalone](https://github.com/astral-sh/python-build-standalone) | Python Software Foundation and contributors | PSF-2.0 and the licences of bundled libraries | Runs the engine |
| `fcptool`, Vision, AVFoundation, Color Adjustments, Basic Title, system fonts | Apple Inc. | Apple's software licences | Parts of Final Cut Pro and macOS already on your Mac; called, not copied |

Some Python wheels bundle libraries under other licences. In particular, the OpenCV wheel includes FFmpeg libraries and the soundfile wheel includes libsndfile, both under the LGPL.

### fcp-mcp licence

```text
MIT License

Copyright (c) 2026 Abdul Fatir Aziz

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Python packages installed

53 packages, versions fixed in `requirements.lock`. Licences as declared by each package.

| Package | Version | Licence |
|---|---|---|
| annotated-types | 0.9.0 | MIT |
| anyio | 4.16.0 | MIT |
| attrs | 26.1.0 | MIT |
| certifi | 2026.11.20 | MPL-2.0 |
| cffi | 2.1.1 | MIT-0 |
| charset-normalizer | 3.5.3 | MIT |
| click | 8.5.1 | BSD-3-Clause |
| cryptography | 51.0.1 | Apache-2.0 OR BSD-3-Clause |
| fcp-mcp | 0.1.0 | MIT |
| filelock | 4.7.0 | MIT |
| fsspec | 2026.9.0 | BSD-3-Clause |
| h11 | 0.16.0 | MIT |
| hf-xet | 1.8.2 | Apache-2.0 |
| httpcore2 | 2.18.4 | BSD-3-Clause |
| httpx2 | 2.18.4 | BSD-3-Clause AND MIT |
| huggingface_hub | 2.8.0 | Apache-2.0 |
| idna | 3.22 | BSD-3-Clause |
| jsonschema | 4.26.0 | MIT |
| jsonschema-specifications | 2025.9.1 | MIT |
| llvmlite | 0.50.0 | BSD-2-Clause AND Apache-2.0 WITH LLVM-exception |
| mcp | 2.4.1 | MIT |
| mcp-types | 2.4.1 | MIT |
| mlx | 0.33.0 | MIT |
| mlx-metal | 0.33.0 | MIT |
| mlx-whisper | 0.4.3 | MIT |
| more-itertools | 11.2.1 | MIT |
| numba | 0.68.1 | BSD-2-Clause |
| numpy | 2.5.5 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 |
| opencv-python-headless | 5.1.0.95 | Apache-2.0 (packaging scripts: MIT) |
| opentelemetry-api | 1.46.2 | Apache-2.0 |
| packaging | 26.4 | Apache-2.0 OR BSD-2-Clause |
| pillow | 13.0.0 | MIT-CMU |
| pycparser | 3.12 | BSD-3-Clause |
| pydantic | 2.14.4 | MIT |
| pydantic_core | 2.50.5 | MIT |
| PyJWT | 2.15.1 | MIT |
| python-multipart | 0.0.37 | Apache-2.0 |
| PyYAML | 6.0.5 | MIT |
| referencing | 0.37.0 | MIT |
| regex | 2026.12.31 | Apache-2.0 AND CNRI-Python |
| requests | 2.34.2 | Apache-2.0 |
| rpds-py | 2026.12.2 | MIT |
| scipy | 1.18.1 | BSD-3-Clause |
| soundfile | 0.14.0 | BSD-3-Clause |
| sse-starlette | 5.0.0 | BSD-3-Clause |
| starlette | 1.11.2 | BSD-3-Clause |
| tiktoken | 0.14.0 | MIT |
| tqdm | 4.70.2 | MPL-2.0 AND MIT |
| truststore | 0.10.5 | MIT |
| typing-inspection | 0.4.5 | MIT |
| typing_extensions | 4.16.0 | PSF-2.0 |
| urllib3 | 2.8.1 | MIT |
| uvicorn | 0.58.0 | BSD-3-Clause |

## Considered and not used

[fcp-mcp-server](https://github.com/DareDev256/fcp-mcp-server) by DareDev256 (MIT) was used during private development. No part of it is included or installed, because it offers optional bridges that conflict with this project's security rules.

## Trademarks and screenshots

Final Cut Pro, macOS, Apple Silicon and Motion are trademarks of Apple Inc. Claude and Claude Code are trademarks of Anthropic. This project is independent and is not affiliated with, endorsed by or sponsored by Apple Inc. or Anthropic. Screenshots show the Final Cut Pro interface with synthetic footage, only to document how the project is used; a third-party extension button visible in them belongs to its owner.
