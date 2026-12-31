# The world. A room is 32 by 22 cells: a text beside this file, NN-name.txt, where each
# letter is a cell or a thing. This file says what no map can: names, doors, marks.
#   # solid   = ledge you can jump through   R crust an ember breaks   B glass (gleam)
#   ^ hot air, lifts the sail
#   p the counterweight, 6 by 2 at column 13, row 16, over a hole: see ride
#   L H X Z rock, hatch or silk that a mark opens. A head from below opens H, and
#     sets its mark
#   ~ wick: an ember lights it, and the fire lights the y it leads to
#   N shade: rock while her lamp burns, air while it is out. z dusk: a ledge, only then
#   % false rock: looks like rock, and is until Falena's escape is over; then it is air.
#     & the same, with glass behind. Two by five cells, from row 13, on a side
#   g is a keeper: her touch lights it again
#   lower case marks things: s start, w wings, r ember, d gleam, t tank,
#   v sail, u snuff, which also sets the mark snuff,
#   q the last light: it asks, and she answers; see THE WAY UP in NOTES.md
#   l lamp, c crawler, e g still statue, f statue that walks, n moth
#   a spider, at the ceiling, in a cell of its own; o loose wheel
#   1 the singer, 2 salt urchin, 3 crab: the floor is two rows down
#   4 oil drop, under a ceiling, 5 bellows, 6 stove, also with the floor two down
#   7 eyes, 8 blind moth
#   9 the echo of Alva, anywhere, 0 flea, on the floor two rows down
#   k m y lamps to light: see gives; h one that only Falena minds
import os
# which game: this one, or a few rooms alone, of test/alone
GAME = os.environ.get('GAME', 'spectroid')
TOP = os.path.abspath(__file__ + '/../../..')
DIR = f'{TOP}/build/{GAME}'  # where it is made
W, H = 32, 22
# a room: the line of zones it follows, the scene behind it, its name
ROOMS = [
    # the Watch
    (0, 'moon', 'THE CLIFF'),
    (0, 'gate', 'THE GATE'),
    (0, 'chair', "KEEPER'S HOUSE"),
    (0, 'vesper', 'THE STAIR'),
    (0, 'lantern', 'THE LANTERN'),
    (0, 'chain', 'WEIGHT HOUSE'),
    # Pendulum
    (4, 'landing', 'WEIGHT LANDING'),
    (4, 'cog', 'GREAT COG'),
    (4, 'sand', 'HOURGLASS'),
    (4, 'rope', 'THE ROPE'),
    (4, 'wicks', 'WICKWORKS'),
    (4, 'lens', 'THE LENS'),
    (4, 'counter', 'COUNTERWEIGHT'),
    # Salt
    (5, 'void', 'THE FALL'),
    (5, 'portrait', 'THE GALLERY'),
    (5, 'coral', 'SALT TREE'),
    (5, 'palms', 'TWO HANDS'),
    (5, 'choir', 'THE BELL'),
    (5, 'prism', 'SALT CHIMNEY'),
    (5, 'husk', 'THE SKULL'),
    # the Press
    (6, 'elbow', 'PIPEWORKS'),
    (6, 'screw', 'SCREW PRESS'),
    (6, 'fan', 'THE TURBINE'),
    (6, 'flask', 'GLASSWORKS'),
    (6, 'oven', 'THE FURNACE'),
    (6, 'cage', 'THE RIBS'),
    (6, 'drop', 'OIL CISTERN'),
    # Pitch
    (7, 'broken', 'PITCH DARK'),
    (7, 'stair', 'NO FLOOR'),
    (7, 'gaze', 'MANY EYES'),
    (7, 'egg', 'THE NEST'),
    # Nadir
    (8, 'tail', 'THE BOTTOM'),
    (8, 'face', 'NADIR'),
    (8, 'sleeper', 'THE HEART'),
    # the secret one
    (4, 'dial', 'THE SUNDIAL'),
]

def load(n, name):
    f = '%s/%02d-%s.txt' % (os.path.dirname(os.path.abspath(__file__)), n, name.lower().replace(
        "'", '').replace(' ', '-'))
    a = [l.rstrip('\n').ljust(W) for l in open(f)]
    assert len(a) == H and all(len(l) == W for l in a), (f, 'is not 32 by 22')
    return a

names = [r[2] for r in ROOMS]
rooms = [(theme, scene, load(n, name)) for n, (theme, scene, name) in enumerate(ROOMS)]
# where each room stands on the map, across and down
at = [(0, 1), (1, 1), (2, 1), (3, 1), (3, 0), (2, 2), (2, 3), (3, 3), (4, 3), (2, 4), (3, 4),
      (4, 4), (2, 5), (2, 6), (1, 6), (0, 6), (0, 5), (1, 7), (2, 7), (0, 7), (3, 7), (4, 7),
      (4, 6), (3, 6), (5, 7), (4, 5), (5, 6), (5, 3), (5, 4), (5, 5), (6, 5), (2, 8), (3, 8),
      (4, 8), (1, 5)]
# by theme: stone, tune, colour on the map; then, if it
# changes, a mark and the theme whose line it follows until then
zones = [('watch', 'watch', 0x48, 'lamp', 9), ('salt', 'salt', 0x60),
         ('press', 'press', 0x50), ('watch', 'watch', 0x58),
         ('pendulum', 'pendulum', 0x58), ('salt', 'salt', 0x68),
         ('press', 'press', 0x50), ('pitch', 'pitch', 0x60),
         ('nadir', 'sleeper', 0x08), ('watch', 'wind', 0x48)]
# what each theme is called
regions = [
    'THE WATCH', 'OVERGROWTH', 'THE FOUNDRY', 'THE DEEP', 'PENDULUM', 'SALT', 'THE PRESS',
    'PITCH', 'NADIR', 'THE WATCH'
]
# the rooms to the north, south, west and east
near = [(None, None, None, 1), (None, None, 0, 2), (None, 5, 1, 3), (4, None, 2, None),
        (None, 3, None, None), (2, 6, None, None), (5, 9, None, 7), (None, 10, 6, 8),
        (None, None, 7, 27), (6, 12, None, 10), (7, None, 9, 11), (None, 25, 10, 28),
        (9, 13, 34, None), (12, 18, 14, 23), (None, 17, 15, 13), (16, None, None, 14),
        (None, 15, None, 34), (14, None, 19, 18), (13, None, 17, 20), (None, None, None, 17),
        (None, None, 18, 21), (22, None, 20, 24), (25, 21, 23, None), (None, None, 13, 22),
        (26, None, 21, None), (11, 22, None, 29), (29, 24, None, None), (None, 28, 8, None),
        (27, 29, 11, None), (28, 26, 25, 30), (None, None, 29, None), (None, None, None, 32),
        (None, None, 31, 33), (None, None, 32, None), (None, None, 16, 12)]
for n, r in enumerate(near):
    for side, m in enumerate(r):
        assert m is None or near[m][side ^ 1] == n, ('one way', n, m)

def secret(n, side):
    """Is the door on this side, 2 west or 3 east, false rock from here or from there? The map does not tell."""
    f = lambda n, x: any(l[x] in '%&' for l in rooms[n][2])
    m = near[n][side]
    return side > 1 and m is not None and (f(n, 0 if side == 2 else 31)
                                           or f(m, 31 if side == 2 else 0))

# what opens the cells of a letter in a room, and who waits for what: a mark, or !mark for its absence
opens = {
    2: {'L': 'house'}, 6: {'H': 'hatch'}, 7: {'R': 'crust'}, 9: {'L': 'falena'}, 10:
    {'L': 'falena', 'X': 'wick'}, 11: {'X': 'falena', 'L': 'falena2'}, 14: {'R': 'salt'}, 17:
    {'L': 'choir'}, 18: {'L': 'choir'}, 25: {'L': 'falena2'}, 32: {'L': 'first'}
}
when = {(0, 'g'): 'snuff', (10, 'o'): '!falena', (2, 'n'): 'lamp', (3, 'n'): 'lamp', (11, 'F'):
        '!falena2', (32, 'I'): '!first', (11, 'h'): 'falena2',
        # the world wakes behind her: more is awake once these are done
        (9, 'a'): 'fled', (12, '1'): 'fled', (10, '0'): 'falena2',
        (30, '9'): 'snuff'}
# the mark that each lamp sets: m by a touch, y by a shot. k is a lamp to come back to
gives = {(2, 'y'): 'house', (4, 'm'): 'lamp', (10, 'y'): 'wick', (24, 'y'): 'furnace'}
# ways nobody takes: what falls into THE BELL does not climb back
later = {(17, 'N')}
# the mark that lets the hero shoot, or None if nothing must happen first
shot = 'lamp'
# the marks in the order of the codes people have written down: only add at the end
marks = ('snuff k0 t1 furnace lamp house rise dim choir falena2 hatch t7 crust r8 falena wick k12 fled salt k15 v16 t19 k20 d23 t25 t26 k28 first').split()
# the mark without which there is no hot air in a room
blows = {n: 'furnace' for n in (1, 21, 22, 24, 25, 26)}
# the colours that a mark changes in a room, from and to: the two places over the
# way down, empty until the bell and the moth fill them
glows = {4: {'dim': (0x46, 1)}, 6: {'choir': (5, 0x46), 'falena2': (1, 0x46)}}
# the marks, all of them, without which the counterweight of a room does not go down
holds = {6: ('choir', 'falena2')}
# the story in order, for the star on the map: until this mark is there, or this room has
# been seen, she is awaited in that one. An item's mark is its letter and its room
story = [('lamp', 'THE LANTERN'), ('house', "KEEPER'S HOUSE"), ('r8', 'HOURGLASS'),
         ('crust', 'GREAT COG'), ('wick', 'WICKWORKS'), ('falena', 'THE LENS'),
         ('fled', 'THE FALL'), ('salt', 'THE GALLERY'), ('v16', 'TWO HANDS'),
         ('choir', 'THE BELL'), ('furnace', 'THE FURNACE'), ('d23', 'GLASSWORKS'),
         ('PITCH DARK', 'HOURGLASS'), ('snuff', 'THE NEST'), ('falena2', 'THE LENS'), ('THE BOTTOM', 'WEIGHT LANDING'),
         ('first', 'NADIR'), ('rise', 'THE HEART'), (None, 'THE LANTERN')]
# seen or not, these do not count once she has SNUFF: a hidden door passes them by
passed = {'PITCH DARK'}
# what to say in a room once it has been named: the powers it takes, what must be there and
# what must not, each a mark or a room that has been seen, and the words, 16 letters
# a line, with | between lines. See skills in map.asm for the keys
hints = [
    ('THE CLIFF', 0, 'THE CLIFF', 'lamp', 'MOVE A D  JUMP K'),
    ('THE GATE', 0, 'THE GATE', 'lamp', 'MAP: ENTER'),
    ("KEEPER'S HOUSE", 0, 'lamp', 'house', 'HOLD W, SHOOT: J'),
    ('WEIGHT HOUSE', 0, 'WEIGHT HOUSE', 'WEIGHT LANDING', 'STEP ON THE LIFT'),
    ('WEIGHT LANDING', 0, 'falena2', 'THE BOTTOM', 'STEP ON THE LIFT'),
    ('WEIGHT LANDING', 8, 'snuff', 'falena2', 'FALENA HOLDS IT'),
    ('GREAT COG', 4, 'GREAT COG', 'crust', 'BREAK IT: HOLD U'),
    ('WICKWORKS', 4, 'WICKWORKS', 'wick', 'BURN THE WICK: U'),
    ('THE GALLERY', 4, 'THE GALLERY', 'salt', 'BREAK IT: HOLD U'),
    ('THE FALL', 16, 'THE FALL', 'THE BELL', 'HOT AIR: HOLD K'),
    ('THE GALLERY', 16, 'THE GALLERY', 'THE BELL', 'HOT AIR: HOLD K'),
    ('SCREW PRESS', 16, 'furnace', 'THE TURBINE', 'HOT AIR: HOLD K'),
    ('THE FURNACE', 4, 'THE FURNACE', 'furnace', 'BURN THE WICK: U'),
    ('OIL CISTERN', 8, 'OIL CISTERN', 'falena2', 'LAMP OUT: KEY P'),
    ('NO FLOOR', 8, 'NO FLOOR', 'falena2', 'LAMP OUT: KEY P'),
    ('THE LENS', 8, 'snuff', 'falena2', 'BURN A LAMP: U', 'THEN YOURS OUT:P'),
    ('NADIR', 0, 'rise', None, 'BACK TO THE LIFT'),
    ('NADIR', 8, 'NADIR', 'first', 'DARK SHOWS STEPS'),
    ('THE HEART', 8, 'THE HEART', 'rise', 'IT ASKS: ANSWER ', 'YOUR LAMP: KEY P'),
    ('THE HEART', 0, 'rise', None, 'BACK TO THE LIFT'),
    ('WEIGHT HOUSE', 0, 'rise', None, 'TO THE LANTERN'),
    ('THE LANTERN', 8, 'rise', None, 'ONLY YOURS BURNS', 'LAMP OUT: KEY P'),
]
# the story in words, a page the first time she comes to a room, and '' when it is over.
# It says what happened and why, never what to do: hints do that
pages = {
    'THE CLIFF': """VESPER IS A LIGHTHOUSE
DUG DOWN INTO A CLIFF.
TONIGHT ITS LIGHT WENT OUT.

YOU ARE ALVA, THE LAST KEEPER.
GO IN. LIGHT IT AGAIN,
AND FIND OUT WHY IT DIED.""",
    "KEEPER'S HOUSE": """THE STATUES OF SALT
WERE KEEPERS, LIKE YOU.
THEY LOST THEIR LIGHT.""",
    'THE GALLERY': """THE GREAT MOTH IS FALENA.
SHE EATS LIGHT.
NOBODY KNOWS WHY.

THE OIL OF THE LAMP
COMES FROM FAR BELOW.
GO DOWN.""",
    'THE NEST': """SOMETHING LIVES UNDER VESPER:
THE SLEEPER.

FOR CENTURIES THE LAMP
HAS BURNED ITS OIL.
THE LIGHT IS KILLING IT.""",
    'THE BOTTOM': """FALENA WAS NOT YOUR ENEMY.
SHE TAKES LIGHT TO GIVE IT
TO THOSE WHO LOST THEIRS.""",
    'NADIR': """THE FIRST KEEPER BUILT VESPER.
HE WOULD KILL THE SLEEPER
SOONER THAN LET THE LIGHT
GO OUT.""",
    'THE HEART': """SHORT, SHORT, LONG.
IT WAS NEVER A WARNING.

THE SLEEPER IS ASKING:
IS ANYONE THERE?""",
    '': """YOU PUT OUT THE LIGHT
WITH YOUR OWN HANDS.
THE SLEEPER IS SAFE.

AND FOR THE FIRST TIME
VESPER SEES THE DAWN."""
}
# the rooms with the sign of a boss over the door, letter S, and the mark that quiets it
signs = {10: 'falena2', 14: 'choir', 28: 'falena2', 31: 'first'}
# the rooms where a lamp lights all the scenery, as the great lamp does: the furnace
whole = {24}
# where the great lamp of Vesper is, that goes out for good once Falena has its lens
great = 4
# the room that tells how long the night has been, once a second
dial = names.index('THE SUNDIAL')
# the rooms the sea lifts her through, from where the counterweight waits to where it is at home
climb = (31, 30, 28, 20, 24, 17, 15, 12, 8, 6)
# the way out after Falena: where it begins, and the last room, whose south is safe
flight = (11, 12)
# what falls there: where she must be, frames of warning, column, row, width. A stone
# comes from the ceiling, which has more; a ledge goes itself. She must be left of a
# column, right of one, or on the ledge
left = lambda c: c
right = lambda c: 128 + c
ON = 64

def pile(on, x, w, high, y=1, wait=28):
    return [(on, wait + i * 9, x, y, w) for i in range(high)]

def heap(x, w, high, floor=18):
    return [(1, high, x, floor - high, w)]  # there when she comes

falls = {
    11:
    pile(left(21), 14, 3, 2) + pile(left(20), 11, 2, 3) + pile(left(9), 5, 3, 1) +
    [(ON, 24, 3, 14, 5)], 10:
    heap(9, 2, 8) + heap(8, 1, 5) + heap(22, 2, 2) + pile(left(29), 26, 3, 1, 12, 28) +
    pile(left(24), 19, 3, 2) + pile(left(12), 4, 3, 1) + [(ON, 24, 5, 15, 5)], 9:
    heap(20, 2, 3) + heap(19, 1, 1) + heap(13, 1, 8) + heap(12, 1, 9) +
    pile(left(27), 16, 3, 1, 1, 42) + pile(left(17), 8, 3, 1) + [(ON, 40, 14, 15, 5)], 12:
    heap(12, 2, 3) + heap(16, 2, 8) + heap(18, 1, 4) + pile(right(6), 9 + 12, 3, 2, 1, 42) +
    pile(right(14), 22, 3, 1)
}
# a counterweight whose way down is not next door: from, to
shaft = {6: 31}

def lift(n, way):
    """The room the counterweight of n goes to, up (1) or down (2), or None."""
    m = near[n][0] if way == 1 else near[n][1]
    far = shaft.get(n) if way == 2 else next((a for a, b in shaft.items() if b == n), None)
    if far is not None: m = far
    return m if m is not None and any('p' in l for l in rooms[m][2]) else None

def ride(n):
    """Where the counterweight of room n goes, to a room that has one: 1 up, 2 down."""
    if not any('p' in l for l in rooms[n][2]): return 0
    assert [(x, y) for y in range(H) for x in range(W) if rooms[n][2][y][x] == 'p'] == [
        (x, y) for y in (16, 17) for x in range(13, 19)
    ], ('the counterweight is out of place', n)
    return (lift(n, 1) is not None) + 2 * (lift(n, 2) is not None)

# a few rooms alone take the place of some of these; changed has their numbers
whole_world = list(rooms)
alone = f'{TOP}/test/alone/{GAME}.py'
if os.path.exists(alone): exec(open(alone).read())
changed = [n for n, r in enumerate(rooms) if r is not whole_world[n]]
if changed:  # they have no story
    story = [(None, names[0])]
    hints = []
    pages = {}
