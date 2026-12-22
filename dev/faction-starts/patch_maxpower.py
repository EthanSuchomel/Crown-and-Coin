# The Robots' Max Power (Ethan, 2026-12-21). python3 patch_maxpower.py index.html arena.html (after patch_starts2.py)
#  Unlock it once at the home castle for 20 gold, during a Build, Advancements or Fortify. Then, in a Fortify, pay 10 gold
#  to give one army Max Power: +5 health and +2 damage for each unit, until that army's next battle (attacking or
#  defending). After that battle the power is spent and the army can't move on its next turn. One army at a time.
#  Units that split off don't take it; units that join don't get it (the bonus is shared out over the powered count).
import sys
p, ap = sys.argv[1], sys.argv[2]
s = open(p, encoding='utf8').read()
a = open(ap, encoding='utf8').read()

def rep(old, new, n=1, which='s'):
    global s, a
    t = s if which == 's' else a
    c = t.count(old)
    assert c == n, (which, c, old[:90])
    t = t.replace(old, new)
    if which == 's': s = t
    else: a = t

# ---- the arena: extra health for every unit of a side (hpAdd) ----
rep("let SNEAK=null, SNEAK_HIT=false, MOD_PLUS=[0,0], MOD_MULT=[1,1], MOD_HP=[1,1];",
    "let SNEAK=null, SNEAK_HIT=false, MOD_PLUS=[0,0], MOD_MULT=[1,1], MOD_HP=[1,1], MOD_ADD=[0,0];   // MOD_ADD: extra health for every unit (Crown & Coin's Max Power)", which='a')
rep("MOD_HP=[0,1].map(t=>+((md.hp||[])[t])||1); }",
    "MOD_HP=[0,1].map(t=>+((md.hp||[])[t])||1); MOD_ADD=[0,1].map(t=>+((md.hpAdd||[])[t])||0); }", which='a')
rep("const unitHp=(team,k)=>Math.round(TYPES[k].hp*(fortBuff(team)?FORT_HP:1)*(MOD_HP[team]||1)*100)/100;",
    "const unitHp=(team,k)=>Math.round((TYPES[k].hp*(fortBuff(team)?FORT_HP:1)*(MOD_HP[team]||1)+(MOD_ADD[team]||0))*100)/100;", which='a')

# ---- the rules ----
rep("// a free hex beside a home castle, away from the enemy, open land first: the Robots' factory, the Mythical's Life Tree\n",
"""// ---- the Robots' Max Power (Ethan, 2026-12-21) ----
// Unlocked once at the home castle (20 gold, in a Build, Advancements or Fortify); then in a Fortify, 10 gold gives one army
// +5 health and +2 damage per unit until its next battle, attacking or defending. That battle spends it, and the army
// rests (can't move) on its next turn. One army at a time. p.mp = {hex, n}: n is how many units carry it, so units that
// join later share the bonus out rather than each getting it.
const MP_UNLOCK=20, MP_COST=10, MP_HP=5, MP_DMG=2;
const mpOf=pid=>{ const p=pid>=0&&S.players[pid]; if(!p||!p.mp) return null; const t=S.tiles[p.mp.hex];
  if(!t||t.owner!==pid){ p.mp=null; return null; } return p.mp; };   // (the hex may be empty for a moment while its army moves out)
// at the start of a Robot turn: a powered hex that lost all its units (a trebuchet, a volcano...) loses the power
function mpClean(pid){ const m=mpOf(pid); if(m&&!(S.tiles[m.hex].troops>0)) S.players[pid].mp=null; }
// the share of a group that carries the power (1: every unit), if the group comes from (or stands on) the powered hex
const mpShare=(pid,hex,grp)=>{ const m=mpOf(pid); if(!m||m.hex!==hex) return 0; const n=cnt(grp||{}); return n?Math.min(1,m.n/n):0; };
const mpBuyWhen=pid=>!!(S&&S.play&&S.current===pid&&(fxOn()||['build','advance'].includes(curAction())));
const mpCanBuy=pid=>isRobo(pid)&&!S.players[pid].mpOn&&mpBuyWhen(pid)&&homeMarket(pid)&&S.players[pid].gold>=MP_UNLOCK;
const mpCanUse=(pid,id)=>{ const p=S.players[pid], t=S.tiles[id]; return isRobo(pid)&&!!p.mpOn&&fxOn()&&S.current===pid&&!mpOf(pid)&&p.gold>=MP_COST&&!!t&&t.owner===pid&&t.troops>0; };
function mpBuy(pid){ if(!mpCanBuy(pid)) return false; const p=S.players[pid]; p.gold-=MP_UNLOCK; p.mpOn=true;
  addLog(`${poss(pid)} home castle can now give an army Max Power (${MP_COST} gold in a Fortify).`,pid); return true; }
function mpUse(pid,id){ if(!mpCanUse(pid,id)) return false; const p=S.players[pid], t=S.tiles[id]; p.gold-=MP_COST; p.mp={hex:id,n:t.troops};
  addLog(`${pid===0?'You give':'The '+p.name+' give'} an army of ${t.troops} Max Power: +${MP_HP} health and +${MP_DMG} damage per unit until its next battle.`,pid); return true; }
// a board battle's options with Max Power on either side: +2 damage a hit, and health per unit type (as a divisor on damage taken)
function mpOpts(o,mA,mD,att,def){ if(!mA&&!mD) return o; o={...o};
  const per=(arm,share,base)=>{ const m={}; for(const k in arm){ const hp=UNIT_STATS[k].hp; m[k]=(base||1)*(hp+MP_HP*share)/hp; } return m; };
  if(mA){ o.aPlus=(o.aPlus||0)+MP_DMG*mA; o.hpA=per(att,mA,o.hpA); }
  if(mD){ o.dPlus=(o.dPlus||0)+MP_DMG*mD; o.hpD=per(def,mD,o.hpD); }
  return o; }
const hpDiv=(h,k)=>typeof h==='object'&&h?(h[k]||1):(h||1);
// after a battle: Max Power on either side is spent, and that army rests on its next turn
function mpEnd(res){
  const sides=[[res.att,res.mpA,res.won?res.to:res.from],[res.defOwner,res.mpD,res.won?null:res.to]];
  for(const [pid,had,hex] of sides){ if(!had||!(pid>=0)) continue; const p=S.players[pid]; p.mp=null;
    const t=hex!=null?S.tiles[hex]:null; if(t&&t.owner===pid&&t.troops>0) t.rest=1;
    addLog(`${pid===0?'Your':'The '+p.name+'\\''} Max Power is spent${t&&t.rest?': that army rests on its next turn':''}.`,pid); } }
// a move without a battle: the whole army moving takes the power along; a split leaves it with the units that stay
function mpMoved(pid,from,to,sel,A){ const m=mpOf(pid); if(!m||m.hex!==from) return;
  if(!(A.troops>0)){ m.hex=to; m.n=Math.min(m.n,cnt(sel)); } else m.n=Math.min(m.n,A.troops); }
// the computer: unlock it once it can spare the gold, and in a Fortify power its biggest army on the front line
function aiMp(pid){ const p=S.players[pid]; if(!isRobo(pid)) return [];
  if(!p.mpOn&&S.turn>=3&&p.gold>=MP_UNLOCK+MP_COST&&mpCanBuy(pid)) mpBuy(pid);
  if(!p.mpOn||!fxOn()||mpOf(pid)||p.gold<MP_COST) return [];
  // the army whose attack Max Power helps most (an enemy hex next to it it could then beat), else the biggest on the front
  const foeNb=t=>nbrs(t.id).map(j=>S.tiles[j]).filter(x=>x.owner>=0&&x.owner!==pid&&canEnter(x.id,0));
  const front=S.tiles.filter(t=>t.owner===pid&&t.troops>=4&&foeNb(t).length);
  let best=null, bv=0;
  for(const t of front){ const a=t.army||{};
    for(const e of foeNb(t)){ const W=wallOn(e.id,t.id), d=defArmy(e), o={wall:W,bonus:defBonus(e),advD:defAdv(e),map:arenaMap(e,W),...atkOpts(pid,0,0,e.owner)};
      const w1=winEst(a,d,mpOpts(o,1,0,a,d)), g=(w1-winEst(a,d,o))*(tp(e)+(e.castle?20:0)+3)*(w1>=aiProf(pid).atk?1:0.3);
      if(g>bv){ bv=g; best=t; } } }
  const t=best||front.filter(x=>x.id!==S.homes[pid]).sort((x,y)=>tp(y)-tp(x))[0]; return t&&mpUse(pid,t.id)?[t.id]:[]; }
// the panel: unlock it (Build, Advancements, Fortify), then power the tapped army (Fortify). Buttons and notes only: the
// playing card's bar hides its hints
function mpHtml(){ if(!S||!isRobo(0)||S.current!==0||!S.play||NET&&!isHumanTurn()) return ''; const p=S.players[0], fx=fxOn();
  const bt=(act,ok,txt,tip)=>`<div class="btns" style="margin:.3em 0"><button data-act="${act}" ${ok?'':'disabled'} title="${tip}">${txt}</button></div>`;
  if(!p.mpOn) return mpBuyWhen(0)?bt('mpbuy',mpCanBuy(0),`Unlock Max Power: ${MP_UNLOCK} gold`,`At your home castle. Then, in a Fortify, ${MP_COST} gold gives one army +${MP_HP} health and +${MP_DMG} damage per unit until its next battle`):'';
  if(!fx) return '';
  const m=mpOf(0), t=ui.sel!=null?S.tiles[ui.sel]:null;
  if(m) return `<div class="note">Max Power is on your army of ${m.n} (the bolt on the map) until its next battle.</div>`;
  if(t&&t.owner===0&&t.troops>0) return bt('mpuse',mpCanUse(0,t.id),`Max Power this army (${t.troops}): ${MP_COST} gold`,`+${MP_HP} health and +${MP_DMG} damage per unit until its next battle; then it rests a turn`);
  return bt('mpuse',false,`Max Power: tap one of your armies (${MP_COST} gold)`,'');
}
// a free hex beside a home castle, away from the enemy, open land first: the Robots' factory, the Mythical's Life Tree
""")
# the board battle
rep("    const b=fightBattle(sel,defStart,{wall:W,bonus:defBonus(B),advD:defAdv(B),map:arenaMap(B,W),...ao,hpA:buffOn(A)?NU_BUFF:0,hpD:buffOn(B)?NU_BUFF:0});",
    "    const mA=mpShare(A.owner,from,sel), mD=mpShare(prev,to,defStart);   // Max Power (Robots)\n"
    "    const b=fightBattle(sel,defStart,mpOpts({wall:W,bonus:defBonus(B),advD:defAdv(B),map:arenaMap(B,W),...ao,hpA:buffOn(A)?NU_BUFF:0,hpD:buffOn(B)?NU_BUFF:0},mA,mD,sel,defStart));\n"
    "    res.mpA=mA>0; res.mpD=mD>0;")
rep("      if(o.dArm) for(const k in h.dmg) h.dmg[k]/=ARMOR_HP; if(o.hpD) for(const k in h.dmg) h.dmg[k]/=o.hpD;",
    "      if(o.dArm) for(const k in h.dmg) h.dmg[k]/=ARMOR_HP; if(o.hpD) for(const k in h.dmg) h.dmg[k]/=hpDiv(o.hpD,k);")
rep("    if(o.hpD) for(const k in hitsOnD.dmg) hitsOnD.dmg[k]/=o.hpD;   // Rally Cry: 10% more health",
    "    if(o.hpD) for(const k in hitsOnD.dmg) hitsOnD.dmg[k]/=hpDiv(o.hpD,k);   // Rally Cry: 10% more health; Max Power: +5 per unit")
rep("    if(o.hpA) for(const k in hitsOnA.dmg) hitsOnA.dmg[k]/=o.hpA;",
    "    if(o.hpA) for(const k in hitsOnA.dmg) hitsOnA.dmg[k]/=hpDiv(o.hpA,k);")
# the board battle: spent after it (both outcomes)
rep("""      addLog(`${p.name} attack ${S.players[prev].name} and are pushed back (attacker lost ${aLn} unit${aLn===1?'':'s'}, defender lost ${dLn}${wl?`, their wall took ${wl}`:''}).`,p.id);
      return res;""",
    """      addLog(`${p.name} attack ${S.players[prev].name} and are pushed back (attacker lost ${aLn} unit${aLn===1?'':'s'}, defender lost ${dLn}${wl?`, their wall took ${wl}`:''}).`,p.id);
      mpEnd(res); return res;""")
# the arena battle
rep("    const won=cnt(defLeft)===0&&cnt(attLeft)>0&&!ar.stalemate&&ar.fled!==tA;\n",
    "    const won=cnt(defLeft)===0&&cnt(attLeft)>0&&!ar.stalemate&&ar.fled!==tA;\n    res.mpA=mpShare(A.owner,from,sel)>0; res.mpD=mpShare(prev,to,defStart)>0;   // Max Power, spent in this battle\n")
rep("""      addLog(`${p.name} attack ${S.players[prev].name}${how} and ${res.fled==='att'?'pull back':res.stalemate?'can\\'t break them':'are beaten'} (attacker lost ${aLn} unit${aLn===1?'':'s'}, defender lost ${dLn}).`,p.id);
      return res;""",
    """      addLog(`${p.name} attack ${S.players[prev].name}${how} and ${res.fled==='att'?'pull back':res.stalemate?'can\\'t break them':'are beaten'} (attacker lost ${aLn} unit${aLn===1?'':'s'}, defender lost ${dLn}).`,p.id);
      mpEnd(res); return res;""")
# a capture: the new hex starts unrested; then Max Power is spent (a battle) or moves along (no battle)
rep("  B.owner=A.owner; B.army={}; B.ready={}; addArmy(B,sel,false); B.braced=-1; B.frz=0; B.buff=null;\n",
    "  B.owner=A.owner; B.army={}; B.ready={}; addArmy(B,sel,false); B.braced=-1; B.frz=0; B.rest=0; B.buff=null;\n"
    "  if(res.kind==='battle') mpEnd(res); else mpMoved(A.owner,from,to,sel,A);   // Max Power (Robots)\n")
# a regroup takes it along
rep("    addArmy(B,sel,regrouping()&&A.owner===S.current); ownLoot(B,p,res); return res; }",
    "    addArmy(B,sel,regrouping()&&A.owner===S.current); ownLoot(B,p,res); mpMoved(A.owner,from,to,sel,A); return res; }")
# resting armies can't move on their next turn
rep("if(t.frz>0){ t.ready={}; t.frz--; } syncT(t);", "if(t.frz>0){ t.ready={}; t.frz--; } if(t.rest>0){ t.ready={}; t.rest--; } syncT(t);")
rep("  if(isDino(p.id)) homeHatch(p);", "  if(isDino(p.id)) homeHatch(p);\n  if(isRobo(p.id)) mpClean(p.id);   // Max Power on an army that's gone")
# the arena: the bonus goes in as +2 damage a hit and +5 health a unit (shared out over the powered count)
rep("    def0:defArmy(B),mods:Object.assign(fightMods(A.owner,lvl||0,B.owner),{bufA:buffOn(A)?1:0,bufD:buffOn(B)?1:0})};",
    "    def0:defArmy(B),mods:Object.assign(fightMods(A.owner,lvl||0,B.owner),{bufA:buffOn(A)?1:0,bufD:buffOn(B)?1:0,mpA:mpShare(A.owner,from,sel),mpD:mpShare(B.owner,to,defArmy(B))})};")
rep("const fm=f.mods||{}, mods={sneak:fm.sneak?tA:null, plus:[0,0], mult:[1,1], hp:[1,1]};",
    "const fm=f.mods||{}, mods={sneak:fm.sneak?tA:null, plus:[0,0], mult:[1,1], hp:[1,1], hpAdd:[0,0]};")
rep("    if(fm.bufA) mods.hp[tA]*=NU_BUFF; if(fm.bufD) mods.hp[1-tA]*=NU_BUFF; if(fm.volley) mods.volley=tA;   // Rally Cry, Volley\n",
    "    if(fm.bufA) mods.hp[tA]*=NU_BUFF; if(fm.bufD) mods.hp[1-tA]*=NU_BUFF; if(fm.volley) mods.volley=tA;   // Rally Cry, Volley\n"
    "    if(fm.mpA){ mods.plus[tA]+=MP_DMG*fm.mpA; mods.hpAdd[tA]=MP_HP*fm.mpA; } if(fm.mpD){ mods.plus[1-tA]+=MP_DMG*fm.mpD; mods.hpAdd[1-tA]=MP_HP*fm.mpD; }   // Max Power (Robots)\n")
rep("m.bufA?`${a} army is rallied: +10% health (Rally Cry)`:'',",
    "m.bufA?`${a} army is rallied: +10% health (Rally Cry)`:'', m.mpA?`${a} army has Max Power: +${MP_HP} health and +${MP_DMG} damage per unit`:'', m.mpD?`${f.att===0?'Their':'Your'} army has Max Power: +${MP_HP} health and +${MP_DMG} damage per unit`:'',")
# the panel and its buttons
rep("  h+=roboTradeHtml();\n  return h;\n}", "  h+=roboTradeHtml()+mpHtml();\n  return h;\n}")
rep("  if(a==='fortify') return h+fxPickBody();", "  if(a==='fortify') return h+fxPickBody()+mpHtml();")
rep("""    h+=`<p class="hint" style="margin-top:.4em">Then tap <b>Done regrouping</b> to pick ${S.play.fx.n>=3?'the order of Build, Advancements and Recruit':S.play.fx.n===2?'two of Build, Advancements and Recruit':'Build, Advancements or Recruit'}.</p>`;
    return h;""", """    h+=`<p class="hint" style="margin-top:.4em">Then tap <b>Done regrouping</b> to pick ${S.play.fx.n>=3?'the order of Build, Advancements and Recruit':S.play.fx.n===2?'two of Build, Advancements and Recruit':'Build, Advancements or Recruit'}.</p>`;
    return h+mpHtml();""")
rep("  else if(a==='rtrade') roboTrade(ui.sel,b.dataset.k);\n",
    "  else if(a==='rtrade') roboTrade(ui.sel,b.dataset.k);\n  else if(a==='mpbuy'){ if(mpBuy(0)) render(); }\n  else if(a==='mpuse'&&ui.sel!=null){ if(mpUse(0,ui.sel)) render(); }\n")
# the map: a gold edge and a bolt on the powered army's count
rep("""      tops+=`<g opacity="${tired?.5:1}"><rect x="${(bx-w/2).toFixed(2)}" y="${(by-hh/2).toFixed(2)}" width="${w.toFixed(2)}" height="${hh}" rx="${hh/2}" fill="${S.players[t.owner].color}" stroke="#060907" stroke-width="1"/>""",
    """      const mpw=!!(S.players[t.owner].mp&&S.players[t.owner].mp.hex===i);   // Max Power (Robots): a gold edge and a bolt
      tops+=`<g opacity="${tired?.5:1}"><rect x="${(bx-w/2).toFixed(2)}" y="${(by-hh/2).toFixed(2)}" width="${w.toFixed(2)}" height="${hh}" rx="${hh/2}" fill="${S.players[t.owner].color}" stroke="${mpw?'#ffd34d':'#060907'}" stroke-width="${mpw?1.4:1}"/>""")
rep("""style="fill:${txtOf(S.players[t.owner])}">${n}</text></g>`;""",
    """style="fill:${txtOf(S.players[t.owner])}">${n}</text>${mpw?`<path d="M${(bx-w/2-1.4).toFixed(2)} ${(by-5.4).toFixed(2)}l-3.2 5.4h2.5l-1.5 4.8l4.8-6.4h-2.6z" fill="#ffd34d" stroke="#060907" stroke-width=".7" stroke-linejoin="round"/>`:''}</g>`;""")
# the computer weighs Max Power when it picks its attacks
rep("  const p=winEst(sel,defArmy(b),{wall:W,bonus:defBonus(b),advD:defAdv(b),map:arenaMap(b,W),...atkOpts(pid,lvl,rawLvl(),b.owner)});",
    "  const dA=defArmy(b), p=winEst(sel,dA,mpOpts({wall:W,bonus:defBonus(b),advD:defAdv(b),map:arenaMap(b,W),...atkOpts(pid,lvl,rawLvl(),b.owner)},mpShare(pid,s.id,sel),mpShare(b.owner,b.id,dA),sel,dA));   // with Max Power on either side")
# the computer: unlock in Build and Advancements; unlock and use in a Fortify (after its regroup)
rep("    else if(a==='build'){ nuActionStart(pid); dinoActionStart(pid); yield {kind:'flash',ids:aiBuild(pid,lvl,card.actions.slice(s+1))}; nuActionEnd(pid); }",
    "    else if(a==='build'){ nuActionStart(pid); dinoActionStart(pid); aiMp(pid); yield {kind:'flash',ids:aiBuild(pid,lvl,card.actions.slice(s+1))}; nuActionEnd(pid); }")
rep("    else if(a==='advance'){ nuActionStart(pid); dinoActionStart(pid); const nx=nuAiAdvance(pid);",
    "    else if(a==='advance'){ nuActionStart(pid); dinoActionStart(pid); aiMp(pid); const nx=nuAiAdvance(pid);")
rep("  yield* aiRegroupGen(pid);\n  S.play.fx.ph='pick';\n",
    "  yield* aiRegroupGen(pid);\n  { const mp=aiMp(pid); if(mp.length) yield {kind:'flash',ids:mp}; }   // Max Power (Robots)\n  S.play.fx.ph='pick';\n")
# the texts
rep("""  robots:{best:['Economy: stack markets into resource hexes for more gold and materials',""",
    """  robots:{best:[`Max Power: unlock it at your home castle (${MP_UNLOCK} gold), then in a Fortify give one army +${MP_HP} health and +${MP_DMG} damage per unit (${MP_COST} gold) until its next battle`,'Economy: stack markets into resource hexes for more gold and materials',""")
rep("""${fid==='robots'?`<h3>Factories</h3><p>${roboSpecialsHtml()}</p>`:''}""",
    """${fid==='robots'?`<h3>Factories</h3><p>${roboSpecialsHtml()}</p><h3>Max Power</h3><p>${MP_TXT()}</p>`:''}""")
rep("    <li><b>Buildings.</b> ${isRobo(0)?roboSpecialsHtml()+' ':''}",
    "    ${isRobo(0)?`<li><b>Max Power.</b> ${MP_TXT()}</li>`:''}<li><b>Buildings.</b> ${isRobo(0)?roboSpecialsHtml()+' ':''}")
rep("const mpOf=pid=>", "const MP_TXT=()=>`Unlock it once at your home castle for ${MP_UNLOCK} gold, during a Build, Advancements or Fortify. Then, in any Fortify, pay ${MP_COST} gold to give one army Max Power: +${MP_HP} health and +${MP_DMG} damage for every unit, until that army's next battle, attacking or defending. That battle spends it, and the army can't move on its next turn. Only one army can have it at a time; units that join it later don't get it.`;\nconst mpOf=pid=>")

open(p, 'w', encoding='utf8').write(s)
open(ap, 'w', encoding='utf8').write(a)
print('ok')
