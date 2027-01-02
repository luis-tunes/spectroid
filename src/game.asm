; A frame of the game: doors, keys, what is solid, what hurts, what is found.

think:  ld hl,clock
        inc (hl)
        ld hl,freeze            ; a kill holds the world for a moment
        ld a,(hl)
        or a
        jr z,$+4
        dec (hl)
        ret
        ld a,(fest)
        or a
        ld hl,party
        ld a,B_EVENTS
        jp nz,afar.to
        ld a,(named)
        or a
        ld hl,caption
        call nz,afar
        ld hl,fanfare
        ld a,(hl)
        or a
        jr z,.tuned
        dec (hl)
        call z,zone
.tuned: ld a,(over)
        or a
        ld hl,ending
        jp nz,afar
        call input
        ld a,(weight)           ; a room with the counterweight
        or a
        ld hl,lift
        call nz,afar
        ld a,(ride)
        or a
        ret nz
        ld a,(press)
        bit 6,a
        ld hl,map
        jp nz,afar
        ld hl,each
        call swift
        call shots
        call orbs
        call pickup
        call touch
        ld hl,(taper)            ; and going
        ld a,(warm)
        dec a
        or h
        or l
        ld hl,lights
        call nz,moves
        ld a,(lair)
        or a
        push af
        call nz,boss
        pop af
        ld hl,signal
        call z,swift
        call status
        ld a,(flee)
        or a
        ld hl,fleeing
        ld a,B_EVENTS
        call nz,afar.to
        jp leave

; Walk out of a side and into the next room.
leave:  ld ix,hero
        ld c,2
        ld a,(ix+X)
        or a
        jr z,.out               ; west
        inc c
        cp 230
        jr nc,.out              ; east
        ld c,1
        ld a,(ix+Y)
        cp 176-TALL
        jr nc,.out              ; south
        dec c
        cp 30-TALL
        ret nc
        bit 7,(ix+VY+1)
        ret z                   ; north
; The counterweight may go to a room that is not next door.
.out:   ld a,(ride)
        or a
        jr z,.door
        ld a,(pit)
        ld b,a
        rlca
        and 1                   ; 1 down, as C
        cp c
        jr nz,.door
        ld a,b
        and 127
        jr nz,.go
.door:  ld a,(where)            ; four neighbours a room
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld b,h
        add hl,bc
        ld de,around
        add hl,de
        ld a,(hl)
        cp 255
        ret z
.go:    ld (where),a
        dec c
        jp m,.north
        jr z,.south
        dec c
        ld a,226
        jr z,$+4
        ld a,4
        ld (ix+X),a
        jp enter
.south: ld (ix+Y),30-TALL
        jp enter
.north: ld (ix+Y),174-TALL
        ld hl,LEAP
        ld (hero+VY),hl
        call enter
        ld a,(hero+X)           ; her head is in it already
        add a,12
        ld b,a
        ld c,174-TALL
        call cellat
        cp HATCH
        ret nz
        jp gate

; pad: 0 left 1 right 2 jump 3 flame 5 gleam 6 map 7 snuff. Letters gleam with aim 2 and
; jump: see player. A stick has a way of its own for it.
input:  ld e,0
        ld bc,$DFFE
        in a,(c)
        rra
        jr c,$+4
        set 1,e                 ; P
        rra
        jr c,$+4
        set 0,e                 ; O
        ld hl,aim
        ld (hl),0
        ld b,$FB
        in a,(c)
        rra
        jr c,$+4
        ld (hl),1               ; Q
        ld b,$7F
        in a,(c)
        rra
        jr c,$+4
        set 3,e                 ; SPACE
        rra
        rra
        jr c,$+4
        set 2,e                 ; M
        ld b,$BF
        in a,(c)
        rra
        jr c,$+4
        set 6,e                 ; ENTER
        ld b,$FD
        in a,(c)
        bit 3,a
        jr nz,$+4
        set 7,e                 ; F
        rra
        jr c,$+4
        ld (hl),2               ; A
.arrow: ld d,0
        ld b,$FE
        in a,(c)
        bit 1,a
        jr nz,$+4
        set 2,e                 ; Z
        bit 2,a
        jr nz,$+4
        set 3,e                 ; X
        ld b,$EF
        rra
        jr c,.stick
        in a,(c)                ; the arrows are CAPS SHIFT and 5 6 7 8
        bit 2,a
        jr nz,$+4
        set 1,e                 ; right
        bit 3,a
        jr nz,$+4
        ld (hl),1               ; up
        bit 4,a
        jr nz,$+4
        ld (hl),2               ; down
        ld b,$F7
        in a,(c)
        bit 4,a
        jr nz,.port
        set 0,e                 ; left
        jr .port
.stick: in a,(c)                ; Sinclair stick: 6 7 8 9 0
        cpl
        and 31
        rra
        rl d                    ; fire
        rra
        rl d                    ; up
        rra
        rl d                    ; down
        rra
        rl d                    ; right
        rra
        rl d                    ; left
.port:  ld a,(kempston)
        or a
        jr z,.mix
        in a,(31)               ; right 0, left 1, down 2, up 3, fire 4
        ld l,a
        rra
        jr nc,$+4
        set 1,d
        rra
        jr nc,$+4
        set 0,d
        ld a,l
        and $1C
        or d
        ld d,a
.mix:   ld a,d                  ; left 0, right 1, down 2, up 3, fire 4
        and 3
        or e
        ld e,a
        ld hl,aim
        bit 4,d
        jr z,.free
        set 3,e
        bit 3,d
        jr z,.got
        ld a,(pad)              ; a shot does not cut the jump
        and 4
        jr nz,.up
        inc (hl)                ; fire held: up aims
        jr .got
.free:  bit 3,d
        jr z,.down
        call aboard
        jr nz,.up
        ld (hl),1
        jr .got
.up:    set 2,e
        jr .got
.down:  bit 2,d
        jr z,.got
        ld (hl),2
        call aboard
        jr z,.got
        set 5,e
.got:   ld hl,pad
        ld a,(hl)
        ld (hl),e
        cpl
        and e
        ld (press),a
        ret

; Zero flag set if she stands on the counterweight at rest: there up and down are its own.
aboard: ld a,(weight)
        and 3
        jr z,.no
        ld a,(air)
        or a
        ret nz
        ld a,(hero+Y)
        cp REST-TALL
        ret nz
        ld a,(hero+X)
        sub SHAFT*8-8
        cp 41
        jr nc,.no
        xor a
        ret
.no:    or 1
        ret

; A Kempston port that is not there does not read as steady zero.
stick:  ld bc,2000
        ld e,0
.l:     in a,(31)
        or e
        ld e,a
        dec bc
        ld a,b
        or c
        jr nz,.l
        ld a,e
        or a
        ld a,1
        jr z,.set
        xor a
.set:   ld (kempston),a
        ret

; A = what fills pixel B across, C down. Beyond the room is empty.
cellat: ld a,c
        cp 176
        jr nc,.none
        and $F8                 ; row*32
        ld l,a
        ld h,CELL>>10
        add hl,hl
        add hl,hl
        inc h                   ; CELL is a page past a multiple of 4
        ASSERT (CELL&$3FF) == $100
        ld a,b
        rrca
        rrca
        rrca
        and 31
        or l
        ld l,a
        ld a,(hl)
        ret
.none:  xor a
        ret

; Zero flag clear if BC is in something solid to the hero.
hard:   call cellat
        cp LOCK
        jr nc,.lock
        cp ROCK
        jr z,.yes
        cp RDOOR
        jr z,.yes
        cp WALL
        jr nz,.no
        ld a,(dash)
        or a
        jr z,.yes
.no:    xor a
        ret
.lock:  cp SHADE
        jr nz,.cord
        ld a,(dark)
        or a
        jr nz,.no
.yes:   or 1
        ret
.cord:  and 15                  ; one that burns away is as soft as it was
        cp WICK
        ret

; Move the hero two pixels, D = -2 or 2. Zero flag clear if blocked.
step:   ld a,(ix+X)
        add a,16
        bit 7,d
        jr z,$+4
        sub 9
        add a,d
        ld b,a
        ld a,(ix+Y)
        add a,SIDE
        ld c,a
.row:   call hard               ; closer than a cell: a lip may be that thin
        ret nz
        ld a,c
        add a,RIB
        ld c,a
        sub (ix+Y)
        cp TALL
        jr c,.row
        ld a,(ix+X)
        add a,d
        cp 231
        ccf
        jr c,.edge
        ld (ix+X),a
.edge:  xor a
        ret

; Zero flag clear if there is ground under the hero's feet, or at height C.
floor:  ld a,(ix+Y)
        add a,TALL
        ld c,a
.under: ld a,(ix+X)
        add a,8
        ld b,a
        call .foot
        ret nz
        ld a,b
        add a,7
        ld b,a
.foot:  call hard
        ret nz
        call cellat
        cp PLANK
        jr z,.plank
        cp DUSK
        jr nz,.none
        ld a,(dark)
        or a
        jr nz,.plank
.none:  xor a
        ret
.plank: ld a,(air)              ; only from above
        or a
        jr z,.yes
        ld a,(wasy)
        add a,TALL-1
        xor c
        and $F8
        ret
.yes:   or 1
        ret

; Dust at both sides of the feet, where few others move. Its pictures lie on
; whole cells, clear of the dark the hero stands in.
puff:   ld a,(foe1)
        ld iy,orb0
        or (iy+ALIVE)
        ld iy,ghost0
        or (iy+ALIVE)
        ld hl,lair
        or (hl)
        ret nz
        ld a,(ix+X)
        sub 2
        call nc,.one
        ld iy,ghost1
        ld a,(ix+X)
        cp 218                  ; no room for it in the last column
        ret nc
        add a,30
.one:   and $F8
        ld (iy+X),a
        ld a,(ix+Y)
        add a,TALL-9
        ld (iy+Y),a
        ld (iy+ALIVE),11
        ld (iy+TIME),9
        ld (iy+SPR),S_DUST0
        ld (iy+INK),0           ; whatever lies there gives the colour
        ret

; Where the lamp points: A = 0 ahead, 1 up.
aimed:  ld a,(aim)
        and 1
        ret

; Move IX. No carry if it left the room.
move:   ld c,231
.until: ld l,(ix+2)
        ld h,(ix+X)
        ld e,(ix+VX)
        ld d,(ix+VX+1)
        add hl,de
        ld a,h
        cp c
        ret nc
        ld (ix+2),l
        ld (ix+X),h
        ld l,(ix+4)
        ld h,(ix+Y)
        ld e,(ix+VY)
        ld d,(ix+VY+1)
        add hl,de
        ld a,h
        cp 166
        ret nc
        ld (ix+4),l
        ld (ix+Y),h
        ret

shots:  ld a,(dash)
        ld hl,shot0+ALIVE
        or (hl)
        ld hl,shot1+ALIVE
        or (hl)
        ld hl,shot2+ALIVE
        or (hl)
        ld hl,volley
        call nz,light
        ld ix,ghost0
        call fade
        ld ix,ghost1
fade:   ld a,(ix+ALIVE)
        or a
        ret z
        dec (ix+TIME)
        jr z,.gone
        ld a,(ix+ALIVE)         ; dust thins out
        cp 11
        ret nz
        ld a,(ix+TIME)
        cp 6
        jr z,$+5
        cp 3
        ret nz
        inc (ix+SPR)
        ret
.gone:  ld (ix+ALIVE),0
        ret

; Go to HL, in the bank of light.asm, and come back to this one.
light:  ld c,a
        ld a,(bank)
        push af
        ld a,B_LIGHT
        call setbank
        ld a,c
        call .there
        pop af
        jp setbank
.there: jp (hl)

; Turn IX, centred on BC, into an explosion; a spent flame only a star. Both stand
; on whole columns, so they have one shift.
burst:  ld a,(ix+ALIVE)
        dec a
        jr nz,blast
        ld hl,sfxtap            ; not heard over what it hit
        ld de,S_HIT0<<8|5
        ld a,b
        and $F8
        cp 240                  ; two columns are put back
        jr c,$+4
        ld a,240
        ld b,a
        ld a,c
        sub 4
        jr blast.put
blast:  ld hl,sfxburn
        ld de,S_BOOM0<<8|12
        ld a,b
        sub 8
        jr nc,$+3
        xor a
        and $F8
        cp 224                  ; four columns are put back, so four must fit
        jr c,$+4
        ld a,224
        ld b,a
        ld a,c
        sub 8
.put:
        jr nc,$+3
        xor a
        cp 160
        jr c,$+4
        ld a,160
        ld (ix+Y),a
        ld (ix+X),b
        ld (ix+SPR),d
        ld (ix+TIME),e
        ld (ix+ALIVE),9
        ld (ix+INK),$47
        jp sound
boom:   dec (ix+TIME)
        ld a,(ix+TIME)
        jr nz,.on
        ld (ix+ALIVE),0
        ret
.on:    ld b,$46                ; white, yellow, and red at the end
        cp 9
        jr z,.next
        cp 6
        jr z,.next
        cp 3
        ret nz
        ld b,$42
.next:  ld (ix+INK),b
        inc (ix+SPR)
        ret

; Carry if points BC and DE are closer than H by L.
near:   ld a,b
        sub d
        jr nc,$+4
        neg
        cp h
        ret nc
        ld a,c
        sub e
        jr nc,$+4
        neg
        cp l
        ret

; DE = middle of the hero.
herod:  ld a,(hero+X)
        add a,12
        ld d,a
        ld a,(hero+Y)
        add a,TALL/2
        ld e,a
        ret

; A = the row to touch IX at: of the last 16, the middle.
waist:  ld a,(ix+ALIVE)
        cp WALKER
        ld a,(ix+Y)
        jr nz,$+4
        add a,TALL-16
        add a,8
        ret

; Touching IX hurts, and throws away from BC.
bite:   call touched
        ret nc
wound:  ld a,(safe)
        or a
        ret nz
        ld (nipped),a
        ld a,50
        ld (safe),a
        ld a,10
        ld (stun),a
        push bc
        push de
        ld a,(hero+X)
        ld d,a
        add a,12
        cp b
        ld e,FAST
        ld a,23
        jr nc,.away
        ld e,-FAST
        xor a
.away:  add a,d
        ld b,a
        ld a,(hero+Y)           ; rock behind her: the other way
        add a,5
        ld d,3
.rock:  ld c,a
        call hard
        jr nz,.back
        ld a,c
        add a,TALL/2-4
        dec d
        jr nz,.rock
        ld a,e
        jr .thrown
.back:  xor a
        sub e
.thrown:
        ld (pace),a
        pop de
        pop bc
        ld hl,-$0240
        ld (hero+VY),hl
        ld hl,air
        ld a,(hl)
        or a
        jr nz,$+3
        inc (hl)
        ld hl,sfxhurt
        call sound
        ld hl,hp                ; one flame, whoever it was
        dec (hl)
        ret nz
        ld hl,sfxfail
        call sound
        ld a,2
        ld (over),a
        ld a,100
        ld (wait),a
        ret
; Carry if she touches IX. BC = its middle.
touched:
        ld a,(ix+ALIVE)
        call extent
        add a,(ix+Y)
        ld c,a
        ld a,(ix+X)
        add a,12
        ld b,a
        ld de,4<<8|TALL/2       ; and half of her: they touch, or they do not
        add hl,de
        call herod
        jp near

; Half the size of what is of kind A: H across, L down. A = how far down its middle is,
; for all stand on the floor of their picture. Keeps BC.
extent: cp WALKER
        jr z,.tall
        cp SINGER
        jr z,.tall
        sub MOTH
        ld hl,8<<8|8            ; a boss sees to it itself
        cp EMBERS-MOTH+2
        jr nc,.mid
        ld hl,.sizes
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        ld h,0
        ld l,a
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        and 15
        ld l,a
.mid:   ld a,16
        sub l
        ret
.tall:  ld hl,6<<8|TALL/2
        ld a,l
        ret
.sizes: db $86,0,$64,$88,0,0    ; moth, spider, wheel
        db $55,$86,$23,$77,$88,$63,$85,$23,$65 ; urchin, crab, drop, bellows, stove, eyes, blind, embers, flea

; An orb leaves BC for the hero and takes 64 frames.
spit:   ld a,(dark)             ; nor at what it cannot see
        or a
        ret nz
        ld iy,orb0
        ld h,3
.find:  ld a,(iy+ALIVE)
        or a
        jr z,.free
        ld de,OBJ
        add iy,de
        dec h
        jr nz,.find
        ret
.free:  ld (iy+ALIVE),1
        ld (iy+X),b
        ld (iy+Y),c
        ld (iy+SPR),S_ORB0
        ld (iy+INK),$45
        call herod
        ld a,d
        sub b
        call .speed
        ld (iy+VX),l
        ld (iy+VX+1),h
        ld a,e
        sub c
        call .speed
        ld (iy+VY),l
        ld (iy+VY+1),h
        ld hl,sfxspit
        jp sound
.speed: ld l,a                  ; carry: negative
        sbc a,a
        ld h,a
        add hl,hl
        add hl,hl
        ret

orbs:   ld ix,orb0
        call orb
        ld ix,orb1
        call orb
        ld ix,orb2
orb:    ld a,(ix+ALIVE)
        or a
        ret z
        cp 3
        jp nc,boom
        ld a,(clock)
        and 4
        ld a,$45
        jr z,$+4
        ld a,$47
        ld (ix+INK),a
        call move
        jr nc,.gone
        ld a,(ix+X)
        add a,4
        ld b,a
        ld a,(ix+Y)
        add a,4
        ld c,a
        call cellat
        cp ROCK
        jr z,.gone
        cp LOCK
        jr nc,.gone
        call herod
        ld hl,6<<8|TALL/2+2
        ld a,(ix+SPR)
        cp S_WAVE               ; a wave stands twice as high
        jr nz,$+5
        ld hl,8<<8|TALL/2+6
        call near
        ret nc
        call wound
.gone:  ld (ix+ALIVE),0
        ret

; The medal for the time, if it is known: carry then. Under ten minutes, twenty, thirty.
medal:  ld hl,.code
        ld c,$78
        jr nc,.say
        ld hl,(digits+4)        ; hours
        ld a,h
        or l
        ld a,3
        jr nz,$+5
        ld a,(digits+3)         ; tens of minutes
        cp 3
        jr c,$+4
        ld a,3
        ld hl,.inks
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld c,(hl)
        sub low .inks
        ld hl,.names
        ld de,16
        inc a
        jr .in
.l:     add hl,de
.in:    dec a
        jr nz,.l
.say:   push bc                 ; under the map of the night
        ld de,22<<8|8
        ld b,16
        call print
        pop bc
        ld hl,$5800+22*32+8
        ld b,16
        jp status.ink
.inks:  db $70,$78,$57,$78
.names: db "  GOLD  MEDAL   "
        db " SILVER  MEDAL  "
        db " BRONZE  MEDAL  "
        db "MEDALS: UNDER 30"
.code:  db "NO TIME: BY CODE"

; Items: 2 wings, 3 ember, 4 gleam, 5 tank, SAIL, SNUFF.
answer: ld a,B_FOUND            ; the tune that answers
        ld hl,T_FOUND
        call play
        ld a,228                ; five pulses, a little early
        ld (fanfare),a
        ret

pickup: ld ix,item
        ld a,(ix+ALIVE)
        or a
        ret z
        ld a,(ix+X)
        add a,4
        ld b,a
        ld a,(ix+Y)
        add a,4
        ld c,a
        call herod
        ld hl,12<<8|TALL/2+6
        call near
        ret nc
        ld a,(ix+LIFE)
        call mark
        ld a,1                  ; see party
        ld (fest),a
        ld a,(ix+ALIVE)
        ld hl,powers
        cp 2
        jr nz,.pod
        set 0,(hl)
        ret
.pod:   cp 3
        jr nz,.haste
        set 2,(hl)
        ret
.haste: cp 4
        jr nz,.tank
        set 1,(hl)
        ret
.tank:  cp SAIL
        jr nz,.snuff
        set 4,(hl)
        ret
.snuff: cp SNUFF
        jr nz,.vial
        set 3,(hl)
        ret
.vial:  ld a,(maxhp)            ; 5 to 10; an old code may bring more
        cp 10
        adc a,0
        ld (maxhp),a
        ld (hp),a
        ret

; The bosses live in one bank.
boss:   cp BOSS
        ld hl,falena
        jr z,$+5
        ld hl,choir
        ld a,B_HYMN
        jp afar.to

; Life and the ember that gathers are only colours. The last flame of life
; beats with the signal.
status: ld a,(hp)
        ld d,a
        or a
        jr z,.now
        ld a,(clock)            ; every other frame will do
        rra
        ret c
.now:   ld a,(maxhp)
        ld b,a
        ld a,d
        ld c,$47
        dec a
        jr nz,.life
        call beacon
        jr c,.life
        ld c,$42
.life:  push de
        push bc
        ld hl,(hp)              ; and maxhp
        ld de,(shown)
        xor a
        sbc hl,de
        call nz,lives
        pop bc
        ld hl,$5800+23*32+4     ; the number
        ld b,5
        call .ink
        ld l,low($5800+23*32+1) ; the flame, which has burned low under a half
        ld b,2
        call .ink
        pop de
        ld a,(maxhp)
        srl a
        cp d
        jr c,$+4
        ld c,1
        ld hl,$5800+22*32+1
        ld b,2
        call .ink
        ld a,(powers)
        and 4
        ret z
        ld a,(dark)             ; a lamp put out has none to show
        or a
        ld a,(charge)
        jr z,$+3
        xor a
        rrca
        rrca
        rrca
        ld d,a
        ld bc,5<<8|$46
        ld hl,$5800+23*32+26
.bar:   ld a,d
        or a
        ld a,$01
        jr z,.dark
        dec d
        ld a,c
.dark:  ld (hl),a
        inc hl
        djnz .bar
        ret

.ink:   ld (hl),c
        inc hl
        djnz .ink
        ret

; Life is one large flame and a number: what she has, and what she may have.
lives:  ld hl,(hp)
        ld (shown),hl
        ld de,.text
        ld a,l
        call .number
        ld a,"/"
        ld (de),a
        inc de
        ld a,h
        call .number
        ld a," "
.blank: ld (de),a
        inc de
        bit 3,e                 ; to the end of the text
        jr z,.blank
        ld hl,.text
        ld de,23<<8|4
        ld b,5
        call print
        ld de,flare
        ld hl,$4000+$1000+6*32+1
        call .half
        ld hl,$4000+$1000+7*32+1
.half:  ld b,8
.line:  ld a,(de)
        ld (hl),a
        inc de
        inc l
        ld a,(de)
        ld (hl),a
        inc de
        dec l
        inc h
        djnz .line
        ret
; A in letters at DE, two if it takes two.
.number:
        ld b,"0"-1
.ten:   inc b
        sub 10
        jr nc,.ten
        add a,10+"0"
        ld c,a
        ld a,b
        cp "0"
        jr z,.one
        ld (de),a
        inc de
.one:   ld a,c
        ld (de),a
        inc de
        ret
        ALIGN 16                ; .blank stops at bit 3
.text:  ds 8
flare:
        db $01,$80,$03,$80,$03,$C0,$07,$C0
        db $0F,$E4,$0F,$E6,$1F,$F6,$3F,$FE
        db $3F,$FE,$7E,$FE,$7C,$FE,$78,$7E
        db $78,$3E,$3C,$3C,$1E,$78,$07,$E0

; A = the room where the story waits for her: the first thing not done yet.
goal:   ld hl,goals-1
.next:  inc hl
        ld a,(hl)
        inc hl
        inc a
        jr z,.found
        dec a
        push hl
        push af
        call marked             ; bit 7 does not count here
        pop bc
        pop hl
        jr nz,.next
        bit 7,b                 ; or SNUFF will do as well
        jr z,.found
        ld a,(powers)
        and 8
        jr nz,.next
.found: ld a,(hl)
        ret

; A keeper on the map for each room that has one and has been seen: grey, and yellow
; once it is lit. For the map only, whose bank must be in.
wardens:
        ld de,.keeper
        ld hl,$5800+7*32+18     ; and one beside their number
        ld c,$45
        call stamp
        ld hl,kept
.next:  ld a,(hl)
        inc a
        ret z
        inc hl
        push hl
        inc hl
        ld a,(hl)
        call marked
        pop hl
        jr z,.skip
        dec hl
        ld a,(hl)
        inc hl
        push hl
        call marked
        pop hl
        ld c,$07
        jr z,$+4
        ld c,$46
        ld a,(hl)
        ld (count),a
        push hl
        push bc
        call seat               ; its first pane: a lamp is in the middle one
        pop bc
        ld hl,BOXH/2*32
        add hl,de
        ld de,.keeper
        call stamp
        pop hl
.skip:  inc hl
        inc hl
        jr .next
.keeper: db $42,$24,$3C,$5A,$7E,$3C,$7E,$7E
        INCLUDE "goals.inc"

random: push hl
        ld hl,(seed)
        ld a,h
        rra
        ld a,l
        rra
        xor h
        ld h,a
        ld a,l
        rra
        ld a,h
        rra
        xor l
        ld l,a
        xor h
        ld h,a
        ld (seed),hl
        pop hl
        ret
