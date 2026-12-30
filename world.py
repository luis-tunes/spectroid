# The world: rooms of 32x22 cells, joined by near.
#   # solid   = ledge you can jump through   R rocket door   B barrier (dash)
#   L H X rock, hatch or silk that a mark opens
#   lower case marks things: s start, w wings, r rockets, d dash, t tank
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
D='RR|RR|RR|RR|RR'; B='BB|BB|BB|BB|BB'
rooms=[
 mk(0,'moon',  right=18,ceil=0,put=[(6,15,'s'),(0,0,'##|##|##|##|##|##|##|##'),(14,16,'####|####'),(20,14,'=====')]),
 mk(0,'gate',  left=18,right=18,bottom=(13,19),put=[(20,9,'l'),(24,17,'c')]),
 mk(0,'spire', left=18,right=12,put=[(9,15,'====='),(16,12,'====='),(23,12,'#########|#########|#########|#########|#########|#########'),(12,17,'c'),(19,6,'l')]),
 mk(0,'hands', left=12,floor=18,put=[(0,12,'#######|#######|#######|#######|#######|#######'),(15,16,'####|####'),(16,14,'w'),(10,15,'===')]),
 mk(1,'bell', right=8,put=[(24,8,'########|########'),(18,12,'====='),(24,15,'===='),(12,16,'####|####'),(13,14,'r')]),
 mk(1,'ribs',  left=8,right=18,top=(13,19),bottom=(13,19),put=[(0,8,'#####|#####'),(12,6,'========'),(22,9,'====='),(12,12,'========'),(21,15,'====='),(5,16,'====')]),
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
names=['CRASH SITE','THE GATE','BROKEN SPIRE','SHRINE OF WINGS','ARMOURY','RIB SHAFT','BONE GARDEN','SKULL NEST','SILENT GARDEN','DEEP SHAFT','TURBINE','SHRINE OF HASTE','THE EYE','PIPE HALL','ENGINE','NADIR']
# where each room stands on the map, across and down
at=[(n%4,n//4) for n in range(len(rooms))]
# by theme: stone, tune, colour on the map, whether the lamps spit; then, if it
# changes, a mark and the theme whose line it follows until then
zones=[('watch','surface',0x48,0),('salt','overgrowth',0x60,1),('press','foundry',0x50,1),('watch','surface',0x58,1)]
# the rooms to the north, south, west and east
near=[(None,None,None,1),(None,5,0,2),(None,None,1,3),(None,None,2,None),
 (None,None,None,5),(1,9,4,6),(None,None,5,7),(None,None,6,None),
 (None,None,None,9),(5,13,8,10),(None,None,9,11),(None,None,10,None),
 (None,None,None,13),(9,None,12,14),(None,None,13,15),(None,None,14,None)]
for n,r in enumerate(near):
    for side,m in enumerate(r): assert m is None or near[m][side^1]==n,('one way',n,m)
# what opens the cells of a letter in a room, and who waits for what: a mark, or !mark for its absence
opens={8:{'R':'red'},9:{'R':'red'},10:{'R':'blue'},11:{'R':'blue'}}
when={}
# the mark that each lamp sets: m by a touch, y by a shot. k is a lamp to come back to
gives={}
# the mark that lets the hero shoot, or None if nothing must happen first
shot=None
