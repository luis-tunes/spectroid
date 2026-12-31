# Films a whole game, picture and sound exactly as the machine makes them.
import subprocess
from journey import *
from ay import render, save

class Rec(Port):
    def __init__(s, sim):
        super().__init__(sim)
        s.on = False
        s.shape = -1
        s.S = []
        s.R = []

    def write_port(s, r, port, v, *a):
        super().write_port(r, port, v)
        if s.on and port & 0xC002 == 0x8000:
            if s.outfffd == 0: s.shape = -1
            elif s.outfffd == 13: s.shape = v
            elif s.outfffd == 10:
                s.R.append(s.ay[:13] + [s.shape])
                m = s.simulator.memory
                s.S.append(bytes(m[a] for a in range(16384, 23296)))

class Shooter(Walker):
    def f(s, k=''):
        g = s.g
        x, y = g.b('hero', 3), g.b('hero', 5)
        face = g.b('face')
        if g.b('where') != room('NADIR') and '_' not in k and s.n % 9 == 0:
            for o in ('foe0', 'foe1', 'foe2'):
                dx, dy = g.b(o, 3) - x, g.b(o, 5) + 8 - y - 12
                up = 'W' if dy < 0 else 'D'
                if not g.b(o) or 'S' in k or 'A' in k: continue
                if abs(dy) < 13 and (dx > 0) == (face == 1):
                    k += '_'
                    break
                if ('P' in k and dx > 0 or 'O' in k and dx < 0) and abs(
                        abs(dx) - abs(dy)) < 20 or not set(k) & set('OP') and abs(dx) < 14:
                    k += up + '_'
                    break
        super().f(k)

def write(p, name):
    S, R = p.S, np.array(p.R)
    print(len(S) / 50.02, 's')
    save('film.wav', render(R, fps=50.02))
    f = subprocess.Popen([
        'ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s',
        '256x192', '-r', '50.02', '-i', '-', '-i', 'film.wav', '-vf',
        'pad=288:216:16:12,scale=1152:864:flags=neighbor', '-c:v', 'libx264', '-preset',
        'veryfast', '-tune', 'animation', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac',
        '-b:a', '160k', '-shortest', '-movflags', '+faststart', name
    ],
                         stdin=subprocess.PIPE)
    for s in S:
        f.stdin.write(rgb(s).tobytes())
    f.stdin.close()
    f.wait()

if __name__ == '__main__':
    g = Game()
    g.p = Rec(g.z)
    g.z.set_tracer(g.p)
    g.p.on = True
    for i in range(170):
        g.to('title')
    g.keys('_')
    g.to('main')
    g.keys('')
    w = Shooter(g)
    [w.f('') for _ in range(50)]
    journey(w)
    g.keys('E')
    g.to('map.draw')
    g.keys('')
    for i in range(100):
        g.to('map.draw')
    g.keys('P')
    g.to('main')
    g.keys('')
    fight(w)
    [w.f('') for _ in range(420)]
    write(g.p, 'spectroid.mp4')
