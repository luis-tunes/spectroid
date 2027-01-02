; What the game remembers. All of it is 0 when a game begins.

vars:
hero:   ds OBJ
shot0:  ds OBJ
shot1:  ds OBJ
shot2:  ds OBJ
foe0:   ds OBJ
foe1:   ds OBJ
foe2:   ds OBJ
foe3:   ds OBJ
orb0:   ds OBJ
orb1:   ds OBJ
orb2:   ds OBJ
item:   ds OBJ
ghost0: ds OBJ
ghost1: ds OBJ
where:  db 0
marks:  ds 8
last:   db 0
powers: db 0                    ; 0 wings, 1 gleam, 2 ember, 3 snuff, 4 sail
charge: db 0                    ; of the ember, 40 is enough
heart:  db 0                    ; not 0 where hers is the light to put out in the end
shade:  db 0                    ; this room has shade or dusk
sigil:  dw 0                    ; where the sign of a boss is on the screen
sham:   db 0                    ; false rock in this room: 1 west, 31 east
dark:   db 0                    ; the lamp is out
daze:   ds 4                    ; foes that see nothing: frames left, foe3 first
hp:     db 0
maxhp:  db 0
shown:  dw 0                    ; the life the screen tells
safe:   db 0                    ; these count down
gun:    db 0
cool:   db 0
dash:   db 0
want:   db 0                    ; a jump asked for
edge:   db 0                    ; a jump still allowed
stun:   db 0
squat:  db 0                    ; rows the hero loses at the knees
turned: db 0                    ; frames left of a turn
brake:  db 0                    ; of a stop after a run
knelt:  db 0                    ; of a landing from high up
rise:   db 0                    ; of getting up beside the lamp
struck: db 0
knock:  db 0                    ; to when something knocks
varsdown:
nipped: db 0                    ; who hurt her last: the low byte of its place
pace:   db 0                    ; walking speed, right is positive
part:   db 0                    ; of a step
lead:   db 0
freeze: db 0
clock:  db 0
pad:    db 0
press:  db 0
face:   db 0
air:    db 0
stride: db 0
faced:  db 0                    ; the way she looked a frame ago
ran:    db 0                    ; frames at full speed, 12 at most
drop:   db 0                    ; and frames of falling as fast as she can
wasy:   db 0
camp:   db 0                    ; room of the last lamp and one, 0 none
campx:  db 0
campy:  db 0
places: ds PLACES*4             ; kind, x, y, mark
spot:   dw 0
taper:  db 0                    ; how long the last lamp has burned, 0 all lit
going:  db 0                    ; some cells are on their way out
warm:   db 0                    ; hot air here: 0 not looked, 1 none, 2 some
candle: dw 0
backx:  db 0
backy:  db 0
fanfare: db 0
fest:   db 0                    ; the world waits while something found is held up, or a lamp heals
mend:   db 0                    ; 1 it heals, 2 it is done
hearth: dw 0                    ; the colour of the lamp that does
aim:    db 0                    ; 0 ahead, 1 up, 2 the down key: the lift, and the gleam
named:  db 0
known:  db 0                    ; the zone last named, and one
soon:   db 0                    ; what is said next: 1 the room's name, 2 its hint, 3 more
more:   dw 0
count:  db 0
sight:  dw 0
bosshp: db 0
lair:   db 0                    ; the boss that lives in this room
weight: db 0                    ; which ways it goes from here: 1 up, 2 down, 128 still coming in
pit:    db 0                    ; the far room it goes to, and 128 if that is down
cold:   db 0                    ; the hot air of this room does not blow yet
ride:   db 0                    ; pixels a frame while it moves, 0 at rest
deck:   db 0                    ; its top
lean:   db 0                    ; how long she has asked for it
over:   db 0
flee:   db 0                    ; 1 the lamps go out, 128 she falls: see events.asm
wait:   db 0
perch:  db 0                    ; Falena: two columns left of her, where she sits
furl:   db 0                    ; rows of her done, when she leaves
stage:  db 0                    ; of her leaving
act:    db 0                    ; what she will do: 1 dust, 2 dive, 4 wind
did:    db 0                    ; the bar it was chosen in
seen:   db 0                    ; how they are lit then
level:  db 0                    ; rings of the lens still lit
gale:   db 0                    ; frames of wind left
gulp:   db 0                    ; frames until she can eat again
strip:  ds 16
pose:   db 0                    ; see falena.asm, 255 none
flap:   db 0                    ; the same in the air: which of four
beats:  db 0                    ; frames until she is on the screen
fcol:   db 0                    ; where she is, in cells; 0 nowhere
frow:   db 0
again:  db 0                    ; her second time: see .return
burn:   dw 0                    ; the lamp that is lit, see .lamps
burnt:  db 0                    ; frames of it left, once she drinks
glint:  db 0                    ; frames left of one that a flame lit
wisp:   dw 0                    ; and which it is
sip:    db 0                    ; 1 on her way to it, 2 drinking
deep:   db 0                    ; how steep she dives
aimx:   db 0                    ; where she last saw light
aimy:   db 0
jiffy:  db 0                    ; the night: fiftieths of a second, then six digits, seconds first
digits: ds 6
coded:  db 0                    ; it began before: a code brought her
varsend:
