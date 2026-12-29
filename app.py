from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import threading,webbrowser,json,secrets,re,os,time,sys,traceback
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
from engine import render
token=secrets.token_urlsafe()
root=Path('Recordings')
status={'busy':False,'message':'Ready','percent':0}
saved=root/'last.json'
def remember():
    temporary=saved.with_suffix('.tmp')
    temporary.write_text(json.dumps({k:status[k] for k in ('path','marks','position')}))
    temporary.replace(saved)
if saved.exists():
    try:
        last=json.loads(saved.read_text())
        folder=Path(last['path'])
        if folder.resolve().parent==root.resolve() and (folder/'Reading.mp3').is_file():
            status.update(path=str(folder),marks=last['marks'],position=last['position'],preview=False,message='Last recording loaded')
    except (ValueError,KeyError,OSError,TypeError): pass
stop=threading.Event()
lock=threading.Lock()

def work(data):
    try:
        preview=data['preview']
        body=data['body'].strip()
        if preview: body=re.split(r'(?<=[.?!])\s+',body[:300])[0]
        label=re.sub('[^a-zA-Z0-9 _-]','',data['title']).strip()[:60] or 'Essay'
        folder=root/(time.strftime('%Y%m%d-%H%M%S')+' '+label+' '+secrets.token_hex(2))
        if preview: folder=root/'Preview'
        def report(i,n):
            status.update(percent=int(i*100/n),message=f'Reading passage {i+1} of {n}' if i<n else 'Encoding audio')
        voice=data['voice']
        assert voice in ['bf_emma','bf_isabella','bf_alice','bf_lily']
        marks=render(body,voice,max(.7,min(1.3,float(data['speed']))),max(0,min(3,float(data['pause']))),0 if preview else max(1,min(30,int(data['minutes']))),folder,report,stop)
        status.update(message='Preview ready' if preview else 'Saved in Recordings',marks=marks,path=str(folder),preview=preview,position=0)
        if not preview: remember()
    except InterruptedError:
        status.update(message='Cancelled')
    except Exception as e:
        traceback.print_exc()
        status.update(message=str(e) or 'Check the console for details')
    finally: status.update(busy=False)

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_GET(self):
        path=self.path.split('?')[0]
        if self.headers.get('Host')!=host: return self.send_error(403)
        if path=='/': return self.send(Path('index.html').read_bytes().replace(b'@TOKEN@',token.encode()),'text/html; charset=utf-8')
        if path=='/essay': return self.send(Path('First Reading.txt').read_bytes(),'text/plain; charset=utf-8')
        if path=='/state': return self.send(json.dumps(status).encode(),'application/json')
        if path=='/audio' and status.get('path'):
            return self.send((Path(status['path'])/'Reading.mp3').read_bytes(),'audio/mpeg')
        self.send_error(404)
    def send(self,b,t):
        self.send_response(200)
        self.send_header('Content-Type',t)
        self.send_header('Content-Length',str(len(b)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(b)
    def do_POST(self):
        if self.headers.get('X-Token')!=token or self.headers.get('Host')!=host: return self.send_error(403)
        if self.path=='/stop': stop.set()
        elif self.path=='/position':
            data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            with lock:
                if not status['busy'] and status.get('preview') is False and data['path']==status['path']:
                    status['position']=float(data['time'])
                    remember()
        elif self.path=='/folder':
            root.mkdir(exist_ok=True)
            os.startfile(Path(status.get('path',root)).resolve())
        elif self.path=='/start':
            with lock:
                if status['busy']: return self.send_error(409)
                data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                stop.clear()
                status.clear()
                status.update(busy=True,message='Preparing voice',percent=0)
                threading.Thread(target=work,args=(data,),daemon=True).start()
        else: return self.send_error(404)
        self.send(b'ok','text/plain')
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
host='127.0.0.1:'+str(server.server_port)
url='http://'+host+'/'
print('Open',url,'in your browser. Keep this window open while using Narrator.',flush=True)
if '--test' not in sys.argv: webbrowser.open(url)
server.serve_forever()
