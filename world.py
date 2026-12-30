# The world: rooms of 32x22 cells, joined by near.
#   # solid   = ledge you can jump through   R crust an ember breaks   B glass (gleam)
#   ^ hot air, lifts the sail
#   p the counterweight, 6 by 2 at column 13, row 16, over a hole: see ride
#   L H X rock, hatch or silk that a mark opens. A head from below opens H, and
#     sets its mark
#   ~ wick: an ember lights it, and the fire lights the y it leads to
#   lower case marks things: s start, w wings, r ember, d gleam, t tank
#   l lamp, c crawler, e g still statue, f statue that walks, n moth, i idol
#   a spider, at the ceiling, in a cell of its own; o loose wheel
#   k m y lamps to light: see gives
W,H=32,22
def room(theme,back,art): 
    a=[l.ljust(W)[:W] for l in art.strip('\n').split('\n')]; assert len(a)==H,(back,len(a)); return theme,back,a
F='#'*32
def mk(theme,back,floor=18,left=None,right=None,top=None,bottom=None,ceil=2,put=()):
    """left/right: row where the opening's floor is; top/bottom: (x0,x1) holes."""
    g=[[' ']*W for _ in range(H)]
    for x in range(W):
        for y in range(ceil): g[y][x]='#'
        for y in range(floor,H): g[y][x]='#'
    for x,o in((0,left),(1,left),(W-2,right),(W-1,right)):
        for y in range(H):
            g[y][x]='#'
        if o is not None:
            for y in range(o-5,o): g[y][x]=' '
    if top: 
        for y in range(ceil): 
            for x in range(*top): g[y][x]=' '
    if bottom:
        for y in range(H):
            for x in range(bottom[0]-4,bottom[1]+4):
                if floor<=y<20: g[y][x]=' '
            if y>=20:
                for x in range(*bottom): g[y][x]=' '
    for x,y,s in put:
        for i,l in enumerate(s.split('|')):
            for j,c in enumerate(l):
                if c!='.': g[y+i][x+j]=' ' if c=='_' else c
    return theme,back,[''.join(r) for r in g]
D='RR|RR|RR|RR|RR'; B='BB|BB|BB|BB|BB'; S='####|####'; HOLE='______|______|______|______'
rooms=[
 # the Watch
 mk(0,'moon', right=18,ceil=0,put=[(4,15,'s'),(13,16,S),(19,14,'====='),(25,16,'g')]),
 mk(0,'gate', left=18,right=18,put=[(14,16,S),(15,14,'e'),(20,16,'f'),(12,7,'========'),(21,3,'|'.join(['^^^^']*15)),(15,5,'t')]),
 mk(0,'chair',left=18,right=18,put=[(13,18,HOLE),(13,18,'LLLLLL|LLLLLL'),(15,10,'y'),(5,17,'k'),(21,16,'f'),(10,8,'n')]),
 mk(0,'spire',left=18,top=(22,28),put=[(7,15,'====='),(14,12,'====='),(21,9,'====='),(13,7,'====='),(21,5,'====='),(17,10,'n')]),
 mk(0,'lantern',put=[(22,18,HOLE),(22,18,'==='),(8,16,'######|######'),(10,13,'m'),(3,14,'===')]),
 mk(0,'chain',top=(13,19),put=[(13,18,HOLE),(6,14,'====='),(13,11,'======'),(20,9,'====='),(13,6,'======')]),
 # below the weight, rooms of before, until their zones are drawn
 mk(1,'bell', right=8,put=[(24,8,'########|########'),(18,12,'====='),(24,15,'===='),(12,16,'####|####'),(13,14,'r')]),
 mk(1,'ribs',  left=8,right=18,top=(13,19),bottom=(13,19),put=[(0,8,'#####|#####'),(12,6,'========'),(22,9,'====='),(12,12,'========'),(21,15,'====='),(5,16,'===='),(24,7,'w')]),
 mk(1,'garden',left=18,right=18,put=[(8,15,'====='),(14,11,'======'),(23,14,'====='),(12,17,'c'),(16,5,'l')]),
 mk(1,'skull', left=18,put=[(20,13,'====='),(13,9,'====='),(24,6,'######|######'),(27,4,'t'),(18,17,'c'),(8,6,'l')]),
 mk(1,'tree',right=18,put=[(30,13,D),(6,13,'######|######'),(8,11,'t'),(14,16,'===='),(20,17,'c')]),
 mk(1,'helix',  left=18,right=18,top=(13,19),bottom=(20,26),put=[(12,6,'========'),(4,9,'====='),(22,9,'====='),(12,12,'======='),(5,15,'====='),(0,13,D),(8,6,'l')]),
 mk(2,'turbine',left=18,right=18,put=[(7,15,'====='),(15,12,'======'),(24,15,'===='),(30,13,D),(12,17,'c'),(23,6,'l')]),
 mk(2,'glass', left=18,put=[(0,13,D),(15,16,'####|####'),(16,14,'d')]),
 mk(2,'eye',   right=18,put=[(10,13,'######|######'),(12,11,'t'),(18,16,'====')]),
 mk(2,'pipes', left=18,right=18,top=(20,26),put=[(19,6,'========'),(10,8,'======'),(18,12,'====='),(10,15,'====='),(30,13,B),(0,13,B),(6,17,'c')]),
 mk(2,'heart',left=18,right=18,put=[(6,15,'===='),(14,13,'===='),(22,15,'===='),(10,6,'l'),(15,17,'c')]),
 mk(3,'idol',  left=18,floor=18,ceil=0,put=[(24,14,'======'),(2,14,'======'),(15,8,'i')]),
]
names=['THE CLIFF','THE GATE',"KEEPER'S HOUSE",'THE STAIR','THE LANTERN','WEIGHT HOUSE',
 'ARMOURY','RIB SHAFT','BONE GARDEN','SKULL NEST','SILENT GARDEN','DEEP SHAFT','TURBINE','SHRINE OF GLEAM','THE EYE','PIPE HALL','ENGINE','NADIR']
# where each room stands on the map, across and down
at=[(0,1),(1,1),(2,1),(3,1),(3,0),(2,2),(1,3),(2,3),(3,3),(4,3),(1,4),(2,4),(3,4),(4,4),(1,5),(2,5),(3,5),(4,5)]
# by theme: stone, tune, colour on the map, whether the lamps spit; then, if it
# changes, a mark and the theme whose line it follows until then
zones=[('watch','watch',0x48,0,'lamp',4),('salt','salt',0x60,1),('press','press',0x50,1),('watch','watch',0x58,1),('watch','wind',0x48,0)]
# what each theme is called
regions=['THE WATCH','OVERGROWTH','THE FOUNDRY','THE DEEP','THE WATCH']
# the rooms to the north, south, west and east
near=[(None,None,None,1),(None,None,0,2),(None,5,1,3),(4,None,2,None),(None,3,None,None),(2,7,None,None),
 (None,None,None,7),(5,11,6,8),(None,None,7,9),(None,None,8,None),
 (None,None,None,11),(7,15,10,12),(None,None,11,13),(None,None,12,None),
 (None,None,None,15),(11,None,14,16),(None,None,15,17),(None,None,16,None)]
for n,r in enumerate(near):
    for side,m in enumerate(r): assert m is None or near[m][side^1]==n,('one way',n,m)
# what opens the cells of a letter in a room, and who waits for what: a mark, or !mark for its absence
opens={2:{'L':'house'},10:{'R':'red'},11:{'R':'red'},12:{'R':'blue'},13:{'R':'blue'}}
when={(0,'g'):'snuff',(2,'n'):'lamp',(3,'n'):'lamp'}
# the mark that each lamp sets: m by a touch, y by a shot. k is a lamp to come back to
gives={(2,'y'):'house',(4,'m'):'lamp'}
# the mark that lets the hero shoot, or None if nothing must happen first
shot='lamp'
def ride(n):
    """Where the counterweight of room n goes, to a neighbour that has one: 1 up, 2 down."""
    has=lambda m:m is not None and any('p' in l for l in rooms[m][2])
    if not has(n): return 0
    assert [(x,y) for y in range(H) for x in range(W) if rooms[n][2][y][x]=='p']==[(x,y) for y in(16,17) for x in range(13,19)],('the counterweight is out of place',n)
    return has(near[n][0])+2*has(near[n][1])
