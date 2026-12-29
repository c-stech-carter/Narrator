# Narrator

**[Conheça o Narrador, a versão em português do Brasil](https://github.com/c-stech-carter/Narrador)**  
[View Narrador in Brazilian Portuguese](https://github.com/c-stech-carter/Narrador)

Offline audiobook narration with Kokoro TTS

Turn plain text into MP3 and chaptered M4B audiobooks with four British English voices. Narrator runs a Python server on your PC and opens the editor in your browser.
[Download Narrator for Windows x64](https://github.com/c-stech-carter/Narrator/raw/refs/heads/main/Narrator-Windows.zip) · First launch requires internet.

![Narrator editor with British voices and playback controls](docs/narrator.png)


## Pronunciation

Narrator may mispronounce some words, especially names of people and places. Before recording the full text, select a sentence containing the name and click **Preview selection or opening**. If it sounds wrong, try spelling the name the way it sounds in a copy of your text and preview it again.

## Getting started

1. Extract the entire ZIP into a short writable path in your home folder.
   Keep the folder there after setup. Double-click Start.cmd.
2. First run needs internet to download uv, Python 3.12, libraries, Kokoro
   and voices. Allow a few GB free for installation and rendering.
   Downloads come from GitHub and PyPI. The launcher checks SHA-256
   hashes of uv and both voice assets. No system Python is required.
3. Keep the console open. If the browser doesn't open automatically,
   copy the local address displayed there. Close the console to quit.
4. First Reading is preloaded. Replace it by pasting, or open UTF-8 text.
   For Google Docs, use File > Download > Plain text. Save any edits
   before closing or reloading the tab. Text is not autosaved.
5. Preview reads the opening sentence of the selection or document
   (up to 300 characters). Select a passage to skip the title.
   Each new line adds a paragraph pause. Remove hard line wraps.
6. Create MP3 + M4B renders both locally on the CPU. Long readings take
   time. Keep the PC awake. Cancel takes effect between passages.
   Recordings opens the current output folder. Each completed book has
   a dated folder inside Recordings. The Preview folder is reused.
7. Press Play, drag the timeline or jump 15 seconds. Chapter jumps are
   approximate. For listening later, open the M4B in a chapter-aware
   audiobook player that remembers position. MP3 is a single track.
   The app reloads the last completed full recording on startup.
   It saves your place on pause and about every five seconds during
   playback in Recordings/last.json. Avoid sharing the folder with other users
   if your recordings or texts are private.

Troubleshooting
If setup is interrupted, reconnect and launch again. If you move the
app, extract a fresh copy and copy your recordings separately.
For DLL load errors check the Microsoft Visual C++ x64 runtime:
https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist
This source distribution uses third-party downloads at setup.
https://github.com/astral-sh/uv
https://github.com/thewh1teagle/kokoro-onnx
https://huggingface.co/hexgrad/Kokoro-82M
https://github.com/imageio/imageio-ffmpeg

## Testing status

The engine and playback controls have been exercised on Linux with Chromium. The [Windows test](https://github.com/c-stech-carter/Narrator/actions/runs/52422837523) passed setup and MP3 and M4B generation from the extracted ZIP. Interactive Windows playback remains untested.

## Checking an installation

In a Command Prompt in the extracted folder, run `Start.cmd --smoke`. This installs missing components, synthesizes two short passages with Emma, decodes both audio formats and removes the temporary recordings.

## License and credits

Narrator's original code uses the [MIT license](LICENSE). See [third-party acknowledgments](THIRD_PARTY.md) for the model, runtime and libraries.
