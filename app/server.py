#!/usr/bin/env python3
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
import json,os,hmac,shutil,subprocess,time,hashlib
TOKEN=Path('/etc/pentium-cyber-range/token')
ROOT=Path('/opt/pentium-cyber-range')
COMPOSE=['docker','compose','-f',str(ROOT/'docker-compose.yml')]
LABS={'dvwa':{'port':8081,'url':'http://127.0.0.1:8081','memory':'512 MB'},'juice-shop':{'port':8082,'url':'http://127.0.0.1:8082','memory':'768 MB'},'webgoat':{'port':8083,'url':'http://127.0.0.1:8083','memory':'1 GB'}}
MISSIONS=[{'id':'PCR-001','title':'Инвентаризация Linux','track':'Linux','level':'Начальный','goal':'Собери сведения о системе, CPU, RAM, дисках и службах.'},{'id':'PCR-002','title':'Локальная сетевая разведка','track':'Red Team','level':'Начальный','goal':'Проверь только порты собственных лабораторий на 127.0.0.1.'},{'id':'PCR-003','title':'HTTP security headers','track':'AppSec','level':'Начальный','goal':'Изучи заголовки ответа учебного веб-приложения.'},{'id':'PCR-004','title':'Анализ журналов','track':'Blue Team','level':'Средний','goal':'Найди ошибки службы и составь временную шкалу.'},{'id':'PCR-005','title':'Хеширование доказательств','track':'Forensics','level':'Средний','goal':'Вычисли SHA-256 учебного файла и зафиксируй источник.'}]
def auth(h):
 try:return hmac.compare_digest(h.headers.get('X-Cyber-Token',''),TOKEN.read_text().strip())
 except OSError:return False
def cmd(args):
 try:
  p=subprocess.run(args,cwd=ROOT,capture_output=True,text=True,timeout=120)
  return {'ok':p.returncode==0,'output':(p.stdout+p.stderr)[-3000:]}
 except Exception as e:return {'ok':False,'output':str(e)}
def status():
 m={}
 try:
  for line in Path('/proc/meminfo').read_text().splitlines():
   k,v=line.split(':',1)
   if k in ('MemTotal','MemAvailable','SwapTotal','SwapFree'):m[k]=int(v.split()[0])*1024
 except Exception:pass
 d=shutil.disk_usage('/')
 try:l=[float(x) for x in Path('/proc/loadavg').read_text().split()[:3]]
 except Exception:l=[]
 try:u=int(float(Path('/proc/uptime').read_text().split()[0]))
 except Exception:u=0
 t=m.get('MemTotal',0);a=m.get('MemAvailable',0)
 return {'hostname':os.uname().nodename,'load':l,'ram_total':t,'ram_available':a,'ram_percent':round((t-a)*100/t,1) if t else 0,'swap_total':m.get('SwapTotal',0),'swap_free':m.get('SwapFree',0),'disk_total':d.total,'disk_used':d.used,'disk_percent':round(d.used*100/d.total,1),'uptime':u,'time':int(time.time())}
PAGE="""<!doctype html><html lang=ru><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'><title>Pentium Cyber Range</title><style>body{margin:0;background:#0a1020;color:#e8eefc;font:15px system-ui}main{max-width:950px;margin:28px auto;padding:0 16px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}.card{background:#141e33;border:1px solid #293954;border-radius:12px;padding:17px;margin:12px 0}.v{font-size:24px;font-weight:bold}.muted{color:#94a3bd}button,input{padding:10px;border-radius:8px;border:1px solid #405170;background:#1c3652;color:white}button{cursor:pointer;margin:4px}.row{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}a{color:#72cbd7}pre{white-space:pre-wrap}</style><main><h1>⬡ Pentium Cyber Range</h1><p id=host class=muted>Control Center</p><section id=login class=card><input id=key type=password placeholder='API token'><button onclick=connect()>Войти</button></section><section id=app hidden><div class=grid><div class=card>CPU load<div class=v id=cpu>—</div></div><div class=card>RAM<div class=v id=ram>—</div></div><div class=card>Disk<div class=v id=disk>—</div></div><div class=card>Uptime<div class=v id=up>—</div></div></div><div class=card><h2>Lab Manager</h2><p class=muted>Запускай только одну лабораторию одновременно на сервере с 4 GB RAM.</p><div class=row><b>DVWA · localhost:8081</b><div><button onclick="lab('dvwa','start')">Старт</button><button onclick="lab('dvwa','stop')">Стоп</button><a href='http://127.0.0.1:8081'>Открыть</a></div></div><hr><div class=row><b>OWASP Juice Shop · localhost:8082</b><div><button onclick="lab('juice-shop','start')">Старт</button><button onclick="lab('juice-shop','stop')">Стоп</button><a href='http://127.0.0.1:8082'>Открыть</a></div></div><hr><div class=row><b>OWASP WebGoat · localhost:8083</b><div><button onclick="lab('webgoat','start')">Старт</button><button onclick="lab('webgoat','stop')">Стоп</button><a href='http://127.0.0.1:8083'>Открыть</a></div></div><p id=ls class=muted></p></div><div class=card><h2>Red Team / Blue Team / Forensics</h2><button onclick="tool('ports')">Nmap: localhost</button><button onclick="tool('headers')">HTTP headers</button><button onclick="logs('service')">Логи Cyber Range</button><button onclick="logs('auth')">SSH/auth logs</button><button onclick="logs('docker')">Docker status</button><pre id=moduleout>Результаты модулей появятся здесь.</pre><input id=evpath placeholder='Файл в evidence/'><button onclick=hashfile()>SHA-256</button></div><div class=card><button onclick=refresh()>Обновить</button><button onclick=logout()>Выйти</button><pre id=msg></pre><small id=updated class=muted></small></div></section></main><script>
let token=sessionStorage.getItem('pcr')||'';const $=x=>document.getElementById(x);
function show(){$('login').hidden=!!token;$('app').hidden=!token}
async function api(path,data){let r=await fetch(path,{method:data?'POST':'GET',headers:{'X-Cyber-Token':token,'Content-Type':'application/json'},body:data?JSON.stringify(data):undefined});let j=await r.json();if(!r.ok)throw Error(j.error||r.status);return j}
async function connect(){token=$('key').value;try{await refresh();sessionStorage.setItem('pcr',token);show()}catch(e){token='';$('msg').textContent=e.message}}
function logout(){token='';sessionStorage.removeItem('pcr');show()}
function gb(n){return(n/1073741824).toFixed(2)+' GiB'}
async function refresh(){let x=await api('/api/status');$('host').textContent=x.hostname+' · Pentium Cyber Range';$('cpu').textContent=x.load.join(' / ');$('ram').textContent=x.ram_percent+'% · '+gb(x.ram_total-x.ram_available)+' / '+gb(x.ram_total);$('disk').textContent=x.disk_percent+'%';$('up').textContent=Math.floor(x.uptime/86400)+'d '+Math.floor(x.uptime%86400/3600)+'h';$('updated').textContent=new Date(x.time*1000).toLocaleString();await labs()}
async function labs(){let x=await api('/api/labs');$('ls').textContent=x.items.length?x.items.map(i=>i.name+': '+i.status).join(' · '):'Нет активных контейнеров'}
async function lab(n,a){try{let x=await api('/api/lab',{name:n,action:a});$('msg').textContent=x.output;await labs()}catch(e){$('msg').textContent=e.message}}
async function tool(n){try{let x=await api('/api/tool',{tool:n});$('moduleout').textContent=x.output}catch(e){$('moduleout').textContent=e.message}}async function logs(n){try{let x=await api('/api/logs',{source:n});$('moduleout').textContent=x.output}catch(e){$('moduleout').textContent=e.message}}async function hashfile(){try{let x=await api('/api/forensics/hash',{path:$('evpath').value});$('moduleout').textContent=x.path+' SHA-256: '+x.sha256}catch(e){$('moduleout').textContent=e.message}}if(token){show();refresh().catch(e=>{logout();$('msg').textContent=e.message})}
</script></main></body></html>"""
class H(BaseHTTPRequestHandler):
 def sendj(self,n,x):
  b=json.dumps(x).encode();self.send_response(n);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(b)
 def do_GET(self):
  p=urlparse(self.path).path
  if p=='/health':return self.sendj(200,{'ok':True})
  if p=='/':b=PAGE.encode();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();return self.wfile.write(b)
  if not auth(self):return self.sendj(401,{'error':'unauthorized'})
  if p=='/api/status':return self.sendj(200,status())
  if p=='/api/tools':return self.sendj(200,{'items':[{'name':n,'installed':shutil.which(n) is not None} for n in ('nmap','curl','tcpdump','tshark','nikto','sqlmap','sha256sum','journalctl')]})
  if p=='/api/missions':return self.sendj(200,{'items':MISSIONS})
  if p=='/api/labs':
   r=cmd(COMPOSE+['ps','--format','json']);items=[]
   if r['ok']:
    for line in r['output'].splitlines():
     try:
      x=json.loads(line);items.append({'name':x.get('Name',''),'status':x.get('Status','')})
     except Exception:pass
   return self.sendj(200,{'items':items,'catalog':LABS})
  return self.sendj(404,{'error':'not found'})
 def do_POST(self):
  if not auth(self):return self.sendj(401,{'error':'unauthorized'})
  try:d=json.loads(self.rfile.read(min(int(self.headers.get('Content-Length','0')),4096)) or b'{}')
  except Exception:return self.sendj(400,{'error':'invalid json'})
  p=urlparse(self.path).path
  if p=='/api/lab':
   n,a=d.get('name'),d.get('action')
   if n not in LABS or a not in ('start','stop'):return self.sendj(400,{'error':'unsupported action'})
   if a=='start':
    running=cmd(COMPOSE+['ps','--format','json'])
    try: active=[json.loads(z) for z in running['output'].splitlines() if z.strip()] if running['ok'] else []
    except Exception: active=[]
    if any(x.get('Name','')!='pcr-'+n for x in active):return self.sendj(409,{'error':'Сначала останови другую лабораторию: на 4 GB RAM разрешена одна цель.'})
   args=COMPOSE+(['--profile',n,'up','-d',n] if a=='start' else ['stop',n])
   r=cmd(args);return self.sendj(200 if r['ok'] else 500,r)
  if p=='/api/tool':
   name=d.get('tool')
   if name=='ports':args=['nmap','-sT','-sV','--version-light','-T3','-p','8081,8082,8083,9093','127.0.0.1']
   elif name=='headers':
    out=[]
    for k,v in LABS.items():
     x=cmd(['curl','-sS','-I','--max-time','4',v['url']]);out.append('### '+k+'\\n'+x['output'])
    return self.sendj(200,{'ok':True,'output':'\\n'.join(out)})
   elif name=='curl':
    out=[]
    for k,v in LABS.items():
     x=cmd(['curl','-sS','-o','/dev/null','-w','HTTP %{http_code} · %{time_total}s','--max-time','4',v['url']]);out.append(k+': '+x['output'])
    return self.sendj(200,{'ok':True,'output':'\\n'.join(out)})
   else:return self.sendj(400,{'error':'unknown fixed tool'})
   if not shutil.which(args[0]):return self.sendj(200,{'ok':False,'output':args[0]+' не установлен'})
   return self.sendj(200,cmd(args,timeout=60))
  if p=='/api/logs':
   src=d.get('source')
   if src=='service':args=['journalctl','-u','pentium-cyber-range','-n','80','--no-pager']
   elif src=='docker':args=['docker','ps','-a']
   elif src=='auth' and Path('/var/log/auth.log').exists():args=['tail','-n','80','/var/log/auth.log']
   elif src=='auth':args=['journalctl','-u','ssh','-n','80','--no-pager']
   else:return self.sendj(400,{'error':'unknown log source'})
   return self.sendj(200,cmd(args))
  if p=='/api/forensics/hash':
   base=(ROOT/'evidence').resolve();target=(base/d.get('path','')).resolve()
   if not d.get('path') or (target==base or base not in target.parents) or not target.is_file():return self.sendj(400,{'error':'Файл должен находиться внутри /opt/pentium-cyber-range/evidence'})
   if target.stat().st_size>52428800:return self.sendj(413,{'error':'Максимум 50 MB'})
   return self.sendj(200,{'path':str(target.relative_to(base)),'sha256':hashlib.sha256(target.read_bytes()).hexdigest()})
  return self.sendj(404,{'error':'not found'})
 def log_message(self,*a):pass
if __name__=='__main__':
 if not TOKEN.exists():raise SystemExit('Run install.sh first')
 ThreadingHTTPServer(('127.0.0.1',8765),H).serve_forever()
