# The world: rooms of 32x22 cells, joined by near.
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
#   k m y lamps to light: see gives; h one that only Falena minds
import os
GAME=os.environ.get('GAME','spectroid')    # which game: this one, or a few rooms alone, of test/alone
TOP=os.path.abspath(__file__+'/../../..'); DIR=f'{TOP}/build/{GAME}'      # where it is made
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
D='RR|RR|RR|RR|RR'; B='BB|BB|BB|BB|BB'; G='&&|&&|&&|&&|&&'; V='%%|%%|%%|%%|%%'; S='####|####'; HOLE='______|______|______|______'; P='pppppp|pppppp'
air=lambda h,w=6:'|'.join(['^'*w]*h)
def siphon(x):
    """A deck, and under it a hanging wall: only hot air and the sail lift her over the pillar behind, and so to the shaft."""
    return [(0,7,'#'*(x+15)),(x+13,8,'|'.join(['##']*6)),(x+6,12,'|'.join(['##']*8)),(x+8,8,air(12,5)),(x+13,18,'____|____')]
rooms=[
 # the Watch
 mk(0,'moon', right=18,ceil=0,put=[(4,15,'s'),(13,16,S),(19,14,'====='),(25,16,'g')]),
 mk(0,'gate', left=18,right=18,put=[(14,16,S),(15,14,'e'),(20,16,'f'),(12,7,'========'),(21,3,'|'.join(['^^^^']*15)),(15,5,'t')]),
 mk(0,'chair',left=18,right=18,put=[(13,18,HOLE),(13,18,'LLLLLL|LLLLLL'),(15,10,'y'),(5,17,'k'),(21,16,'f'),(10,8,'n')]),
 mk(0,'spire',left=18,top=(22,28),put=[(7,15,'====='),(14,12,'====='),(21,9,'====='),(13,7,'====='),(21,5,'====='),(17,10,'n')]),
 mk(0,'lantern',put=[(22,18,HOLE),(22,18,'==='),(8,16,'######|######'),(10,13,'m'),(3,14,'===')]),
 mk(0,'chain',top=(13,19),put=[(13,18,HOLE),(13,16,P),(6,14,'====='),(13,11,'======'),(20,9,'====='),(13,6,'======')]),
 # the Pendulum
 mk(4,'landing',right=18,top=(13,19),put=[(13,18,HOLE),(13,16,P),(22,18,HOLE),(22,18,'HHHHHH|HHHHHH'),(20,17,'k')]),
 mk(4,'cog',  left=18,right=18,put=[(13,18,HOLE),(13,18,'RRRRRR|RRRRRR'),(5,15,'====='),(11,12,'========'),(22,14,'====='),(20,8,'##########|##########'),(25,6,'t'),(20,2,'RR|RR|RR|RR|RR|RR'),(15,2,'a'),(20,10,'a')]),
 mk(4,'sand', left=18,right=18,put=[(30,13,B),(15,16,S),(16,14,'r')]),
 mk(4,'rope', right=18,top=(22,28),put=[(22,0,air(18)),(6,18,air(4)),(14,15,'====='),(30,13,D.replace('R','L'))]),
 mk(4,'wicks',left=18,right=18,top=(13,19),put=[(0,13,D.replace('R','L')),(30,13,D.replace('R','X')),(5,15,'====='),(12,12,'====='),(20,9,'==='),(12,6,'======='),(27,17,'k'),(5,16,'o'),(15,9,'n'),
  (25,2,'|'.join(['#####']*11)),(18,17,'~~~~~~'),(24,7,'~~~~|~|~|~|~|~|~|~|~|~|~'),(27,8,'~|~'),(26,10,'_~_|_y_')]),
 mk(4,'lens', left=18,right=18,put=[(0,13,D.replace('R','X')),(30,13,D.replace('R','L')),(8,18,HOLE),(8,18,'LLLLLL|LLLLLL'),(3,14,'====='),(24,14,'====='),(25,7,'F'),(5,13,'h'),(26,13,'h'),(15,17,'h')]),
 mk(4,'counter',top=(6,12),put=[(6,0,air(18)),(20,18,air(4)),(24,11,'======'),(26,9,'g'),(0,13,V)]),
 # Salt
 mk(5,'void', left=7,right=18,top=(20,26),put=[(30,13,B),(3,18,HOLE),(20,0,air(18)),(3,8,air(14)),*siphon(3),(24,15,'====='),(18,11,'====='),(9,6,'k')]),
 mk(5,'shell',left=7,right=7,put=[(2,18,HOLE),(2,8,'______'),(24,7,'########'),*siphon(2),(0,2,D),(19,15,'====='),(17,11,'===='),(25,16,'1')]),
 mk(5,'coral',right=7,top=(19,25),put=[(25,7,'#######'),(17,15,'====='),(21,11,'===='),(19,6,'====='),(2,9,'======'),(4,7,'g'),(13,16,'3')]),
 mk(5,'palms',put=[(19,18,HOLE),(19,18,'==='),(13,16,S),(14,14,'v'),(30,13,V)]),
 mk(5,'choir',left=18,right=18,top=(2,8),put=[(0,13,B),(30,13,D.replace('R','L')),(15,5,'C')]),
 mk(5,'prism',left=18,right=18,top=(3,9),put=[(0,13,D.replace('R','L')),(3,0,air(18)),(24,17,'k'),(17,15,'2')]),
 mk(5,'husk', right=18,put=[(9,14,'===='),(3,11,'====='),(4,9,'t')]),
 # the Press
 mk(6,'elbow',left=18,right=18,put=[(2,9,'########'),(8,2,'|'.join(['BB']*7)),(4,7,'g'),(20,15,'====='),(14,12,'====='),(20,2,'4'),(10,17,'k')]),
 mk(6,'screw',left=18,right=18,top=(13,19),put=[(13,0,air(18)),(21,16,'6')]),
 mk(6,'fan',  left=18,top=(22,28),put=[(13,18,HOLE),(13,2,air(20)),(22,0,air(18)),(4,14,'====='),(27,16,'5')]),
 mk(6,'flask',left=18,right=18,put=[(0,13,B),(13,16,S),(14,14,'d')]),
 mk(6,'oven', left=18,top=(23,29),put=[(4,2,'4'),(8,2,'|'.join(['#####']*11)),(7,7,'~~~~|~|~|~|~|~|~|~|~|~|~'),(10,8,'~|~'),(9,10,'_~_|_y_'),
  (20,2,'|'.join(['##']*11)),(20,13,B),(23,0,air(18))]),
 mk(6,'cage', put=[(22,18,HOLE),(8,0,'LLLLLL|LLLLLL'),(8,2,air(16)),(22,2,air(20)),(2,14,'====='),(4,12,'t'),(30,13,G)]),
 mk(6,'drop', put=[(23,18,HOLE),(6,0,'NNNNNN|NNNNNN'),(6,2,air(16)),(23,2,air(20)),(14,16,S),(15,14,'t')]),
 # Pitch. In NO FLOOR a tunnel too low to jump in, and no floor in the middle but in the dark
 mk(7,'bloom',left=18,put=[(0,13,B),(22,18,HOLE),(22,2,air(20)),(16,10,'7')]),
 mk(7,'stair',left=18,top=(22,28),put=[(0,13,D.replace('R','N')),(13,18,HOLE),(13,2,air(20)),(22,0,air(18)),(2,2,'##########|##########'),(2,8,'==zzzzzz=='),(2,6,'g'),(20,17,'k')]),
 mk(7,'gaze', right=18,top=(13,19),put=[(6,18,'|'.join(['NNNNNN']*4)),(6,2,air(16)),(13,0,air(18)),(3,4,'7'),(24,8,'8'),(0,13,G)]),
 mk(7,'egg',  left=18,put=[(21,16,S),(22,14,'u')]),
 # Nadir
 mk(8,'tail', right=18,top=(13,19),put=[(13,16,P),(24,17,'k')]),
 mk(8,'face', left=18,right=18,put=[(30,13,D.replace('R','L')),(2,14,'======'),(24,14,'======'),(15,8,'I')]),
 mk(8,'sleeper',left=18,put=[(16,16,S),(17,14,'q')]),
 # Pendulum again, behind false rock: the room nobody has to find
 mk(4,'dial',left=18,right=18),
]
names=['THE CLIFF','THE GATE',"KEEPER'S HOUSE",'THE STAIR','THE LANTERN','WEIGHT HOUSE',
 'WEIGHT LANDING','GREAT COG','HOURGLASS','THE ROPE','WICKWORKS','THE LENS','COUNTERWEIGHT',
 'THE FALL','THE GALLERY','SALT TREE','TWO HANDS','THE BELL','SALT CHIMNEY','THE SKULL',
 'PIPEWORKS','SCREW PRESS','THE TURBINE','GLASSWORKS','THE FURNACE','THE RIBS','OIL CISTERN',
 'PITCH DARK','NO FLOOR','MANY EYES','THE NEST','THE BOTTOM','NADIR','THE HEART','THE SUNDIAL']
# where each room stands on the map, across and down
at=[(0,1),(1,1),(2,1),(3,1),(3,0),(2,2),(2,3),(3,3),(4,3),(2,4),(3,4),(4,4),(2,5),
 (2,6),(1,6),(0,6),(0,5),(1,7),(2,7),(0,7),
 (3,7),(4,7),(4,6),(3,6),(5,7),(4,5),(5,6),
 (5,3),(5,4),(5,5),(6,5),(2,8),(3,8),(4,8),(1,5)]
# by theme: stone, tune, colour on the map, whether the lamps spit; then, if it
# changes, a mark and the theme whose line it follows until then
zones=[('watch','watch',0x48,0,'lamp',9),('salt','salt',0x60,1),('press','press',0x50,1),('watch','watch',0x58,1),('pendulum','pendulum',0x58,0),('salt','salt',0x68,0),('press','press',0x50,0),('pitch','pitch',0x60,0),('nadir','sleeper',0x08,0),
 ('watch','wind',0x48,0)]
# what each theme is called
regions=['THE WATCH','OVERGROWTH','THE FOUNDRY','THE DEEP','PENDULUM','SALT','THE PRESS','PITCH','NADIR','THE WATCH']
# the rooms to the north, south, west and east
near=[(None,None,None,1),(None,None,0,2),(None,5,1,3),(4,None,2,None),(None,3,None,None),(2,6,None,None),
 (5,9,None,7),(None,10,6,8),(None,None,7,27),(6,12,None,10),(7,None,9,11),(None,25,10,28),(9,13,34,None),
 (12,18,14,23),(None,17,15,13),(16,None,None,14),(None,15,None,34),(14,None,19,18),(13,None,17,20),(None,None,None,17),
 (None,None,18,21),(22,None,20,24),(25,21,23,None),(None,None,13,22),(26,None,21,None),(11,22,None,29),(29,24,None,None),
 (None,28,8,None),(27,29,11,None),(28,26,25,30),(None,None,29,None),(None,None,None,32),(None,None,31,33),(None,None,32,None),(None,None,16,12)]
for n,r in enumerate(near):
    for side,m in enumerate(r): assert m is None or near[m][side^1]==n,('one way',n,m)
def secret(n,side):
    """Is the door on this side, 2 west or 3 east, false rock from here or from there? The map does not tell."""
    f=lambda n,x: any(l[x] in'%&' for l in rooms[n][2]); m=near[n][side]
    return side>1 and m is not None and (f(n,0 if side==2 else 31) or f(m,31 if side==2 else 0))
# what opens the cells of a letter in a room, and who waits for what: a mark, or !mark for its absence
opens={2:{'L':'house'},6:{'H':'hatch'},7:{'R':'crust'},9:{'L':'falena'},10:{'L':'falena','X':'wick'},11:{'X':'falena','L':'falena2'},
 14:{'R':'salt'},17:{'L':'choir'},18:{'L':'choir'},25:{'L':'falena2'},32:{'L':'first'}}
when={(0,'g'):'snuff',(10,'o'):'!falena',(2,'n'):'lamp',(3,'n'):'lamp',(11,'F'):'!falena2',(32,'I'):'!first',(11,'h'):'falena2'}
# the mark that each lamp sets: m by a touch, y by a shot. k is a lamp to come back to
gives={(2,'y'):'house',(4,'m'):'lamp',(10,'y'):'wick',(24,'y'):'furnace'}
# ways nobody takes: what falls into THE BELL does not climb back
later={(17,'N')}
# the mark that lets the hero shoot, or None if nothing must happen first
shot='lamp'
# the mark without which there is no hot air in a room
blows={n:'furnace' for n in(1,21,22,24,25,26)}
# the colours that a mark changes in a room, from and to: the two places over the
# way down, empty until the bell and the moth fill them
glows={4:{'dim':(0x46,1)},6:{'choir':(5,0x46),'falena2':(1,0x46)}}
# the marks, all of them, without which the counterweight of a room does not go down
holds={6:('choir','falena2')}
# the rooms where a lamp lights all the scenery, as the great lamp does: the furnace
whole={24}
# where the great lamp of Vesper is, that goes out for good once Falena has its lens
great=4
# the room that tells how long the night has been, once a second
dial=names.index('THE SUNDIAL')
# the rooms the sea lifts her through, from where the counterweight waits to where it is at home
climb=(31,30,28,20,24,17,15,12,8,6)
# the way out after Falena: where it begins, and the last room, whose south is safe
flight=(11,12)
# what falls there: where she must be, frames of warning, column, row, width. A stone
# comes from the ceiling, which has more; a ledge goes itself. She must be left of a
# column, right of one, or on the ledge
left=lambda c:c
right=lambda c:128+c
ON=64
def pile(on,x,w,high,y=1,wait=28): return [(on,wait+i*9,x,y,w) for i in range(high)]
def heap(x,w,high,floor=18): return [(1,high,x,floor-high,w)]       # there when she comes
falls={
 11:pile(left(21),14,3,2)+pile(left(20),11,2,3)+pile(left(9),5,3,1)+[(ON,24,3,14,5)],
 10:heap(9,2,8)+heap(8,1,5)+heap(22,2,2)+pile(left(29),26,3,1,12,28)+pile(left(24),19,3,2)+pile(left(12),4,3,1)+[(ON,24,5,15,5)],
 9:heap(20,2,3)+heap(19,1,1)+heap(13,1,8)+heap(12,1,9)+pile(left(27),16,3,1,1,42)+pile(left(17),8,3,1)+[(ON,40,14,15,5)],
 12:heap(12,2,3)+heap(16,2,8)+heap(18,1,4)+pile(right(6),9+12,3,2,1,42)+pile(right(14),22,3,1)}
# a counterweight whose way down is not next door: from, to
shaft={6:31}
def lift(n,way):
    """The room the counterweight of n goes to, up (1) or down (2), or None."""
    m=near[n][0] if way==1 else near[n][1]; far=shaft.get(n) if way==2 else next((a for a,b in shaft.items() if b==n),None)
    if far is not None: m=far
    return m if m is not None and any('p' in l for l in rooms[m][2]) else None
def ride(n):
    """Where the counterweight of room n goes, to a room that has one: 1 up, 2 down."""
    if not any('p' in l for l in rooms[n][2]): return 0
    assert [(x,y) for y in range(H) for x in range(W) if rooms[n][2][y][x]=='p']==[(x,y) for y in(16,17) for x in range(13,19)],('the counterweight is out of place',n)
    return (lift(n,1) is not None)+2*(lift(n,2) is not None)
# a few rooms alone take the place of some of these; changed has their numbers
whole_world=list(rooms); alone=f'{TOP}/test/alone/{GAME}.py'
if os.path.exists(alone): exec(open(alone).read())
changed=[n for n,r in enumerate(rooms) if r is not whole_world[n]]
