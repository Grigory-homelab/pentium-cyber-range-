#!/usr/bin/env python3
"""Lightweight, read-only status dashboard for Pentium Cyber Range."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
import json, os, shutil, time, hmac
from pathlib import Path

HOST = os.getenv("CYBER_RANGE_HOST", "127.0.0.1")
PORT = int(os.getenv("CYBER_RANGE_PORT", "8765"))
TOKEN_FILE = Path(os.getenv("CYBER_RANGE_TOKEN_FILE", "/etc/pentium-cyber-range/token"))

def read_token():
    try:
        return TOKEN_FILE.read_text().strip()
    except OSError:
        return ""

def cpu_load():
    try:
        return [float(x) for x in Path("/proc/loadavg").read_text().split()[:3]]
    except Exception:
        return []

def memory():
    data = {}
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            k, v = line.split(":", 1)
            if k in ("MemTotal", "MemAvailable", "SwapTotal", "SwapFree"):
                data[k] = int(v.strip().split()[0]) * 1024
    except Exception:
        pass
    total, avail = data.get("MemTotal", 0), data.get("MemAvailable", 0)
    return {
        "total_bytes": total,
        "available_bytes": avail,
        "used_percent": round((total-avail)*100/total, 1) if total else None,
        "swap_total_bytes": data.get("SwapTotal", 0),
        "swap_free_bytes": data.get("SwapFree", 0),
    }

def disk():
    u = shutil.disk_usage("/")
    return {"total_bytes": u.total, "used_bytes": u.used, "free_bytes": u.free,
            "used_percent": round(u.used*100/u.total, 1) if u.total else None}

def hostname():
    try:
        return Path("/etc/hostname").read_text().strip()
    except OSError:
        return "unknown"

def uptime_seconds():
    try:
        return float(Path("/proc/uptime").read_text().split()[0])
    except Exception:
        return 0

def snapshot():
    return {
        "hostname": hostname(),
        "timestamp": int(time.time()),
        "uptime_seconds": int(uptime_seconds()),
        "load_average": cpu_load(),
        "memory": memory(),
        "disk_root": disk(),
    }

class Handler(BaseHTTPRequestHandler):
    def authorized(self):
        expected = read_token()
        supplied = self.headers.get("X-Cyber-Token", "")
        return bool(expected) and hmac.compare_digest(supplied, expected)

    def send_json(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/health":
            return self.send_json(200, {"ok": True})
        if not self.authorized():
            return self.send_json(401, {"error": "unauthorized"})
        if path == "/api/status":
            return self.send_json(200, snapshot())
        if path == "/":
            html = PAGE.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(html)
            return
        self.send_json(404, {"error": "not found"})

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args), flush=True)

PAGE = r"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pentium Cyber Range</title>
<style>
:root{color-scheme:dark}body{margin:0;background:#0b1020;color:#e8eefc;font:16px system-ui}
main{max-width:900px;margin:36px auto;padding:0 18px}.muted{color:#91a0bd}
h1{font-size:28px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px}
.card{background:#151e33;border:1px solid #293754;border-radius:12px;padding:18px}
.value{font-size:28px;font-weight:700;margin:8px 0}.bar{height:8px;background:#293754;border-radius:8px;overflow:hidden}
.bar i{display:block;height:100%;background:#56b6c2;width:0}input,button{padding:12px;border-radius:8px;border:1px solid #405170;background:#111a2c;color:#fff}
button{cursor:pointer;background:#245b78}form{display:flex;gap:8px;flex-wrap:wrap;margin:20px 0}
</style></head><body><main>
<h1>⬡ Pentium Cyber Range</h1><p class="muted" id="host">Подключение к серверу…</p>
<form id="auth"><input id="token" type="password" placeholder="API token" autocomplete="current-password" required><button>Подключиться</button></form>
<div class="grid">
<div class="card"><div class="muted">CPU load average</div><div class="value" id="cpu">—</div><div class="muted">1 / 5 / 15 минут</div></div>
<div class="card"><div class="muted">ОЗУ</div><div class="value" id="ram">—</div><div class="bar"><i id="rambar"></i></div></div>
<div class="card"><div class="muted">Корневой диск</div><div class="value" id="disk">—</div><div class="bar"><i id="diskbar"></i></div></div>
<div class="card"><div class="muted">Время работы</div><div class="value" id="uptime">—</div><div class="muted">без перезагрузки</div></div>
</div><p class="muted" id="updated">Введите токен для загрузки показателей.</p>
</main><script>
const $=id=>document.getElementById(id); let token=localStorage.getItem("cyberToken")||"";
$("token").value=token;
$("auth").addEventListener("submit",e=>{e.preventDefault();token=$("token").value;localStorage.setItem("cyberToken",token);refresh();});
function fmt(b){return (b/1073741824).toFixed(2)+" GiB"}
function duration(s){let d=Math.floor(s/86400),h=Math.floor(s%86400/3600),m=Math.floor(s%3600/60);return `${d}д ${h}ч ${m}м`}
async function refresh(){if(!token)return;try{
 const r=await fetch("/api/status",{headers:{"X-Cyber-Token":token},cache:"no-store"});
 if(!r.ok)throw Error(r.status===401?"Неверный токен":"HTTP "+r.status);
 const x=await r.json();$("host").textContent=x.hostname;
 $("cpu").textContent=x.load_average.join(" / ");
 $("ram").textContent=x.memory.used_percent+"% · "+fmt(x.memory.total_bytes-x.memory.available_bytes)+" / "+fmt(x.memory.total_bytes);
 $("rambar").style.width=x.memory.used_percent+"%";
 $("disk").textContent=x.disk_root.used_percent+"% · "+fmt(x.disk_root.used_bytes)+" / "+fmt(x.disk_root.total_bytes);
 $("diskbar").style.width=x.disk_root.used_percent+"%";
 $("uptime").textContent=duration(x.uptime_seconds);
 $("updated").textContent="Обновлено: "+new Date(x.timestamp*1000).toLocaleString();
 }catch(e){$("updated").textContent="Ошибка: "+e.message;}}
refresh();setInterval(refresh,10000);
</script></body></html>"""

if __name__ == "__main__":
    if not read_token():
        raise SystemExit("Token missing. Run install.sh first.")
    print(f"Cyber Range dashboard listening on http://{HOST}:{PORT}", flush=True)
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
