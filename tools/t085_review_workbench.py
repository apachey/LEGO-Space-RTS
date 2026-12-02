#!/usr/bin/env python3
"""One local T085 design review, standard library only; immutable human journal.

User launcher opens browser; automated tests use --no-browser. No game is launched.
"""
import argparse
import hashlib
import json
import os
import secrets
import subprocess
import threading
import webbrowser
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT/'Docs/Development/M85InfrastructureDesign'
JOURNAL=ROOT/'Artifacts/T085-Design-Batch-2026-10-12/director-review.jsonl'

class Journal:
    def __init__(self,path,batch):
        self.path=Path(path);self.lock=threading.RLock()
        self.versions={p['identity']['stableId']:p['designVersion'] for p in batch['assets']}
    def events(self):
        with self.lock:
            if not self.path.exists():return []
            # Never truncate/repair a corrupt historical receipt silently.
            return [json.loads(s) for s in self.path.read_text().splitlines() if s.strip()]
    def summary(self):
        latest={};events=self.events()
        for event in events:
            k=event['stableId']+'@'+event['designVersion'];old=latest.get(k,{})
            latest[k]=dict(old,comment=event['comment'],savedAt=event['savedAt'])
            if event['decision'] is not None:latest[k]['decision']=event['decision']
        return {'latest':latest,'eventCount':len(events)}
    def record(self,value):
        if set(value)!={'stableId','designVersion','decision','comment'}:raise ValueError('Invalid receipt fields')
        key=value['stableId']
        if self.versions.get(key)!=value['designVersion']:raise ValueError('Unknown object or stale design version')
        if value['decision'] not in (None,'ACCEPT','PROBLEM'):raise ValueError('Invalid director decision')
        if not isinstance(value['comment'],str) or len(value['comment'])>20000:raise ValueError('Invalid comment')
        with self.lock:
            self.events() # Verify old history before append.
            event=dict(value,savedAt=datetime.now(timezone.utc).isoformat(),scope='T085_DESIGN_ONLY',productionAuthorized=False)
            self.path.parent.mkdir(parents=True,exist_ok=True)
            with self.path.open('a',encoding='utf-8') as f:
                f.write(json.dumps(event,ensure_ascii=False)+'\n');f.flush();os.fsync(f.fileno())
            return self.summary()

def make_server(batch,journal,port=0):
    token=secrets.token_urlsafe(32)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def send(self,body,status=200,mime='application/json; charset=utf-8'):
            if not isinstance(body,bytes):body=json.dumps(body,ensure_ascii=False).encode()
            self.send_response(status);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(body)))
            self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.end_headers();self.wfile.write(body)
        def valid_host(self):
            return self.headers.get('Host')==f'127.0.0.1:{self.server.server_port}'
        def do_GET(self):
            if not self.valid_host():return self.send({'error':'Invalid Host'},403)
            path=urlsplit(self.path).path
            if path=='/api/batch':return self.send(batch)
            if path=='/api/receipts':return self.send(journal.summary())
            if path=='/api/export':return self.send({'task':'T085','events':journal.events(),'currentVersions':journal.versions})
            if path=='/':
                page=(PACKAGE/'review.html').read_text().replace('<script>','<script>window.T085_TOKEN='+json.dumps(token)+';',1)
                return self.send(page.encode(),mime='text/html; charset=utf-8')
            if path.startswith('/asset/'):
                file=(ROOT/unquote(path.removeprefix('/asset/'))).resolve()
                if not file.is_relative_to(ROOT) or not file.is_file():return self.send({'error':'Missing asset'},404)
                # Only referenced review/source files or proposal-owned package files.
                allowed={ROOT/p['t082Packet'] for p in batch['assets']}
                allowed.update(ROOT/v['file'] for p in batch['assets'] for v in p['visualReferences'])
                if not file.is_relative_to(PACKAGE) and file not in allowed:return self.send({'error':'Not a review asset'},403)
                mime={'.png':'image/png','.jpg':'image/jpeg','.svg':'image/svg+xml','.html':'text/html; charset=utf-8','.json':'application/json; charset=utf-8','.md':'text/plain; charset=utf-8'}.get(file.suffix)
                if not mime:return self.send({'error':'Unsupported file'},403)
                return self.send(file.read_bytes(),mime=mime)
            return self.send({'error':'Not found'},404)
        def do_POST(self):
            if not self.valid_host():return self.send({'error':'Invalid Host'},403)
            origin=self.headers.get('Origin')
            expected=f'http://127.0.0.1:{self.server.server_port}'
            if origin not in (None,expected) or self.headers.get('X-T085-Token')!=token:return self.send({'error':'Invalid review origin/token'},403)
            if self.path!='/api/record' or self.headers.get('Content-Type')!='application/json':return self.send({'error':'Invalid request'},400)
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=100000:raise ValueError('Invalid body length')
                value=json.loads(self.rfile.read(length));return self.send(journal.record(value))
            except (ValueError,TypeError,KeyError) as e:return self.send({'error':str(e)},400)
    return ThreadingHTTPServer(('127.0.0.1',port),Handler)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--no-browser',action='store_true');parser.add_argument('--port',type=int,default=0);args=parser.parse_args()
    subprocess.run(['python3','-B',str(ROOT/'tools/Validation/validate_t085_design_batch.py')],cwd=ROOT,check=True)
    batch=json.loads((PACKAGE/'registry.json').read_text());journal=Journal(JOURNAL,batch);journal.events()
    server=make_server(batch,journal,args.port);url=f'http://127.0.0.1:{server.server_port}/'
    print('T085 · 31 designs · '+url,flush=True)
    if not args.no_browser:webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()

if __name__=='__main__':main()
