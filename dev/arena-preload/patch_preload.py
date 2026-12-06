"""Ethan, 2026-12-05: "When the arena attack happens units don't appear every time or they appear delayed".
The unit pictures only started loading when a battle began (and the Mythical flyers' sheets were huge). Now a battle
sent from Crown & Coin loads and decodes its armies' pictures first (up to 8 s), and keeps them ready for the rest of
the visit. Usage: python3 patch_preload.py arena.html"""
import sys
p=sys.argv[1]; s=open(p,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:100]); s=s.replace(a,b)
JS=r"""// ---- loading a battle's pictures before it starts (2026-12-05) ----
// The sprites are files (myth/, dino/) or built-in pictures. They used to load only when a unit first appeared, so on
// an iPad units could pop in late or not at all. Each picture is loaded and decoded once and then kept for the visit.
const ART_KEEP={};
function artLoad(u){
  if(ART_KEEP[u]) return ART_KEEP[u].p;
  const im=new Image(), p=new Promise(res=>{ im.onload=()=>{ (im.decode?im.decode():Promise.resolve()).catch(()=>{}).then(res); }; im.onerror=()=>res(); });
  im.src=u; ART_KEEP[u]={im,p}; return p;
}
let _cssArt=null;
function cssArt(){   // every picture file the style sheet names (the animation sheets)
  if(_cssArt) return _cssArt; const out=new Set();
  try{ for(const ss of document.styleSheets){ let rs; try{ rs=ss.cssRules; }catch(e){ continue; } for(const r of rs){ const t=r.cssText||''; for(const m of t.matchAll(/url\(["']?((?:myth|dino)\/[^"')]+)["']?\)/g)) out.add(m[1]); } } }catch(e){}
  return _cssArt=[...out];
}
function battleArt(){
  const urls=new Set(), stems=new Set();
  const walk=v=>{ if(typeof v==='string'){ if(/^(data:image|myth\/|dino\/)/.test(v)) urls.add(v); const m=v.match(/^((?:myth|dino)\/[a-z]+)_/); if(m) stems.add(m[1]); } else if(v&&typeof v==='object') for(const k in v) walk(v[k]); };
  for(let t=0;t<2;t++) for(const k of ORDER) if(COUNTS[t][k]>0){ walk(IMG[k]); if(k==='mage') for(let l=0;l<4;l++) walk(IMG['mage'+l]); if(k==='dragon') stems.add('myth/flame'); }
  for(const u of cssArt()) if([...stems].some(st=>u.startsWith(st+'_'))) urls.add(u);
  return [...urls];
}
function artReady(cb){
  const urls=battleArt(), todo=urls.filter(u=>!ART_KEEP[u]||!ART_KEEP[u].done);
  if(!todo.length){ cb(); return; }
  let fired=false; const go=()=>{ if(fired) return; fired=true; cb(); };
  Promise.all(todo.map(u=>artLoad(u).then(()=>{ ART_KEEP[u].done=true; }))).then(go);
  setTimeout(go,8000);   // never hold a battle back for long
}
"""
rep("let SNAP_T=0, END_SENT=false, ENDED=null, HOSTCLK=null;\n", JS+"let SNAP_T=0, END_SENT=false, ENDED=null, HOSTCLK=null;\n")
# a battle from Crown & Coin waits for its pictures; 'go' that arrives meanwhile is held until they're in
rep("""  EMB={role:m.role,seed:m.seed>>>0,go:false,rate:1,title:m.title||'Battle',me:m.me};""",
    """  EMB={role:m.role,seed:m.seed>>>0,go:false,rate:1,title:m.title||'Battle',me:m.me,art:false,goWait:false};""")
rep("""  clearOverlays(); overlay('embwait',m.role==='local'?'':'Waiting for both armies…');
  if(m.role==='local') embGo();""","""  clearOverlays(); const ow=overlay('embwait','Getting the armies ready…');
  const emb=EMB; artReady(()=>{ if(EMB!==emb) return; emb.art=true; if(ow) ow.remove();
    if(m.role==='local'||emb.goWait) embGo(); else overlay('embwait','Waiting for both armies…'); });""")
rep("function embGo(){ if(!EMB||EMB.go) return; EMB.go=true;",
    "function embGo(){ if(!EMB||EMB.go) return; if(EMB.art===false){ EMB.goWait=true; return; } EMB.go=true;")
open(p,'w',encoding='utf8').write(s); print('preload ok')
