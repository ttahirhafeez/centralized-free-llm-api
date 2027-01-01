"""OpenAI-compatible free-LLM router skeleton. Bring your own keys via env."""
import json, os, time, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer
REG=json.load(open(os.path.join(os.path.dirname(__file__),"..","registry","providers.json")))["providers"]
class Quota:
    def __init__(self): self.used={}; self.health={}
    def record(self,name,ok,tokens=0):
        self.used[name]=self.used.get(name,0)+tokens
        h=self.health.setdefault(name,{"ok":0,"fail":0,"last":None})
        h["ok" if ok else "fail"]+=1; h["last"]=time.time()
    def snapshot(self): return {"usage_tokens":self.used,"health":self.health}
QUOTA=Quota(); LEDGER=[]
def candidates(model):
    out=[]
    for p in REG:
        if not p.get("base_url"): continue
        if model!="auto" and model not in (p.get("models") or []): continue
        if p.get("keyless") or os.environ.get(p["env_key"]): out.append(p)
    return out
def call_provider(p,payload,mock=None):
    if mock is not None: return mock(p,payload)
    if os.environ.get("MOCK_PROVIDERS")=="1":
        if "fail" in p["name"].lower(): raise RuntimeError("mock failure")
        return {"id":"mock","object":"chat.completion","model":payload.get("model","auto"),
                "choices":[{"message":{"role":"assistant","content":f"Hello from {p['name']} (mock)"}}],
                "usage":{"total_tokens":10}}
    req=urllib.request.Request(p["base_url"].rstrip("/")+"/chat/completions",
        data=json.dumps(payload).encode(),headers={"Content-Type":"application/json",
        **({"Authorization":"Bearer "+os.environ[p["env_key"]]} if os.environ.get(p["env_key"]) else {})})
    with urllib.request.urlopen(req,timeout=60) as r: return json.load(r)
def chat(payload,mock=None,providers=None):
    model=payload.get("model","auto"); errors=[]
    pool=providers if providers is not None else candidates(model)
    for p in pool:
        try:
            body=dict(payload)
            if model=="auto" and p.get("models"): body["model"]=p["models"][0]
            resp=call_provider(p,body,mock=mock)
            QUOTA.record(p["name"],True,(resp.get("usage") or {}).get("total_tokens",0))
            LEDGER.append({"provider":p["name"],"ok":True,"ts":time.time()})
            resp["provider"]=p["name"]; return resp
        except Exception as e:
            QUOTA.record(p["name"],False); LEDGER.append({"provider":p["name"],"ok":False,"error":str(e)[:200],"ts":time.time()})
            errors.append(f"{p['name']}: {e}")
    raise RuntimeError("all free providers unavailable: "+"; ".join(errors[:5]))
class H(BaseHTTPRequestHandler):
    def _json(self,code,obj):
        b=json.dumps(obj).encode(); self.send_response(code)
        self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path=="/health": self._json(200,{"status":"ok",**QUOTA.snapshot()})
        elif self.path=="/v1/models": self._json(200,{"object":"list","data":[{"id":"auto"}]+[{"id":m} for p in REG for m in (p.get("models") or [])]})
        elif self.path=="/v1/providers": self._json(200,{"providers":[{"name":p["name"],"keyless":p["keyless"],"configured":bool(os.environ.get(p["env_key"]))} for p in REG]})
        else: self._json(404,{"error":"not found"})
    def do_POST(self):
        if self.path!="/v1/chat/completions": return self._json(404,{"error":"not found"})
        payload=json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))) or b"{}")
        try: self._json(200,chat(payload))
        except Exception as e: self._json(503,{"error":str(e)})
    def log_message(self,*a): pass
if __name__=="__main__":
    port=int(os.environ.get("PORT","3001")); print(f"router on :{port} (mock={os.environ.get('MOCK_PROVIDERS')})")
    HTTPServer(("127.0.0.1",port),H).serve_forever()
