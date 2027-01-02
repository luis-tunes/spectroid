; The creatures. They live in a bank, behind the last room in it, and may call
; anything but what changes the bank. Light is what moves them:
;   the statue wakes in the lantern's light, or if she touches it, and comes to it,
;   the spider lets itself down over a light, and flees one held up to it,
;   the wheel is turned back by a shot,
;   and a lamp put out is not there, while its glare dazes them all,
;   the moth goes round a lamp not yet lit, and else keeps to its place,
;   the singer is silent while the lantern is on her,
;   the urchin floats up in the light and sinks without it,
;   the crab flees the light and follows a turned back,
;   the drop falls sooner over a lamp,
;   the bellows blow the lamp out,
;   the stove throws coals at a lamp that burns,
;   the eyes come to a lamp that burns, and are not there without one,
;   the blind moth goes to what it hears,
;   the flea leaps at a lamp that burns,
;   the echo is what a lamp that burns throws behind her.
; Before it does harm each shows it, in a pose of its own; a blow makes it flinch, and it
; comes apart as what it is made of does.
; Once the bell has rung they are all wilder.
; An act takes IX and gives its colour in A. Half of them act on each frame.

creatures:
        ld a,M_CHOIR
        call marked
        ld (wild),a
        ld ix,foe0
        ld b,4
.next:  ld a,(ix+ALIVE)
        dec a                   ; nobody, or a boss: see falena.asm
        cp BOSS-1
        jr nc,.none
        ld hl,daze-1            ; dazed: it stops, and is dim
        ld a,b
        add a,l
        ld l,a
        ld a,(hl)
        or a
        jr z,.awake
        dec (hl)
        ld a,(struck)
        or a
        jr nz,.none
        ld (ix+INK),$07
        jr .none
.awake: ld a,(safe)             ; who has just hurt her stands a moment
        cp 26
        jr c,.free
        ld a,(nipped)
        cp ixl
        jr z,.none
.free:  ld a,(clock)
        add a,b
        rra
        jr c,.none
        push bc
        call hurting
        call nz,.act
        ld c,a
        ld a,(struck)           ; white for a moment when hit
        or a
        jr nz,$+5
        ld (ix+INK),c
        pop bc
.none:  ld de,OBJ
        add ix,de
        djnz .next
        ret
.act:   ld l,(ix+ALIVE)
        ld h,0
        add hl,hl
        ld de,acts-12
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jp (hl)
; What there is to know of a kind, from STATUE: 1 it hurts, 2 a blow sends it back along the
; floor, 4 or through the air, 8 it stops a flame that does nothing to it.
traits: db 0,8,3,1,3,0,0,9,3,0,8,3,5,5,0,1,8,0
trait:  sub STATUE
        cp KINDS-STATUE
        jr nc,.none
        ld hl,traits
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        ret
.none:  xor a
        ret

; Touching IX hurts, and both are thrown apart: it by a cell, if there is room.
sting:  ld a,(safe)
        or a
        ret nz
        call bite
        ld a,(safe)
        or a
        ret z
        ld a,(ix+ALIVE)
        call trait
        and 6
        ret z                   ; the spider hangs on, and the flea is in the air
        ld c,a
        ld a,ixl
        ld (nipped),a
        ld e,8
; IX is pushed E pixels away from her, if there is room. C: bit 1, it needs a floor.
shove:  call toward
        neg
        ld b,(ix+VX+1)
        ld (ix+VX+1),a
        rla
        ld a,e
        jr nc,$+4
        neg
        ld d,(ix+X)
        add a,d
        cp 231
        jr nc,.stays
        ld (ix+X),a
        bit 1,c
        jr z,.goes
        push bc
        call way
        pop bc
        jr nz,.goes
.stays: ld (ix+X),d
.goes:  ld (ix+VX+1),b
        ret

; Zero flag set if a flame has just struck IX and it flinches. A = its colour then.
hurting:
        ld a,(struck)
        or a
        jr z,.no
        ld a,(ix+INK)
        cp $47
        jr nz,.no
        ld a,(ix+ALIVE)
        cp EMBERS
        jr nc,.no
        cp SINGER               ; it shuts her mouth
        jr nz,$+10
        ld (ix+TIME),0
        ld (ix+SPR),S_SALT
        cp WHEEL
        jr z,.still
        call trait
        ld c,a
        and 2
        ld e,2
        call nz,shove
.still: xor a
        ret
.no:    or 1
        ret

; It is over for IX, which was of kind VX. It may fall first; then it
; wastes away from above. LIFE is how many rows are gone. VX+1: it leaves a flame.
wanes:  inc (ix+TIME)
        ld a,(ix+VX)
        sub WALKER
        ld hl,fates
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld c,(hl)
        ld a,(ix+LIFE)
        or a
        jr nz,.wastes
        bit 7,c
        jr z,.stood
        ld a,(ix+VY)            ; it falls, and turns over as it does
        cp 7
        adc a,0
        ld (ix+VY),a
        add a,(ix+Y)
        ld (ix+Y),a
        cp 160
        jr nc,.over
        ld b,a
        bit 6,c
        ld a,(ix+TIME)
        jr z,.down
        and 2
        dec a
        add a,(ix+X)
        cp 231
        jr nc,.down
        ld (ix+X),a
.down:  ld a,b
        add a,16
        ld b,a
        ld a,(ix+X)
        add a,12
        ld e,b
        ld b,a
        ld a,e
        push bc
        ld c,a
        call firm
        ld a,c
        pop bc
        jr z,.dim
        and $F8
        sub 16
        ld (ix+Y),a
        ld hl,sfxland
        call sound
        jr .wastes
.stood: ld a,(ix+TIME)          ; it stands a moment longer
        cp 5
        jr c,.dim
        jr nz,.wastes
        bit 5,c
        call nz,puff
.wastes:
        ld a,c
        and 3
        ld b,a
        add a,(ix+Y)
        ld (ix+Y),a
        ld a,(ix+LIFE)
        add a,b
        ld (ix+LIFE),a
        bit 5,c
        ld b,TALL
        jr nz,$+4
        ld b,16
        cp b
        jr c,.dim
.over:  ld (ix+ALIVE),0
        bit 0,(ix+VX+1)
        ret z
        ld (ix+ALIVE),EMBERS
        ld (ix+SPR),255
        ld (ix+TIME),160        ; six seconds
        ld a,(ix+Y)
        sub 12
        ld (ix+Y),a
        ld a,(ix+X)
        add a,8
        ld (ix+X),a
        ret
.dim:   ld a,c
        rrca
        rrca
        and 7
        ret
; From WALKER: 128 it falls, 64 turning, 32 as tall as she, 4 * its colour, and the rows a step
fates:  db 32|5*4|1,128|2*4|2,0,0,32|5*4|1,128|5*4|2,5*4|1
        db 0,2*4|1,2*4|1,0,128|64|4*4|1,0,128|4*4|1,2*4|2

; HL = what IY, that was of kind VX, sounds like as it ends.
cry:    ld a,(iy+VX)
        ld hl,sfxclang          ; clockwork
        cp SPIDER
        ret z
        cp GLARE
        ld hl,sfxflesh
        ret nc
        cp BELLOWS
        ld hl,sfxclang          ; and iron
        ret nc
        ld hl,sfxcrumble        ; the rest is salt
        ret

; She came in: nothing that is near may hurt her at once.
greet:  ld ix,foe0
        ld b,4
.next:  push bc
        ld a,(ix+ALIVE)
        call trait
        rra
        jr nc,.no
        ld a,(ix+X)
        add a,12
        ld b,a
        call waist
        ld c,a
        call herod
        ld hl,32<<8|32
        call near
        jr nc,.no
        ld hl,safe
        ld a,25
        cp (hl)
        jr c,.no
        ld (hl),a
.no:    ld de,OBJ
        add ix,de
        pop bc
        djnz .next
        ret

acts:   dw 0,0,0,0,0,0,0,stands,moth,walker,spider,wheel,0
        dw singer,urchin,crab
        dw drip,bellows,stove
        dw glare,blind,embers,flea,echo,wanes
; by kind, from 6: what an ember takes, and a flame
weak:   db 0,0,0,0,0,0,0,0,0,$41,$31,$11,0
        db $21,$30,$21
        db 0,$30,$01
        db $11,$21,0,$21,$30,0
KINDS   EQU $-weak+6

; What a foe leaves, at times: a flame that sinks to the floor, mends who
; touches it, and goes out.
embers: dec (ix+TIME)
        jr z,.out
        ld a,(ix+X)
        add a,4
        ld b,a
        ld a,(ix+Y)
        add a,8
        cp 168
        jr nc,.out
        ld c,a
        call cellat
        or a
        jr nz,$+5
        inc (ix+Y)
        call herod
        ld hl,10<<8|TALL/2+4
        call near
        jr nc,.burns
        ld a,(maxhp)
        ld hl,hp
        cp (hl)
        jr z,.burns
        inc (hl)
        ld hl,sfxmend
        call sound
.out:   ld (ix+ALIVE),0
.burns: ld (ix+SPR),S_LIFE
        ld a,(ix+TIME)
        cp 40
        ld a,$47
        ret nc
        bit 1,(ix+TIME)         ; it is going
        ret z
        ld (ix+SPR),255
        ret

stands: ld a,$01                ; as dark as the scenery: it does no harm
        ret

; A = which eighth of the bar it is: a tick, here as in the tunes.
tick:   ld a,(beat)
        ld e,255
.count: inc e
        sub 12
        jr nc,.count
        ld a,e
        ret

reverse:
        xor a
        sub (ix+VX)
        ld (ix+VX),a
        sbc a,a
        sub (ix+VX+1)
        ld (ix+VX+1),a
        ret

; Zero flag set if there is a wall or no floor before IX.
way:    ld a,(ix+X)
        add a,20
        bit 7,(ix+VX+1)
        jr z,$+4
        sub 17
        ld b,a
        call waist
        add a,4
        ld c,a
        call cellat
        or a
        jr z,.floor
        xor a
        ret
.floor: ld a,c
        add a,6
        ld c,a
        call cellat
        or a
        ret

; Pictures from A: two steps, each with its mirror.
gait:   bit 3,(ix+TIME)
        jr z,$+4
        add a,2
        bit 7,(ix+VX+1)
        jr z,$+3
        inc a
        ld (ix+SPR),a
        ret

; A statue, its back to you. The light it has left is in VY: from WOKEN down to
; WALKS it turns, then it walks to the lantern, and stops when that runs out.
; VX holds the life it had, to feel a shot.
WOKEN   EQU 52
WALKS   EQU 32
walker: ld a,(ix+TIME)
        or a
        jr nz,.old
        inc (ix+TIME)
        ld a,(ix+LIFE)
        ld (ix+VX),a
        call toward
        neg
        ld (ix+VX+1),a
.old:   call shone
        jr c,.lit
        ld a,(ix+LIFE)
        cp (ix+VX)
        jr z,.dark
.lit:   ld a,(ix+LIFE)
        ld (ix+VX),a
        ld a,(ix+VY)
        or a
        ld b,WOKEN
        jr z,.wake
        cp WALKS
        ld b,WALKS
        jr nc,.dark
        jr .set
.wake:  ld hl,sfxgrind
        call sound
.set:   ld (ix+VY),b
.dark:  ld a,(ix+VY)
        or a
        jr z,.asleep
        dec (ix+VY)
        cp WOKEN-10             ; it hears you, then it turns
        jr nc,.hears
        call toward
        ld (ix+VX+1),a
        ld a,(ix+VY)
        cp WALKS
        jr nc,.turns
        inc (ix+TIME)
        ld a,(ix+TIME)
        and 15
        ld hl,sfxstep
        call z,sound
        call way
        jr z,.arm
        ld a,(ix+X)
        add a,(ix+VX+1)
        cp 231
        jr nc,.arm
        ld (ix+X),a
.arm:   call sting
        ld a,S_SALT0
        call gait
        ld a,$45
        ret
.turns: ld (ix+SPR),S_FRONT
        ld a,$45
        ret
.asleep:
        call touched            ; she woke it
        ld b,WOKEN
        ld a,(safe)
        jr nc,$+5
        or a
        jr z,.wake
.hears: ld a,S_SALT0
        call gait
        ld a,$05
        ret

; A = 1 or -1, the way from IX to the hero.
toward: ld a,(hero+X)
        cp (ix+X)
        ld a,1
        ret nc
        ld a,-1
        ret

; Carry if the lantern shines on IX: held level, that way, near enough.
shone:  call aimed
        ld hl,dark
        or (hl)
        ret nz
        call toward
        ld hl,face
        add a,(hl)              ; it must look the other way
        or a
        ret nz
        ld a,(ix+X)
        add a,12
        ld b,a
        call waist
        ld c,a
        call herod
        ld hl,96<<8|20
        jp near

; A spider of clockwork on a thread, a tooth of 8 lines at each tick. The
; thread is drawn on the clean room, and rubbed out the same way.
spider: call tick
        cp (ix+TIME)
        jr z,.hang
        ld (ix+TIME),a
        ld a,(dark)
        or a
        jr nz,.up
        ld a,(ix+X)
        add a,12
        ld b,a
        ld c,(ix+Y)
        call herod
        ld hl,44<<8|176
        call near
        jr nc,.up
        call aimed
        jr z,.down
        ld hl,32<<8|176
        call near
        jr nc,.down
        ld a,c
        cp e
        jr c,.up
        ; its legs open a tick before it lets itself down
.down:  ld a,(ix+Y)
        cp (ix+VY)
        jr nz,.sinks
        bit 0,(ix+VX)
        ld (ix+VX),1
        jr z,.hang
.sinks: ld a,c                  ; no lower than the lantern, nor through a floor
        add a,16
        cp e
        jr nc,.hang
        ld c,a
        call cellat
        or a
        jr nz,.hang
        call thread
        ld a,(ix+Y)
        add a,8
        jr .moved
.up:    ld (ix+VX),0
        ld a,(ix+Y)
        cp (ix+VY)
        jr z,.hang
        sub 8
        ld (ix+Y),a
        push af
        call thread
        pop af
.moved: ld (ix+Y),a
        ld hl,sfxstep
        call sound
.hang:  bit 3,(ix+Y)
        ld a,S_SPIN0
        jr z,$+3
        inc a
        ld b,a
        ld a,(ix+Y)
        sub (ix+VY)
        or a
        jr nz,.legs
        bit 0,(ix+VX)
        jr z,.legs
        ld b,S_SPIN2
.legs:  ld (ix+SPR),b
        call sting
        ld a,$42                ; at rest it hurts as well
        ret

; Eight lines of thread, there or not, from the top of IX down.
thread: ld a,(ix+Y)
        rrca
        rrca
        rrca
        ld h,a
        and $E0
        ld l,a
        ld a,h
        and $1F
        or high BG
        ld h,a
        ld a,(ix+X)
        rrca
        rrca
        rrca
        and 31
        inc a
        or l
        ld l,a
        ld de,32
        ld b,8
.line:  ld a,(hl)
        xor $08
        ld (hl),a
        add hl,de
        djnz .line
        ret

; A loose wheel turns by one tooth at each tick. Nothing breaks it, a shot
; sends it back. LIFE is 255 until one hits it.
wheel:  ld (ix+SPR),S_WHEEL
        ld a,(ix+LIFE)
        inc a
        jr z,.whole
        ld (ix+LIFE),255
        cp 128
        ld a,2                  ; it only just came
        jr c,.new
        call toward
        neg
        add a,a
.new:   ld (ix+VX+1),a
.whole: ld a,(ix+X)
        ld b,a
        and 7
        jr nz,.roll             ; in the middle of a tooth
        ld a,b
        add a,12
        ld b,a
        ld a,(ix+Y)
        add a,16
        ld c,a
        cp 176
        jr nc,.gone
        call cellat
        or a
        jr z,.fall
        call tick
        cp (ix+TIME)
        jr z,.done
        ld (ix+TIME),a
        call .ahead
        jr z,.go
        call reverse
        call .ahead
        jr nz,.done
.go:    ld hl,sfxstep
        call sound
.roll:  ld a,(ix+X)
        add a,(ix+VX+1)
        ld (ix+X),a
.done:  call sting
        ld a,$46
        ret
.fall:  ld a,(ix+Y)
        add a,4
        ld (ix+Y),a
        jr .done
.gone:  ld (ix+ALIVE),0
        ret
.ahead: ld a,(ix+X)
        add a,24
        bit 7,(ix+VX+1)
        jr z,$+4
        sub 28
        cp 239                  ; the doors turn it too
        ret nc
        ld b,a
        ld a,(ix+Y)
        add a,8
        ld c,a
        call cellat
        cp 2                    ; it passes over a ledge
        ret z
        or a
        ret

; The small moth hangs in its place, folded, and stirs when Alva comes near. While
; a lamp waits to be lit it goes round that instead. It never comes to her, and
; stays dim: it does no harm. LIFE and TIME hold its place.
moth:   ld a,(ix+SPR)
        ld (ix+SPR),S_MOTH0
        inc a
        jr nz,.old
        ld a,(ix+X)
        ld (ix+LIFE),a
.old:   ld d,(ix+LIFE)
        ld e,(ix+TIME)
        ld hl,places
        ld a,(hl)
        cp TOUCH
        jr c,.go                ; none, or one that burns
        inc hl
        ld d,(hl)
        inc hl
        ld e,(hl)
        ld a,(clock)            ; once round in 256 frames, 32 by 16
        rrca
        rrca
        ld c,a
        call .round
        add a,a
        add a,d
        sub 40
        cp 230                  ; a picture is four cells wide
        jr c,$+4
        ld a,230
        ld d,a
        ld a,c
        add a,16
        call .round
        add a,e
        sub 24
        ld e,a
.go:    call seek
        call seek
        jr nz,.flap             ; on its way
        ld a,(ix+X)
        add a,12
        ld b,a
        ld a,(ix+Y)
        add a,8
        ld c,a
        call herod
        ld hl,40<<8|56
        call near
        jr nc,.done
.flap:  ld a,(clock)
        and 8
        jr z,.done
        inc (ix+SPR)
.done:  ld a,$03
        ret
.round: and 63
        ld hl,sine
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        ret

; Her mouth opens on the first tick of the bar and stays open for two, then she
; lets go. The lantern shuts it. Shut, she is the statue that does nothing.
singer: ld a,(ix+SPR)
        inc a
        jr nz,.old
        ld a,(ix+Y)             ; her feet where shorter ones have theirs
        sub TALL-16
        ld (ix+Y),a
.old:   call shone
        jr c,.hush
        ld a,(dark)
        or a
        jr nz,.hush
        call tick
        ld b,a
        call wilder
        ld a,b
        jr z,$+4
        and 3                   ; twice a bar
        or a
        jr nz,$+6
        inc a
        ld (ix+TIME),a
        cp 2
        jr nz,.sing
        dec (ix+TIME)
        jr nz,.hush
        ld a,(ix+X)
        add a,8
        ld b,a
        ld a,(ix+Y)
        add a,2
        ld c,a
        call spit
.hush:  ld (ix+TIME),0
.sing:  ld a,(ix+TIME)
        dec a
        ld a,$45
        ld (ix+SPR),S_SING
        ret z
        ld (ix+SPR),S_SALT
        ld a,$05
        ret

; A knot of salt. What light it has left is in VX. A flame goes through it.
urchin: call shone
        jr nc,$+6
        ld (ix+VX),40
        ld a,(ix+VX)
        or a
        ld a,(ix+Y)
        jr z,.sink
        dec (ix+VX)
        sub 2
        jr c,.done
        ld c,a
        ld a,(ix+X)
        add a,12
        ld b,a
        call cellat
        or a
        ld a,c
        jr z,.set
        jr .done
.sink:  cp (ix+VY)
        jr z,.done
        inc a
.set:   ld (ix+Y),a
.done:  ld a,(ix+VX)
        or a
        ld a,S_URCH0
        jr z,$+3
        inc a
        ld (ix+SPR),a
        call sting
        ld a,$45
        ret

; A crab waits, dim, until there is a back to follow. Its claws go up, for TIME, and then
; it comes.
crab:   ld (ix+SPR),S_CRAB
        ld (ix+VY),0
        call shone
        jr c,.flee
        ld a,(ix+X)
        add a,12
        ld b,a
        call waist
        ld c,a
        call herod
        call wilder
        ld hl,88<<8|20
        jr z,$+4
        ld h,136
        call near
        jr nc,.waits
        ld a,(ix+TIME)
        cp 8
        jr z,.comes
        jr c,$+6
        ld (ix+TIME),0          ; it has only just come
        inc (ix+TIME)
        ld (ix+SPR),S_CLAWS
        call sting              ; whoever comes too near
        ld a,$45
        ret
.waits: ld (ix+TIME),0
        ld a,$05
        ret
.comes: call toward
        jr .go
.flee:  ld (ix+TIME),0
        call toward
        neg
.go:    add a,a
        ld (ix+VX+1),a
        call way
        call nz,move
        call sting
        ld a,$45
        ret

; Oil gathers for a tick and falls on the next, once a bar, twice with a lamp
; under it. It does not fall for the dark. A shot goes through it.
drip:   ld a,(ix+X)
        add a,4
        ld b,a
        ld a,(ix+Y)
        cp (ix+VY)
        jr nz,.falls
        ld a,(dark)
        or a
        jr nz,.none
        call herod
        ld c,e
        ld hl,40<<8|1
        call near
        ld bc,3
        jr c,.soon
        call wilder
        jr nz,.soon
        ld c,7
.soon:
        call tick
        inc a
        and c
        jr z,.swell
        dec a
        jr nz,.none
        or (ix+TIME)
        jr z,.none
.falls: ld a,(ix+VX+1)
        cp 7
        jr z,$+3
        inc a
        ld (ix+VX+1),a
        add a,(ix+Y)
        ld (ix+Y),a
        add a,8
        ld c,a
        ld a,(ix+X)
        add a,4
        ld b,a
        call cellat
        or a
        jr nz,.splash
        ld a,c
        cp 176
        jr nc,.splash
        sub 4
        ld c,a
        call herod
        ld hl,6<<8|TALL/2+3
        call near
        call c,wound
        ld (ix+SPR),S_DROP
        ld a,$42
        ret
.splash:
        ld hl,sfxdrip
        call sound
        ld a,(ix+VY)
        ld (ix+Y),a
.none:  xor a
        ld (ix+TIME),a
        ld (ix+VX+1),a
        ld (ix+SPR),255
        ret
.swell: inc a
        ld (ix+TIME),a
        ld (ix+SPR),S_DROP
        ld a,$02
        ret

; Bellows fill for four ticks, bright on the last, and blow for four: away from
; them, and the lamp out. They do no other harm.
bellows:
        ld (ix+SPR),S_BELL2
        call tick
        cp 2
        ld c,$02
        jr c,.done
        ld (ix+SPR),S_BELL0
        cp 3
        jr c,.done
        ld c,$42
        jr z,.done
        ld (ix+SPR),S_BELL1
        cp (ix+TIME)
        ld (ix+TIME),a
        ld hl,sfxdash
        call nz,sound
        ld a,(ix+X)
        add a,12
        ld b,a
        call waist
        ld c,a
        call herod
        ld hl,64<<8|20
        call near
        ld c,$42
        jr nc,.done
        call toward
        rla
        ld a,48
        jr nc,$+4
        ld a,-48
        ld (pace),a
        ld a,(dark)
        or a
        call z,snuff
        ld c,$42
.done:  ld a,c
        ret

; A stove walks, turns to a lamp that burns, opens for two ticks and throws.
; Without one it stands, and is cold.
stove:  ld (ix+VY),0
        ld a,(dark)
        or a
        jr nz,.cold
        call tick
        ld b,a
        call wilder
        ld a,b
        jr z,$+4
        or 4                    ; twice a bar
        cp 6
        jr nc,.open
        ld a,(ix+TIME)          ; 1: it has just been open
        dec a
        jr nz,.walk
        ld a,(ix+X)
        add a,8
        ld b,a
        ld a,(ix+Y)
        add a,4
        ld c,a
        call spit
.walk:  ld (ix+TIME),0
        call way
        push af
        call z,reverse
        pop af
        call nz,move
        ld c,$42
        jr .hot
.open:  ld a,(ix+TIME)
        cp 2                    ; it was open when she came in: not this time
        jr nc,$+6
        ld (ix+TIME),1
        call toward
        ld (ix+VX+1),a
        ld c,$46
        ld a,S_OPEN
        push bc
        call .turn
        jr .near
.hot:   push bc
        call .look
.near:
        call sting
        pop bc
        ld a,c
        ret
.cold:  ld (ix+TIME),0
.look:  ld a,S_STOVE
.turn:  bit 7,(ix+VX+1)
        jr z,$+3
        inc a
        ld (ix+SPR),a
        ld a,$02
        ret

; Eyes, through rock and all. A shot shuts them for two seconds.
glare:  ld a,(ix+LIFE)
        ld (ix+LIFE),255
        inc a
        jr z,.same
        cp 128
        jr c,.same              ; they only just came
        ld (ix+VX),50
.same:  ld (ix+SPR),255
        ld a,(ix+VX)
        or a
        jr z,.open
        dec (ix+VX)
.shut:  ld (ix+VY),0
        ret
.open:  ld a,(dark)
        or a
        jr nz,.shut
        ld a,(ix+VY)            ; they open, for a tick, and look
        cp 7
        jr z,.look
        jr c,$+6
        ld (ix+VY),0
        inc (ix+VY)
        ld (ix+SPR),S_SLIT
        ld a,$06
        ret
.look:  call herod
        ld a,d
        sub 12
        ld d,a
        ld a,e
        sub 13
        ld e,a
        call seek
        ld a,(clock)
        and 2
        call nz,wilder
        call nz,seek
        ld (ix+SPR),S_EYES
        call sting
        ld a,$46
        ret

; IX goes a pixel to D across, E down. Zero flag set if it was there.
seek:   ld c,0
        ld a,d
        cp (ix+X)
        jr z,.down
        inc c
        inc (ix+X)
        jr nc,.down
        dec (ix+X)
        dec (ix+X)
.down:  ld a,e
        cp (ix+Y)
        jr z,.done
        inc c
        inc (ix+Y)
        jr nc,.done
        dec (ix+Y)
        dec (ix+Y)
.done:  ld a,c
        or a
        ret

; The blind moth hears a shot, a jump, a landing, but no steps. VX and VY hold
; the place, TIME whether she was in the air, VX+1 how long it has listened: its wings
; open, and for a tick it only trembles.
blind:  ld a,(ix+SPR)
        ld (ix+SPR),S_BLIND
        inc a
        jr nz,.old
        ld a,(ix+X)
        ld (ix+VX),a
        ld a,(air)
        ld (ix+TIME),a
.old:   ld a,(air)
        ld b,a
        xor (ix+TIME)
        ld (ix+TIME),b
        ld hl,gun
        or (hl)
        jr z,.go
        call herod
        ld a,d
        sub 12
        ld (ix+VX),a
        ld a,e
        sub 11
        jr nc,$+3
        xor a
        ld (ix+VY),a
.go:    ld d,(ix+VX)
        ld e,(ix+VY)
        ld a,(ix+VX+1)
        cp 6
        jr nc,.flies
        ld a,d
        cp (ix+X)
        jr nz,.hears
        ld a,e
        cp (ix+Y)
        jr nz,.hears
        call touched            ; it feels her as well
        jr c,.hears
        ld (ix+SPR),S_BLIND0
        ld (ix+VX+1),0
        ld a,$04
        ret
.hears: inc (ix+VX+1)
        bit 1,(ix+VX+1)
        jr z,$+6
        ld (ix+SPR),S_BLIND0
        call sting
        ld a,$44
        ret
.flies: call seek
        jr nz,.goes
        ld (ix+VX+1),0
.goes:  call seek
        call wilder
        call nz,seek
        call sting
        ld a,$44
        ret

; Zero flag clear once the bell has rung.
wilder: ld a,(wild)
        or a
        ret
wild:   db 0

; A flea waits, folded and dim. A lamp that burns near it makes it glow for a
; tick, then it leaps at where she is, and lands, and is spent for a while: under
; it is the way. TIME: 0 it waits, up to 24 it is spent, 65 to 71 it will leap,
; 128 it flies.
flea:   ld a,(ix+SPR)
        ld (ix+SPR),S_FLEA0
        inc a
        jr nz,.old
        ld (ix+TIME),a          ; 0
        call .still
.old:   ld a,(ix+TIME)
        or a
        jr z,.wait
        jp m,.fly
        dec a
        ld (ix+TIME),a
        cp 64
        jr z,.leap
        jr c,.dim
        ld (ix+SPR),S_FLEA2
        call sting
        ld a,$44
        ret
.wait:  ld a,(dark)
        or a
        jr nz,.dim
        ld a,(ix+X)
        add a,12
        ld b,a
        ld a,(ix+Y)
        add a,8
        ld c,a
        call herod
        ld hl,80<<8|56
        call near
        jr nc,.dim
        ld (ix+TIME),71
        ld hl,sfxstep
        call sound
.dim:   ld a,$04
        ret
.leap:  ld (ix+TIME),128
        ld (ix+VY+1),-6         ; 45 up, 30 acts
        ld a,(hero+X)
        sub (ix+X)
        ld l,a                  ; carry: to the left
        sbc a,a
        ld h,a
        add hl,hl
        add hl,hl
        add hl,hl
        ld (ix+VX),l
        ld (ix+VX+1),h
        ld hl,sfxjump
        call sound
.fly:   ld (ix+SPR),S_FLEA1
        ld l,(ix+VY)
        ld h,(ix+VY+1)
        ld de,$0066
        add hl,de
        ld (ix+VY),l
        ld (ix+VY+1),h
        ld a,(ix+X)             ; a wall before it, and it drops
        add a,22
        bit 7,(ix+VX+1)
        jr z,$+4
        sub 20
        ld b,a
        ld a,(ix+Y)
        add a,8
        ld c,a
        call firm
        call nz,.stop
        call move
        call nc,.stop
        ld a,(ix+X)
        add a,12
        ld b,a
        ld a,(ix+Y)
        bit 7,(ix+VY+1)
        jr nz,.up
        add a,16
        ld c,a
        call firm
        jr z,.air
        ld a,c
        and $F8
        sub 16
        ld (ix+Y),a
        ld (ix+TIME),24
        ld hl,sfxstep
        call sound
        call .still
        jp .dim
.still: xor a
        ld (ix+VY),a
        ld (ix+VY+1),a
.stop:  xor a
        ld (ix+VX),a
        ld (ix+VX+1),a
        ret
.up:    ld c,a
        call firm
        jr z,.air
        ld (ix+VY),0            ; its head
        ld (ix+VY+1),0
.air:   call sting
        ld a,$44
        ret

; Zero flag set if one can pass at B,C: air, hot air, wicks.
firm:   call cellat
        cp 5
        jr c,.is
        cp 8
        jr nc,.is
        xor a
.is:    or a
        ret

; An echo of Alva, a step in red for each of hers, STEPS of them later. It stands
; when she does. Without a lamp there is none, and it begins again. TIME is the
; next place in trail, VX how many are filled, VY the last place.
STEPS   EQU 32
echo:   ld a,(dark)
        or a
        jp nz,.none
        bit 0,(ix+VX+1)         ; she has just come in
        jr nz,.none
        ld de,(hero+X-1)        ; D = X
        ld a,(hero+Y)
        ld e,a
        ld a,d
        cp (ix+VY)
        jr nz,.step
        ld a,e
        cp (ix+VY+1)
        jr z,.here
.step:  ld (ix+VY),d
        ld (ix+VY+1),e
        ld a,(ix+TIME)
        ld c,a
        inc a
        and STEPS-1
        ld (ix+TIME),a
        ld b,0
        ld hl,trail
        add hl,bc
        add hl,bc
        add hl,bc
        ld a,(ix+VX)
        cp STEPS
        jr nz,.fills
        ld a,(hl)               ; she was here
        ld (ix+X),a
        inc hl
        ld a,(hl)
        ld (ix+Y),a
        inc hl
        ld a,(hl)
        ld (ix+SPR),a
        dec hl
        dec hl
        jr .new
.fills: inc (ix+VX)
.new:   ld (hl),d
        inc hl
        ld (hl),e
        inc hl
        ld a,(hero+SPR)         ; 255 when she blinks
        inc a
        jr nz,$+4
        ld a,S_IDLE+1
        dec a
        ld (hl),a
.here:  ld a,(ix+VX)
        cp STEPS
        jr nz,.done
        ld a,(ix+X)
        add a,12
        ld b,a
        ld a,(ix+Y)
        add a,TALL/2
        ld c,a
        call herod
        ld hl,8<<8|TALL
        call near
        jr nc,.done
        ld a,(safe)
        or a
        jr nz,.done
        call wound              ; and it is gone, as if the lamp had been out
.none:  xor a
        ld (ix+VX),a
        ld (ix+VX+1),a
        ld (ix+TIME),a
        ld (ix+SPR),255
.done:  ld a,$42
        ret
trail:  ds STEPS*3
