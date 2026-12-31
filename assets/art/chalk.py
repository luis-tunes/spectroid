# What the keepers drew on the walls, by scene. Nobody sees it by the light of a lamp.
# Read from the top of Vesper to the bottom they tell what the lamp burns, and who for.
#   PYTHONPATH=assets/art python3 assets/art/chalk.py    build/chalk.png, all of them
import numpy as np

Y, X = np.mgrid[0:176, 0:256] + .5

def line(*p, w=1.05):
    """A stroke through the points."""
    d = np.full(X.shape, 99.)
    for (a, b), (c, e) in zip(p, p[1:]):
        t = np.clip(((X - a) * (c - a) + (Y - b) * (e - b)) / max(
            (c - a)**2 + (e - b)**2, 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(X - a - t * (c - a), Y - b - t * (e - b)))
    return d < w

def bow(x, y, rx, ry, a=0, b=360, w=1.05):
    """Part of an ellipse, in degrees, from the right and down."""
    t = np.radians(np.linspace(a, b, 33))
    return line(*zip(x + rx * np.cos(t), y + ry * np.sin(t)), w=w)

def disc(x, y, r):
    return np.hypot(X - x, Y - y) < r

def lid(x, y, w, h):
    return bow(x, y - h * .2, w, h, 0, 180)  # an eye asleep

def keeper(x, y, lit):
    """One of the six, seen from the front. Whoever still has a light is drawn full."""
    cape = line((x - 3, y + 9), (x - 6, y + 27), (x + 6, y + 27), (x + 3, y + 9))
    hood = bow(x, y + 5, 4.6, 5)
    if lit:
        cape |= (np.abs(X - x) < 3 + (Y - y - 9) / 6) & (Y > y + 9) & (Y < y + 27)
        hood |= disc(x, y + 5, 5) & ~disc(x, y + 6, 2.6)
    return cape | hood | line((x - 2, y), (x - 5, y - 6)) | line((x + 2, y), (x + 5, y - 6))

def six():
    """Six keepers. One has light left."""
    d = np.zeros(X.shape, bool)
    for i in range(6):
        d |= keeper(148 + i * 16, 36, i == 5)
    return d

def asks():
    """An eye at the bottom, and what it says going up: short, short, long."""
    return bow(208, 88, 20, 9) | disc(208, 88, 4) | line((208, 72), (208, 69), w=1.6) | line(
        (208, 61), (208, 58), w=1.6) | line((208, 50), (208, 28), w=1.6)

def gives():
    """The great moth, and three lights that leave her for three small ones."""
    d = line((207, 38), (207, 56), w=2) | line((205, 36), (200, 28)) | line((209, 36),
                                                                            (214, 28))
    for s in (-1, 1):
        f = lambda *p: line(*((207 + s * x, y) for x, y in p))
        d |= f((2, 42), (12, 30), (24, 28), (23, 40), (14, 48), (2, 50)) | f(
            (2, 52), (14, 50), (17, 58), (9, 64), (2, 56)) | bow(207 + s * 16, 36, 2.6, 2.6)
    for x in (190, 207, 224):
        d |= disc(x, 76, 2) | line((x - 4, 94), (x, 84), (x + 4, 94), (x - 4, 94))
    return d

def burns():
    """The lamp above, the wick, and the eye it drinks from."""
    d = bow(56, 40, 8, 8) | disc(56, 40, 3) | line((56, 49), (56, 104)) | lid(56, 96, 24, 11)
    for i in range(7):
        a = np.radians(180 + 30 * i)
        d |= line((56 + 13 * np.cos(a), 40 + 13 * np.sin(a)),
                  (56 + 18 * np.cos(a), 40 + 18 * np.sin(a)))
    for i in (-1, 0, 1):
        d |= line((56 + i * 11, 109 - abs(i) * 2), (56 + i * 13, 114 - abs(i) * 3))
    return d

def dawn():
    """Vesper without a light, and the sun."""
    d = line((168, 103), (236, 103)) | bow(212, 102, 15, 15, 180, 360) | line(
        (180, 102), (182, 62), (190, 62), (192, 102)) | line((180, 61), (192, 61)) | line(
            (182, 60), (186, 53), (190, 60))
    for i in range(1, 6):
        a = np.radians(180 + 30 * i)
        d |= line((212 + 20 * np.cos(a), 102 + 20 * np.sin(a)),
                  (212 + 27 * np.cos(a), 102 + 27 * np.sin(a))) if i > 1 else False
    return d

def body():
    """All of the Sleeper, round the room: the tail to the west, the head over the pedestal.
    Nothing behind what lies on it, whose colour would show it."""
    return bow(131, 120, 105, 98, 180, 360, 1.4) | bow(99, 122, 73, 74, 180, 349, 1.4) | bow(
        204, 120, 32, 20, 0, 148, 1.4) | bow(204, 82, 16, 8, 0, 180, 1.4)

def eye():
    return bow(204, 82, 16, 9, 180, 360, 1.4) | disc(204, 81, 4.5)

# scene: what the dark shows, and what opens there for a moment
WALL = {
    'chair': (six, ), 'sand': (asks, ), 'prism': (gives, ), 'screw': (burns, ), 'egg':
    (body, eye), 'tail': (dawn, )
}

def clapper():
    return bow(48, 30, 3.5, 3.5) | line((48, 33), (48, 45)) | bow(48, 53, 8, 8) | line(
        (48, 61), (48, 66), w=2)

def moth():
    d = line((92, 38), (92, 58), w=1.6) | line((91, 36), (87, 30)) | line((93, 36), (97, 30))
    for s in (-1, 1):
        d |= line(*((92 + s * x, y) for x, y in ((2, 44), (10, 33), (18, 32), (17, 42), (9, 49),
                                                 (15, 56), (10, 63), (2, 54))))
    return d

# and what is there for all to see: two places over the way down, empty until something fills them
SOCKET = {'landing': ((clapper, 5), (moth, 1))}

def draw(back):
    """For each part its pixels, and the colour of its cells."""
    return [(f(), c)
            for f, c in zip(WALL.get(back, ()), (0x40, 0))] + [(f(), c)
                                                               for f, c in SOCKET.get(back, ())]

if __name__ == '__main__':
    from PIL import Image
    o = Image.new('L', (3 * 260, 3 * 180), 60)
    for i, b in enumerate((*WALL, *SOCKET)):
        o.paste(Image.fromarray(np.any([p for p, _ in draw(b)], 0).astype('u1') * 200),
                (i % 3 * 260, i // 3 * 180))
    o.resize((1560, 1080), 0).save('build/chalk.png')
