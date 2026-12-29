"""Run with the installed environment after setup."""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import subprocess
import imageio_ffmpeg
from engine import render

with TemporaryDirectory() as temp:
    output = Path(temp)
    marks = render("One short line.\nA second line.", "bf_emma", .94, .5,
                   .001, output, lambda i,n: print(i,n), Event())
    assert len(marks) == 3 and marks[-1] > 1
    for ext in ("mp3", "m4b"):
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-xerror",
                        "-i", str(output / ("Reading." + ext)), "-f", "null", "-"], check=True)
print("Both formats decoded successfully.")
