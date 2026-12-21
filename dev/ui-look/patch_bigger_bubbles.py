# Bigger round buttons for recruiting units and building (Ethan, 2026-12-21: "make the buttons for purchasing units and or
# building bigger please"). Every button round the hex (units, buildings, advancements, the Mythical's) grows by BUB_K:
# the circle (R in placeBubbles) and everything inside it (the .bub font size; pictures and words are sized in em).
# The layout (bubLayout) already moves bigger buttons out into open space round the hex.
import sys
K = 1.4
p = sys.argv[1]; s = open(p, encoding='utf8').read()
def rep(a, b):
    global s
    if a not in s: raise SystemExit('not found: ' + a[:70])
    s = s.replace(a, b, 1)
rep("transition:transform .22s cubic-bezier(.2,1.4,.4,1),opacity .15s;font-size:.78em;line-height:1}",
    f"transition:transform .22s cubic-bezier(.2,1.4,.4,1),opacity .15s;font-size:calc(.78em * var(--bubk,{K}));line-height:1}}")
rep("f=(slots[+i].vi==null||p.r<R-.01)?`;font-size:calc(.78em * ${(p.r/R).toFixed(3)})`:'';",
    f"f=(slots[+i].vi==null||p.r<R-.01)?`;font-size:calc(.78em * var(--bubk,{K}) * ${{(p.r/R).toFixed(3)}})`:'';")
rep("const fs=parseFloat(getComputedStyle($('#stage')).fontSize)||14, R=2.3*fs, stem=.8*fs;",
    f"const fs=parseFloat(getComputedStyle($('#stage')).fontSize)||14, R=2.3*BUB_K*fs, stem=.8*fs;   // BUB_K: the buttons {K}x bigger (Ethan, 2026-12-21)")
rep("function placeBubbles(show){", f"const BUB_K={K};\nfunction placeBubbles(show){{")
open(p, 'w', encoding='utf8').write(s); print('ok')
