#!/usr/bin/env python3
"""SignBridge: sign language video -> text, powered by Sign-Speak API.
Run: SIGN_SPEAK_API_KEY=s8k_sk_... python3 app.py  then open http://localhost:8000
"""
import json, os, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer

API = "https://api.sign-speak.com/v1"
KEY = os.environ.get("SIGN_SPEAK_API_KEY", "")

def api(method, path, body=None):
    req = urllib.request.Request(API + path,
        data=json.dumps(body).encode() if body else None, method=method,
        headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SignBridge — Sign to Text</title>
<style>body{font-family:system-ui;max-width:720px;margin:40px auto;padding:0 16px;background:#0f1420;color:#eef}
input,button,select{font-size:16px;padding:12px;border-radius:10px;border:1px solid #334}
input{width:100%;box-sizing:border-box;background:#182036;color:#eef}
button{background:#4f7cff;color:#fff;border:0;cursor:pointer;margin-top:12px}
#out{font-size:28px;line-height:1.4;background:#182036;border-radius:14px;padding:20px;margin-top:20px;min-height:80px}
small{color:#9ab}</style></head><body>
<h1>🤟 SignBridge</h1>
<p>Paste a link to a sign language video. We translate it to text you can show or copy —
for Deaf people at a clinic, a counter, or anywhere typing is too slow.</p>
<input id="url" placeholder="https://example.com/signing.mp4">
<button onclick="go()">Translate</button>
<button onclick="demo()">Try the demo video</button>
<div id="out">Your translation will appear here.</div>
<button onclick="navigator.clipboard.writeText(document.getElementById('out').innerText)">Copy text</button>
<p><small>Powered by Sign-Speak IRIS 5 (iris.5.glance). Built for the IRIS 5 Hackathon.</small></p>
<script>
async function go(){const u=document.getElementById('url').value.trim();if(!u)return;
 const out=document.getElementById('out');out.textContent='Translating…';
 let r=await fetch('/translate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({url:u})});
 let j=await r.json();if(!j.id){out.textContent='Error: '+JSON.stringify(j);return}
 while(true){await new Promise(s=>setTimeout(s,4000));
  let s=await (await fetch('/status?id='+j.id)).json();
  if(s.status==='completed'){out.textContent=s.text||'(no text)';break}
  if(s.status==='failed'){out.textContent='Failed: '+JSON.stringify(s.error);break}
  out.textContent='Translating… ('+s.status+')'}}
function demo(){document.getElementById('url').value='https://www.sign-speak.com/landing/signcaption-demo.mp4';go()}
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def _json(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path.startswith("/status"):
            tid = self.path.split("id=")[-1]
            code, body = api("GET", "/sign/translations/" + tid)
            self._json(code, body)
        else:
            b = PAGE.encode()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(n) or b"{}")
        code, body = api("POST", "/sign/translations",
                         {"model": "iris.5.glance", "input": {"url": data.get("url", "")}})
        self._json(code, body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    print("SignBridge on http://localhost:8000")
    HTTPServer(("0.0.0.0", 8000), H).serve_forever()
