"""Puts the 3D-rendered Pterodactyl into arena.html: a flapping sheet like the Bat's (16 wingbeat frames, looped every
0.4 s as before) plus 8 dive-attack frames played during its lunge (impact frame at strikeAt)."""
import json, sys
P = sys.argv[1] if len(sys.argv) > 1 else 'arena.html'
s = open(P, encoding='utf-8').read(); g = json.load(open('dev/rig/game3d/ptero_sheet.json'))
def rep(old, new):
    global s
    assert s.count(old) == 1, (old[:70], s.count(old)); s = s.replace(old, new)
fw, fh = g['frame']
rep(".mms.fls.mms-griffin,.mms.fls.mms-dragon{background-size:2400% 100%}   /* 24 frames */",
    ".mms.fls.mms-griffin,.mms.fls.mms-dragon{background-size:2400% 100%}   /* 24 frames */\n"
    f".mms-ptero{{aspect-ratio:{fw}/{fh}}}.mms.fls.mms-ptero{{background-size:{g['frames']*100}% 100%}}.fighter.blue .mms-ptero{{background-image:url('dino/ptero_sheet3d_blue.webp')}}"
    ".fighter.red .mms-ptero{background-image:url('dino/ptero_sheet3d_red.webp')}   /* 3D-rendered: 16 wingbeat frames, then 8 dive-attack frames */")
rep("  ptero:{label:'Pterodactyl',cost:5,hp:10,dmg:5,rate:1.5,range:3.5,speed:7.02,w:2.961,ratio:1.2717,aimFrac:0.352,ranged:false,",
    f"  ptero:{{label:'Pterodactyl',cost:5,hp:10,dmg:5,rate:1.5,range:3.5,speed:7.02,w:2.961,artW:{g['artW']:.3f},ratio:{g['ratio']:.4f},aimFrac:0.38,"
    f"sheet:{g['frames']},sheetClass:'mms fls mms-ptero',flapSheet:true,flapN:16,atkFrames:16,atkSteps:{json.dumps(g['atkSteps']).replace(' ', '')},ranged:false,")
# flapping sheets: a unit with attack frames (the Pterodactyl) plays them during its lunge; the wingbeat loops over its
# first flapN frames only. Landed units without a walk cycle stand on frame 0 (it read walkCycle when they had none)
rep("        fr=f.dead?(f.frame||0):ld?((f.walking&&!over&&!(f.stun>0))?1+Math.floor(f.phase/9/f.T.walkCycle*8)%8:0)   // landed: walking, or standing still\n"
    "          :Math.floor(((clock+(f.wph??(f.wph=f.phase)))/(so?f.T.soar.period:f.T.flap))*f.T.sheet)%f.T.sheet;",
    "        const FN=f.T.flapN||f.T.sheet;\n"
    "        fr=f.dead?(f.frame||0):ld?((f.walking&&!over&&!(f.stun>0)&&f.T.walkCycle)?1+Math.floor(f.phase/9/f.T.walkCycle*8)%8:0)   // landed: walking, or standing still\n"
    "          :(f.T.atkFrames&&f.lunge>=0&&!over&&!(f.stun>0))?(()=>{ const q=f.lunge/f.T.lungeDur, S=f.T.atkSteps; let k=S.findIndex(v=>q<v); if(k<0) k=S.length; return f.T.atkFrames+k; })()   // Pterodactyl: its dive\n"
    "          :Math.floor(((clock+(f.wph??(f.wph=f.phase)))/(so?f.T.soar.period:f.T.flap))*FN)%FN;")
rep("  if(k==='alamo') stems.add('dino/alamo');", "  if(k==='alamo') stems.add('dino/alamo');\n  if(k==='ptero') stems.add('dino/ptero');   // its 3D sheet (its still pictures are built in)")
open(P, 'w', encoding='utf-8').write(s); print('ok')
