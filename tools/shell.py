#!/usr/bin/env python3
"""Inject the shared app shell into every page and stamp a new version.

Run from the repo root after any change:  python3 tools/shell.py
- Head block (between <!-- lr:head --> markers): no-cache, home-screen app tags, version meta.
- Body block (between <!-- lr:shell --> markers): pull-to-refresh, fresh links,
  "updated" stamp, and the new-version banner that compares version.json.
- Writes version.json with the current Asia/Shanghai time.
"""
import datetime, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ['index.html', 'food/index.html', 'property/index.html', 'property/2026-12-12.html', 'prices/index.html']
PAGES += [str(p.relative_to(ROOT)) for p in (ROOT / 'property').glob('20*.html') if str(p.relative_to(ROOT)) not in PAGES]

now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).replace(microsecond=0)
VER = now.isoformat()

HEAD = '''<!-- lr:head -->
<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate"><meta http-equiv="Pragma" content="no-cache"><meta http-equiv="Expires" content="0">
<meta name="lr-version" content="{ver}">
<link rel="manifest" href="{p}manifest.webmanifest">
<link rel="apple-touch-icon" href="{p}icons/icon-180.png">
<link rel="icon" type="image/png" href="{p}icons/icon-192.png">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="生活雷達">
<meta name="apple-mobile-web-app-status-bar-style" content="black">
<!-- /lr:head -->'''

SHELL = '''<!-- lr:shell -->
<style>
#ptr{position:fixed;left:50%;top:0;z-index:9999;transform:translate(-50%,-60px);width:40px;height:40px;border-radius:50%;background:#fff;color:#3D5A8C;box-shadow:0 2px 10px rgba(0,0,0,.25);display:flex;align-items:center;justify-content:center;font:700 20px/1 sans-serif;transition:transform .2s;pointer-events:none}
#ptr.go{animation:ptrspin .7s linear infinite}@keyframes ptrspin{to{rotate:360deg}}
#lrstamp{text-align:center;font:400 11px/1.4 system-ui,sans-serif;color:#8C877F;padding:10px 0 calc(80px + env(safe-area-inset-bottom))}
#lrnew{position:fixed;left:50%;bottom:calc(18px + env(safe-area-inset-bottom));transform:translate(-50%,calc(100% + 40px + env(safe-area-inset-bottom)));visibility:hidden;z-index:9998;max-width:92vw;white-space:nowrap;border:0;border-radius:999px;padding:12px 18px;background:#1F1D1A;color:#fff;font:700 14px/1 system-ui,"PingFang TC",sans-serif;box-shadow:0 6px 20px rgba(0,0,0,.3);transition:transform .3s,visibility .3s;cursor:pointer}
#lrnew.on{transform:translate(-50%,0);visibility:visible}
</style>
<div id="ptr" aria-hidden="true">↻</div>
<div id="lrstamp"></div>
<button id="lrnew" type="button" aria-live="polite"></button>
<script>(function(){
var P='{p}',el=document.getElementById('ptr'),y0=null,dy=0,T=80;
var mine=(document.querySelector('meta[name="lr-version"]')||{}).content||'';
function fresh(u){var a=new URL(u,location.href);a.searchParams.set('t',Date.now());return a.href}
function fmt(iso){var d=new Date(iso);if(isNaN(d))return'';var t=new Date(d.getTime()+8*3600e3);function z(n){return(n<10?'0':'')+n}
 return(t.getUTCMonth()+1)+'月'+t.getUTCDate()+'日 '+z(t.getUTCHours())+':'+z(t.getUTCMinutes())}
document.getElementById('lrstamp').textContent=mine?'更新 '+fmt(mine):'';
var nb=document.getElementById('lrnew');nb.onclick=function(){location.replace(fresh(location.href))};
function check(){fetch(P+'version.json?t='+Date.now(),{cache:'no-store'}).then(function(r){return r.json()}).then(function(j){
 if(j&&j.updated&&Date.parse(j.updated)>Date.parse(mine)){nb.textContent='新版本 '+fmt(j.updated)+' 更新 · 撳一下刷新';nb.classList.add('on')}}).catch(function(){})}
setTimeout(check,800);document.addEventListener('visibilitychange',function(){if(document.visibilityState==='visible')check()});
addEventListener('pageshow',function(e){if(e.persisted)check()});
addEventListener('touchstart',function(e){if(window.scrollY>0||e.target.closest('.dv')||e.touches.length>1){y0=null;return}y0=e.touches[0].clientY;dy=0;el.style.transition='none'},{passive:true});
addEventListener('touchmove',function(e){if(y0===null)return;dy=e.touches[0].clientY-y0;if(dy<=0||window.scrollY>0){el.style.transform='translate(-50%,-60px)';return}var d=Math.min(dy*.5,T);el.style.transform='translate(-50%,'+(d-40)+'px)';el.style.rotate=(d*4)+'deg'},{passive:true});
addEventListener('touchend',function(){if(y0===null)return;el.style.transition='';if(dy*.5>=T*.9){el.style.transform='translate(-50%,24px)';el.classList.add('go');location.replace(fresh(location.href))}else{el.style.transform='translate(-50%,-60px)'}y0=null});
document.addEventListener('click',function(e){var a=e.target.closest('a[href]');if(e.defaultPrevented||!a||a.target||a.origin!==location.origin)return;var h=a.getAttribute('href');if(h.charAt(0)==='#')return;e.preventDefault();location.href=fresh(a.href)});
})();</script>
<!-- /lr:shell -->'''

OLD_META = '<meta http-equiv="Cache-Control" content="no-cache, no-store, must-revalidate"><meta http-equiv="Pragma" content="no-cache"><meta http-equiv="Expires" content="0">'

for rel in PAGES:
    f = ROOT / rel
    if not f.exists():
        continue
    s = f.read_text(encoding='utf-8')
    p = '../' * rel.count('/')
    # drop earlier versions
    s = re.sub(r'\n?<!-- lr:head -->.*?<!-- /lr:head -->\n?', '', s, flags=re.S)
    s = re.sub(r'<!-- lr:shell -->.*?<!-- /lr:shell -->\n?', '', s, flags=re.S)
    s = re.sub(r'<!-- pull-to-refresh -->.*?\}\)\(\);</script>\n?', '', s, flags=re.S)
    s = s.replace(OLD_META, '')
    head = HEAD.replace('{ver}', VER).replace('{p}', p)
    shell = SHELL.replace('{p}', p)
    s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n' + head + '\n', 1)
    i = s.rfind('</body>')
    if i < 0:
        sys.exit('no </body> in ' + rel)
    s = s[:i] + shell + '\n' + s[i:]
    f.write_text(s, encoding='utf-8')
    print('shell ->', rel)

(ROOT / 'version.json').write_text(json.dumps({'updated': VER}, ensure_ascii=False) + '\n', encoding='utf-8')
print('version', VER)
