# Third-party software and voice assets

The MIT license in this repository covers original Narrator code. Setup downloads separate components, each under its own terms. The ZIP contains the launcher and source, with no model weights, audio libraries or Python runtime bundled.

| Component | Role and upstream terms |
| --- | --- |
| [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) | Speech model (Apache 2.0). [ONNX model and voice files](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) |
| [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) | Python interface (MIT) |
| [ONNX Runtime](https://github.com/microsoft/onnxruntime) and [NumPy](https://numpy.org/) | Inference (MIT) and audio arrays (BSD) |
| [phonemizer-fork](https://pypi.org/project/phonemizer-fork/) and [eSpeak NG](https://github.com/espeak-ng/espeak-ng) via [espeakng-loader](https://pypi.org/project/espeakng-loader/) | Pronunciation processing. Includes GPL software. |
| [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg) and [FFmpeg](https://ffmpeg.org/legal.html) | Encoding. The wrapper uses BSD terms. FFmpeg terms depend on the build. |
| [uv](https://github.com/astral-sh/uv) and [Python](https://docs.python.org/3/license.html) | Local environment setup and interpreter |

Review installed license files before redistributing a configured application, including any GPL dependencies. Share the original setup ZIP rather than a copy of your working folder.
