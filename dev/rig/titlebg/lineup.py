"""A reference sheet of every in-game unit (for OpenArt to paint from): Dinosaurs and Mammals blue, Robots and Mythical red,
each at a clear pose, on a flat grey background, no text."""
import sys; sys.argv = ['x', 'bg.jpg', '/dev/null']
exec(open('compose.py').read().split('# ================== the armies')[0])
from PIL import Image
rows = [
 [('alamo', 6, 'blue', None), ('stego', 9, 'blue', None), ('trike', 4, 'blue', None), ('mega', 12, 'blue', None), ('pachy', 3, 'blue', None), ('dilo', 15, 'blue', None), ('ptero', 2, 'blue', 'walk')],
 [('eleph', 6, 'blue', None), ('rhino', 27, 'blue', None), ('ape', 4, 'blue', None), ('porc', 6, 'blue', None), ('bat', 3, 'blue', None), ('gbat', 2, 'blue', None)],
 [('tank', 2, 'red', 9), ('knight', 3, 'red', None), ('longbow', 8, 'red', None), ('archer', 11, 'red', None), ('brawler', 5, 'red', None)],
 [('dragon', 6, 'red', 'breath'), ('griffin', 3, 'red', 'hover'), ('minotaur', 5, 'red', None), ('mage', 21, 'red', None), ('minion', 1, 'red', None)],
]
names = ['dinosaurs', 'mammals', 'robots', 'mythical']
for r, row in enumerate(rows):
    W_, H_ = 2400, 1350; board = Image.new('RGB', (W_, H_), (128, 128, 128))
    n = len(row); cols = 3 if n <= 6 else 4; nr = (n + cols - 1) // cols; cw, rh = W_ // cols, H_ // nr
    for c, (u, i, t, s_) in enumerate(row):
        gx, gy = c % cols, c // cols
        f, fu = frame(u, i, t, s_); m = f[..., 3] > 8; ys, xs = np.nonzero(m); f = f[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        im = Image.fromarray(f)
        if t == 'red': im = im.transpose(Image.FLIP_LEFT_RIGHT)
        k = min((cw - 50) / im.width, (rh - 50) / im.height); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
        board.paste(im, (gx * cw + (cw - im.width) // 2, gy * rh + (rh - im.height) // 2), im)
    board.save(f'/mnt/user-data/outputs/units_{names[r]}.png'); print(names[r])
