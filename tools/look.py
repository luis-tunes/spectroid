# Pictures to work with.
#   make look          rooms.png, as the machine shows them, and sprites.png, moves.gif
#   make look A=9      room9.png, large, with a grid
# While the rooms are newer than the tape, rooms are drawn from the text alone, at once.
import sys, os, numpy as np
from glob import glob
from PIL import Image, ImageDraw
import world, check, title
from actors import A

TINT = {
    '#': (70, 90, 110), '=': (210, 210, 210), 'R': (220, 40, 40), 'B': (220, 60, 220), '~':
    (200, 200, 0)
}

def plain(n):
    im = Image.new('RGB', (256, 176))
    d = ImageDraw.Draw(im)
    for y, l in enumerate(world.rooms[n][2]):
        for x, c in enumerate(l):
            if c in TINT:
                d.rectangle((x * 8, y * 8, x * 8 + 7, y * 8 + (2 if c == '=' else 7)), TINT[c])
            elif c != ' ':
                d.text((x * 8 + 1, y * 8 - 2), c, (255, 255, 0))
    return im

def visit(g, n):
    """Put the hero on the floor of room n and let the machine draw it."""
    x, y = min(check.stands(n), key=lambda q: (-q[1], abs(q[0] - 8)))
    g.visit(n, x * 8 - 8 & 254, y * 8 - world.TALL)
    for _ in range(3):
        g.frame()
    while g.b('mend') or g.b('fest'):  # a lamp heals her in the dark
        g.frame()
    g.put('named', 0)
    return Image.fromarray(g.rgb(g.scr())[:176])

def grid(im, k=4):
    w, h = im.size
    im = im.resize((w * k, h * k), 0)
    o = Image.new('RGB', (w * k + 24, h * k + 16), (30, 30, 30))
    o.paste(im, (24, 16))
    d = ImageDraw.Draw(o)
    for x in range(0, w // 8 + 1):
        for y in range(h // 8):
            d.line((24 + x * 8 * k, 16 + y * 8 * k, 24 + x * 8 * k, 16 + y * 8 * k + 3),
                   (120, 120, 60))
            d.line((24 + x * 8 * k, 16 + y * 8 * k, 24 + x * 8 * k + 3, 16 + y * 8 * k),
                   (120, 120, 60))
        if x < w // 8: d.text((26 + x * 8 * k, 2), str(x), (200, 200, 120))
    for y in range(h // 8):
        d.text((4, 18 + y * 8 * k), str(y), (200, 200, 120))
    return o

def sprite(k):
    v, m = A[k]
    t = np.zeros((*v.shape, 3), 'u1')
    t[:] = (0, 0, 120)
    t[m] = 0
    t[v] = 255
    return Image.fromarray(t)

def sprites(cols=10):
    n = list(A)
    o = Image.new('RGB', (cols * 100, -(-len(n) // cols) * 106), (40, 40, 40))
    d = ImageDraw.Draw(o)
    for i, k in enumerate(n):
        s = sprite(k)
        x, y = i % cols * 100 + 14, i // cols * 106 + 4
        o.paste(s.resize((s.width * 3, s.height * 3), 0), (x, y))
        d.text((x, y + 86), k, (230, 230, 230))
    o.save('sprites.png')

def moves():
    """Every numbered set of pictures, side by side, at ten a second."""
    sets = {}
    [sets.setdefault(k.rstrip('0123456789'), []).append(k) for k in A if k[-1].isdigit()]
    out = []
    for f in range(24):
        o = Image.new('RGB', (len(sets) * 80, 96), (0, 0, 120))
        for i, s in enumerate(sets.values()):
            p = sprite(s[f % len(s)])
            o.paste(p.resize((p.width * 3, p.height * 3), 0), (i * 80 + 4, 6))
        out.append(o)
    out[0].save('moves.gif', save_all=True, append_images=out[1:], duration=100, loop=0)

def stale():
    tape = world.DIR + '/spectroid.tap'
    return not os.path.exists(tape) or max(
        os.path.getmtime(f)
        for f in glob(world.TOP + '/assets/rooms/*')) > os.path.getmtime(tape)

if __name__ == '__main__':
    # the secret room is shown only to who asks for it
    todo = [int(a) for a in sys.argv[1:]] or [
        n for n in range(len(world.rooms)) if n != world.dial
    ]
    text = stale()
    os.chdir(world.DIR)
    if text:
        pics = [plain(n) for n in todo]
        print('from the text: the tape is older than the rooms')
    else:
        import game
        g = game.Game()
        g.rgb = game.rgb
        g.start()
        g.put('powers', 15)
        g.put('marks', 1 << (game.sym['M_LAMP'] & 7), game.sym['M_LAMP'] >> 3)  # lit
        pics = [visit(g, n) for n in todo]
    if len(sys.argv) > 1: [grid(p).save(f'room{n}.png') for n, p in zip(todo, pics)]
    else:
        w = 4
        o = Image.new('RGB', (w * 264, -(-len(pics) // w) * 196), (40, 40, 40))
        d = ImageDraw.Draw(o)
        for i, p in enumerate(pics):
            x, y = i % w * 264 + 4, i // w * 196 + 2
            o.paste(p, (x, y))
            d.text((x, y + 178), f'{i} {world.names[i]}', (230, 230, 230))
        o.resize((o.width * 2, o.height * 2), 0).save('rooms.png')
        sprites()
        moves()
        import game
        Image.fromarray(game.rgb(title.scr)).resize((768, 576), 0).save('title.png')
