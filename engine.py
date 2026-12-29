import os, re, wave, subprocess, time, tempfile
from pathlib import Path
import numpy as np
import imageio_ffmpeg
from kokoro_onnx import Kokoro
model=None
def split(text):
    for p in text.splitlines():
        p=p.strip()
        while len(p)>320:
            i=max(p.rfind(c,0,319) for c in ('. ','? ','! '))
            if i<80: i=p.rfind(' ',0,319)
            if i<1: i=318
            yield p[:i+1].strip(),False
            p=p[i+1:].strip()
        if p: yield p,True

def render(text,voice,speed,pause,minutes,folder,progress,stop):
    global model
    if model is None:
        model=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
    chunks=list(split(text))
    rate=24000
    marks=[0]
    total=0
    with tempfile.TemporaryDirectory() as d:
        wav=Path(d)/'voice.wav'
        with wave.open(str(wav),'wb') as f:
            f.setparams((1,2,rate,0,'NONE','NONE'))
            for i,(p,end) in enumerate(chunks):
                if stop.is_set(): raise InterruptedError()
                progress(i,len(chunks))
                if not any(c.isalnum() for c in p): continue
                if total-marks[-1]>=minutes*60 and minutes: marks.append(total)
                a,sr=model.create(p,voice=voice,speed=speed,lang='en-gb')
                if sr!=rate: raise ValueError('Unexpected sampling rate')
                gap=int(rate*(pause if end else .16))
                f.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes()+bytes(gap*2))
                total+=(len(a)+gap)/rate
        if not total: raise ValueError('Enter some words first.')
        progress(len(chunks),len(chunks))
        marks.append(total)
        meta=Path(d)/'chapters.txt'
        meta.write_text(';FFMETADATA1\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(a*1000)}\nEND={round(b*1000)}\ntitle=Chapter {i+1}\n' for i,(a,b) in enumerate(zip(marks,marks[1:]))))
        folder.mkdir(parents=True,exist_ok=True)
        for ext in (['mp3','m4b'] if minutes else ['mp3']):
            if stop.is_set(): raise InterruptedError()
            args=['-c:a','libmp3lame'] if ext=='mp3' else ['-i',str(meta),'-map','0:a','-map_chapters','1','-c:a','aac','-f','ipod']
            subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-i',str(wav),*args,'-b:a','96k',str(folder/('Reading.'+ext))],check=True)
    return marks
