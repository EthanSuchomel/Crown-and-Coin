# Builds a seamless grass texture for the arena from the board's own hex grass art (Ethan, 2026-12-20: "match the board's
# look"). The board draws each grass hex as a soft-edged tile (HEX_TERRAIN.soft.grass, drawn 1.1x so neighbours overlap) with
# its crisp hex tile on top. Here the same tiles are laid on the board's hex grid (pointy-top, radius 128 px: columns 222 px
# apart, rows 192 px, every other row shifted half a column) over a 3x3 block of periods, in one fixed order, and the middle
# period is cut out, so the texture repeats with no seam. Period: 4 columns x 2 rows = 888 x 384 px, 8 hexes, the 3 grass
# variants (and mirrored copies) spread round it.
import sys
from PIL import Image, ImageOps
HEX='hex'; W,DY=222,192; PC,PR=4,2; PW,PH=PC*W,PR*DY
soft=[Image.open(f'{HEX}/soft{k}.png').convert('RGBA') for k in range(3)]
hard=[Image.open(f'{HEX}/grass{k}.png').convert('RGBA') for k in range(3)]
VAR=[(0,0),(1,0),(2,1),(1,1),(2,0),(0,1),(1,0),(2,1)]   # (variant, mirrored) per hex of the period, row by row
def tile(im,m,scale):
    if m: im=ImageOps.mirror(im)
    if scale!=1: im=im.resize((round(im.width*scale),round(im.height*scale)),Image.LANCZOS)
    return im
S=[[tile(soft[v],m,1.1) for v,m in [VAR[i]]][0] for i in range(8)]
Hd=[[tile(hard[v],m,1.0) for v,m in [VAR[i]]][0] for i in range(8)]
P=300   # margin so every tile lands inside the canvas
big=Image.new('RGBA',(PW*3+2*P,PH*3+2*P),(42,85,41,255))
def centres():
    for r in range(-1,PR*3+1):
        for c in range(-1,PC*3+1):
            x=c*W+(W//2 if r%2 else 0); y=r*DY
            yield r,c,x,y
use_hard='--hard' in sys.argv
for layer in ([S,Hd] if use_hard else [S]):
    for r,c,x,y in centres():
        i=(r%PR)*PC+(c%PC); t=layer[i]
        big.alpha_composite(t,(P+x+W//2-t.width//2, P+y+DY*2//3-t.height//2))   # (x, y): the hex's top-left corner on the grid
out=big.crop((P+PW,P+PH,P+2*PW,P+2*PH)).convert('RGB')
out.save('arena_grass.png'); out.save('arena_grass.jpg',quality=86,optimize=True)
# a 2x2 preview to check for seams
pv=Image.new('RGB',(PW*2,PH*2)); [pv.paste(out,(x*PW,y*PH)) for x in range(2) for y in range(2)]; pv.save('preview.jpg',quality=85)
import os; print(out.size, os.path.getsize('arena_grass.jpg'))
