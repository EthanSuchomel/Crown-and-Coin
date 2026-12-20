# Card faces as pictures instead of words (Ethan, 2026-12-20: "Instead of words I want there to be more images of what is
# going to happen on that turn if that card is used ... more image orientated instead of reading"). Each action on a card
# shows what it will do, drawn from the game's own art: Harvest the exact coins / materials / magic it would pay now,
# Recruit a plus and the faction's units, Build the hammer and the faction's own buildings, Move the number of moves,
# Advancements the barracks with level-up chevrons, Fortify the regroup and how many picks, Channel the magic it pays.
# The name stays in the tooltip / screen-reader label and in the box the action's badge opens. Run from the repo root.
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:80], s.count(old)); s = s.replace(old, new)
JS = r'''
// ---------- Card pictures (2026-12-20): what each action will do, as pictures ----------
// a copy of the game in which the given card's action is the one being played (nothing in the real game changes)
function withPlay(pid,cid,i,fn){
  const save=S; try{ S=structuredClone(save); S.current=pid; S.play={card:cid,step:i}; return fn(S.players[pid]); }
  catch(e){ return null; } finally{ S=save; }
}
const actPreview=(pid,cid,i,a)=>withPlay(pid,cid,i,p=>{
  if(a==='harvest'||a==='channel'){ const g0=p.gold, m0=matOf(pid); p.noHarv=0; resolveInstant(pid,a,curLvl(),rawLvl()); return {g:S.players[pid].gold-g0,m:matOf(pid)-m0}; }
  if(a==='move') return {n:movesLimit(pid)};
  if(a==='fortify') return {n:fxPicksAt(pid,rawLvl())};
  return {};
});
const apImg=(src,cls)=>`<img class="ap-i${cls?' '+cls:''}" src="${src}" alt="">`;
const apPx=k=>`<span class="px px-${k} ap-px" aria-hidden="true"></span>`;
const apNum=(n,ic)=>`<span class="ap-n">${ic}<b>+${n}</b></span>`;
function actPic(pid,cid,i,a){
  const f=S.players[pid].faction, my=f==='mythical', pv=actPreview(pid,cid,i,a)||{}, bld=k=>ART.bld[k+'_'+f]||ART.bld[k+'_dinos'];
  if(a==='harvest'||a==='channel'){
    const cur=my?apPx('magic'):apPx('coin'), out=[apNum(pv.g??'?',cur)];
    if(pv.m) out.push(apNum(pv.m,apPx('mat')));
    return out.join('');
  }
  if(a==='recruit'){
    const U=FACTIONS[f]&&FACTIONS[f].units||[], heads=[BASIC[f],...U.filter(u=>u!==BASIC[f]&&UNIT_ART[u])].filter(u=>UNIT_ART[u]).slice(0,3);
    return `<span class="ap-plus">+</span><span class="ap-heads">${heads.map((u,j)=>apImg(UNIT_ART[u],'ap-u'+(j?' ap-back':''))).join('')}</span>`;
  }
  if(a==='build'){
    const b=my?[ART.bld.tree]:isRobo(pid)?[bld('market')]:[bld('market'),bld('barracks')];
    return `${apPx('build')}${b.map(x=>apImg(x,'ap-b')).join('')}`;
  }
  if(a==='advance'){
    const b=my?(ART.castle_mythical.uri):bld('barracks');
    return `<span class="ap-up">${apImg(b,'ap-b')}<span class="ap-chev" aria-hidden="true">▲▲</span></span>`;
  }
  if(a==='move') return `${apPx('move')}<span class="ap-arrow" aria-hidden="true">➜</span><span class="ap-x">×${pv.n??2}</span>`;
  if(a==='fortify'){ const n=pv.n||1;
    return `${apPx('fortify')}<span class="ap-then" aria-hidden="true">→</span><span class="ap-pick">${apPx('build')}${apPx('advance')}${apPx('recruit')}</span><span class="ap-x">${n}</span>`; }
  return '';
}
const actTip=(pid,a)=>actName(a,S.players[pid].faction);
'''
anchor = "function handCard(cid){"
rep(anchor, JS + anchor)
# the hand: picture in place of the name
rep("      return `<span class=\"act\"><span class=\"num\">${i+1}</span>${actIcon(0,cid,i,a)} ${actName(a,S.players[0].faction)}${l?trophies(l):''}</span>`;}).join('')}</span></span></button>`;",
    "      return `<span class=\"act\" title=\"${actTip(0,a)}\"><span class=\"num\">${i+1}</span>${actIcon(0,cid,i,a)}<span class=\"ap\" aria-label=\"${actTip(0,a)}\">${actPic(0,cid,i,a)}</span>${l?trophies(l):''}</span>`;}).join('')}</span></span></button>`;")
# the card being played
rep("    return `<li class=\"${cls}\"><span class=\"num\">${i+1}</span>${actIcon(pid,cid,i,a)}<div><b>${actName(a,S.players[pid].faction)}</b>${l?trophies(l):''}</div></li>`;",
    "    return `<li class=\"${cls}\" title=\"${actTip(pid,a)}\"><span class=\"num\">${i+1}</span>${actIcon(pid,cid,i,a)}<div class=\"ap\" aria-label=\"${actTip(pid,a)}\">${actPic(pid,cid,i,a)}${l?trophies(l):''}</div></li>`;")
CSS = '''
/* card pictures (2026-12-20) */
.ap{display:inline-flex;align-items:center;gap:.28em;min-width:0;flex-wrap:nowrap}
.ap .ap-px{width:1.55em!important;height:1.55em!important;vertical-align:middle;image-rendering:auto}
.ap .ap-n{display:inline-flex;align-items:center;gap:.12em;font-family:var(--font-num);font-weight:800;font-size:1.12em;color:#ffe08a;text-shadow:0 1px 0 #000}
.ap .ap-n .ap-px{width:1.35em!important;height:1.35em!important}
.ap .ap-plus{font-family:var(--font-num);font-weight:900;font-size:1.45em;line-height:1;color:#ffe08a;text-shadow:0 1px 0 #000,0 0 3px #000}
.ap .ap-heads{display:inline-flex;align-items:flex-end}
.ap .ap-i{height:1.9em;width:auto;max-width:3.2em;object-fit:contain;filter:drop-shadow(0 .08em 0 rgba(0,0,0,.6))}
.ap .ap-u.ap-back{margin-left:-.55em;height:1.6em}
.ap .ap-b{height:1.85em}
.ap .ap-up{position:relative;display:inline-flex;align-items:center}
.ap .ap-chev{font-size:.85em;line-height:.8;color:#8ef07a;text-shadow:0 1px 0 #000,0 0 2px #000;writing-mode:vertical-lr;letter-spacing:-.25em;margin-left:-.1em}
.ap .ap-arrow{font-size:1.25em;color:#ffe08a;text-shadow:0 1px 0 #000}
.ap .ap-then{color:#ffe08a;font-weight:800}
.ap .ap-pick{display:inline-flex}.ap .ap-pick .ap-px{width:1.2em!important;height:1.2em!important;margin-left:-.15em}
.ap .ap-x{font-family:var(--font-num);font-weight:800;font-size:1.05em;color:#ffe08a;text-shadow:0 1px 0 #000}
.handlist .gcard .act{font-size:1em;gap:.3em}
.bc-acts .ap{font-size:1.05em}
'''
rep("</style>", CSS + "</style>", 1) if s.count("</style>") == 1 else None
if s.count("/* card pictures (2026-12-20) */") == 0:
    i = s.find("</style>"); s = s[:i] + CSS + s[i:]
open(P, 'w', encoding='utf-8').write(s); print('ok')
