# The world of spectroid as data, and proof that it can always be finished.
# room: name, column, row, kind (M landmark, c calm), backdrop
R = {
    'V1': ('THE CLIFF', 0, 1, 'M', 'moon'), 'V2': ('THE GATE', 1, 1, 'M', 'gate'), 'V3':
    ("KEEPER'S HOUSE", 2, 1, 'c', 'new'), 'V4': ('THE STAIR', 3, 1, 'M', 'spire'), 'V5':
    ('THE LANTERN', 3, 0, 'M', 'new'), 'V6': ('WEIGHT HOUSE', 2, 2, 'c', 'new'), 'P1':
    ('WEIGHT LANDING', 2, 3, 'c',
     'new'), 'P2': ('GREAT COG', 3, 3, 'c', 'new'), 'P3': ('HOURGLASS', 4, 3, 'M', 'glass'),
    'P4': ('THE ROPE', 2, 4, 'c', 'helix'), 'P5': ('WICKWORKS', 3, 4, 'c', 'new'), 'P6':
    ('THE LENS', 4, 4, 'M', 'eye'), 'P7': ('COUNTERWEIGHT', 2, 5, 'c', 'new'), 'S1':
    ('THE FALL', 2, 6, 'c', 'new'), 'S2': ('THE GALLERY', 1, 6, 'c', 'new'), 'S3':
    ('SALT TREE', 0, 6, 'M', 'tree'), 'S4': ('TWO HANDS', 0, 5, 'M', 'hands'), 'S5':
    ('THE BELL', 1, 7, 'M', 'bell'), 'S6': ('SALT CHIMNEY', 2, 7, 'c',
                                            'new'), 'S7': ('THE SKULL', 0, 7, 'c', 'skull'),
    'L1': ('PIPEWORKS', 3, 7, 'M', 'pipes'), 'L2': ('SCREW PRESS', 4, 7, 'c', 'new'), 'L3':
    ('THE TURBINE', 4, 6, 'M', 'turbine'), 'L4': ('GLASSWORKS', 3, 6, 'c', 'new'), 'L5':
    ('THE FURNACE', 5, 7, 'c', 'new'), 'L6': ('THE RIBS', 4, 5, 'M',
                                              'ribs'), 'L7': ('OIL CISTERN', 5, 6, 'c', 'new'),
    'B1': ('PITCH DARK', 5, 3, 'c', 'garden'), 'B2': ('NO FLOOR', 5, 4, 'c', 'new'), 'B3':
    ('MANY EYES', 5, 5, 'c', 'new'), 'B4': ('THE NEST', 6, 5, 'c',
                                            'new'), 'X1': ('THE SUNDIAL', 1, 5, 'c', 'new'),
    'N1': ('THE BOTTOM', 2, 8, 'c',
           'new'), 'N2': ('NADIR', 3, 8, 'M', 'idol'), 'N3': ('THE HEART', 4, 8, 'M', 'heart')
}
W = 'LAMP FLAME EMBER FALENA1 SAIL CHOIR FURNACE GLEAM SNUFF FALENA2 FIRST HATCH RUBBLE'.split()
# from, to, needed one way, needed the other way (None: no way)
E = [('V1', 'V2', '', ''), ('V2', 'V3', '', ''), ('V3', 'V4', '', ''), ('V4', 'V5', '', ''),
     ('V3', 'V6', 'FLAME', 'FLAME'), ('V6', 'P1', '', ''), ('P1', 'P2', '', ''),
     ('P2', 'P3', '', ''), ('P2', 'P5', 'EMBER', 'EMBER'),
     ('P5', 'P6', '!FALENA1|FALENA2', 'FALENA2'), ('P5', 'P4', 'RUBBLE', 'RUBBLE'),
     ('P1', 'P4', 'HATCH', 'SAIL'), ('P4', 'P7', '', 'SAIL'), ('P7', 'S1', '', ''),
     ('S1', 'S2', '', ''), ('S2', 'S3', 'EMBER', 'EMBER'), ('S3', 'S4', '', ''),
     ('S2', 'S5', 'SAIL', None), ('S5', 'S6', 'CHOIR', 'CHOIR'),
     ('S5', 'S7', 'CHOIR GLEAM', 'CHOIR GLEAM'), ('S1', 'S6', 'SAIL', 'SAIL'),
     ('S6', 'L1', '', ''), ('L1', 'L2', '', ''), ('L2', 'L5', '', ''),
     ('L2', 'L3', 'SAIL FURNACE', ''), ('L3', 'L4', '', ''), ('L4', 'S1', 'GLEAM', 'GLEAM'),
     ('L3', 'L6', 'SAIL FURNACE', ''), ('L6', 'P6', 'FALENA2 SAIL', 'FALENA2'),
     ('L5', 'L7', 'GLEAM', 'GLEAM'), ('S4', 'X1', 'FALENA1', 'FALENA1'),
     ('X1', 'P7', 'FALENA1', 'FALENA1'), ('L6', 'B3', 'FALENA1 GLEAM', 'FALENA1 GLEAM'),
     ('L7', 'B3', 'SNUFF SAIL', 'SNUFF'), ('P3', 'B1', 'GLEAM', 'GLEAM'),
     ('B1', 'B2', '', 'SAIL'), ('B2', 'B3', '', 'SAIL'), ('B3', 'B4', '', 'SNUFF'),
     ('B2', 'P6', 'SNUFF', 'FALENA2'), ('P1', 'N1', 'CHOIR FALENA2', 'CHOIR FALENA2'),
     ('N1', 'N2', '', ''), ('N2', 'N3', 'FIRST', 'FIRST')]
# where, what happens, needed, moved to
A = [
    ('V5', 'LAMP', '', None),
    ('V5', 'FLAME', 'LAMP', None),
    ('P3', 'EMBER', 'FLAME', None),
    ('P6', 'FALENA1', 'FLAME EMBER', 'S1'),  # the escape: P6 P5 P4 P7, and the jump
    ('S4', 'SAIL', '', None),
    ('S5', 'CHOIR', 'EMBER SAIL', None),
    ('L5', 'FURNACE', 'EMBER', None),
    ('L4', 'GLEAM', '', None),
    ('B4', 'SNUFF', '', None),
    ('P6', 'FALENA2', 'FALENA1 EMBER SNUFF', None),
    ('N2', 'FIRST', 'SAIL GLEAM SNUFF', None),
    ('P4', 'HATCH', 'SAIL', None),
    ('P5', 'RUBBLE', 'EMBER FALENA1', None)
]
# optional: vessels of life and salt keepers
O = [('P2', 'vial 1', 'EMBER'), ('L6', 'vial 2', ''), ('S7', 'vial 3', ''),
     ('L7', 'vial 4', ''), ('V2', 'vial 5', 'SAIL FURNACE'), ('S3', 'keeper 1', 'SAIL'),
     ('P7', 'keeper 2', 'SAIL'), ('L1', 'keeper 3', 'GLEAM'), ('B2', 'keeper 4', 'SNUFF'),
     ('V1', 'keeper 5', 'SNUFF')]
SAVE = 'V3 P1 P5 S1 S6 L1 B2 N1'.split()  # lamps: where you return when you fall
END = 'N3'

def ok(need, f):
    return need is not None and all(
        any((t[1:] not in f) if t[0] == '!' else t in f for t in w.split('|'))
        for w in need.split())

def step(s, E, A):
    r, f = s
    for a, b, x, y in E:
        if r == a and ok(x, f): yield b, f
        if r == b and ok(y, f): yield a, f
    for a, g, x, to in A:
        if r == a and g not in f and ok(x, f): yield to or r, f | {g}

def explore(E, A):
    s0 = ('V1', frozenset())
    nx = {}
    todo = [s0]
    while todo:
        s = todo.pop()
        if s in nx: continue
        nx[s] = set(step(s, E, A))
        todo += nx[s]
    return nx

def back(nx, good):
    pr = {s: [] for s in nx}
    for s in nx:
        for t in nx[s]:
            pr[t].append(s)
    seen = set()
    todo = [s for s in nx if good(s)]
    while todo:
        s = todo.pop()
        if s in seen: continue
        seen.add(s)
        todo += pr[s]
    return seen

def stuck(E, A):
    nx = explore(E, A)
    return len(nx), [s for s in nx if s not in back(nx, lambda s: s[0] == END)] if any(
        s[0] == END for s in nx) else list(nx)

def falls(E, A):
    # the same, but you may fall at any time and wake at the last lamp, keeping what you have
    s0 = ('V1', frozenset(), 'V1')
    nx = {}
    todo = [s0]
    while todo:
        s = todo.pop()
        if s in nx: continue
        r, f, l = s
        nx[s] = {(q, g, q if q in SAVE else l)
                 for q, g in step((r, f), E, A)} | {(l, f, l)}
        todo += nx[s]
    g = back(nx, lambda s: s[0] == END)
    return len(nx), [s for s in nx if s not in g]

def main():
    from collections import deque
    # shape
    for a, b, x, y in E:
        d = abs(R[a][1] - R[b][1]) + abs(R[a][2] - R[b][2])
        far = (a, b) in (('P1', 'N1'), )
        assert d == 1 or far, (a, b)
    assert len({r[1:3] for r in R.values()}) == len(R)
    n = {r: sum(r in e[:2] for e in E)
         for r in R}
    assert max(n.values()) <= 4, n
    assert all(len(r[0]) <= 16 for r in R.values())
    print(len(R), 'rooms', sum(r[3] == 'M' for r in R.values()), 'landmarks', len(E), 'links')
    print('flags', len(R) + len(W) + len(O) + 3)
    m, bad = stuck(E, A)
    print('states', m, 'stuck', len(bad))
    assert not bad
    nx = explore(E, A)
    assert {r for r, _ in nx} == set(R)
    for r, o, x in O:
        g = back(nx, lambda s: s[0] == r and ok(x, s[1]))
        assert len(g) == len(nx), o
    # the proof can fail
    broken = [e for e in E if e[:2] not in (('P7', 'S1'), ('L6', 'B3'), ('X1', 'P7'))]
    assert stuck(broken, A)[1]
    print('every optional find can be had from every state')
    m, bad = falls(E, A)
    print('with falls', m, 'stuck', len(bad))
    assert not bad
    # orders in which things can happen
    par = {}
    q = deque([('V1', frozenset())])
    par[q[0]] = None
    while q:
        s = q.popleft()
        if s[0] == END: break
        for t in sorted(nx[s], key=str):
            if t not in par:
                par[t] = s
                q.append(t)
    p = []
    while s:
        p.append(s)
        s = par[s]
    p = p[::-1]
    o = []
    for a, b in zip(p, p[1:]):
        o.append(b[0] if a[1] == b[1] else '+'.join(b[1] - a[1]) +
                 ('' if a[0] == b[0] else '>' + b[0]))
    print('shortest', len([1 for a, b in zip(p, p[1:]) if a[0] != b[0]]), 'moves:',
          ' '.join(['V1'] + o))
    order = set()

    def walk(f, got):
        new = {next(iter(t[1] - s[1])) for s in nx if s[1] == f for t in nx[s] if t[1] != f}
        k = [g for g in new]
        if not k:
            order.add(got)
            return
        for g in k:
            walk(f | {g}, got + (g, ) if g not in ('HATCH', 'RUBBLE') else got)

    walk(frozenset(), ())
    print('orders', len(order))
    [print('  ', ' '.join(o)) for o in sorted(order)]
    # the check itself: each single link lost must be noticed or be a spare
    crit = [f'{a}-{b}' for i, (a, b, _, _) in enumerate(E) if stuck(E[:i] + E[i + 1:], A)[1]]
    print('links the game cannot lose', len(crit), 'spare',
          sorted({f'{a}-{b}'
                  for a, b, _, _ in E} - set(crit)))

if __name__ == '__main__': main()
