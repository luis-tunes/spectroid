; The Choir. Three of salt and a bell. They sing in the rhythm of the signal,
; short, short, long, and in the dark the note leaves them, at its own height:
; low to be jumped, high to be stood under. A mouth that holds the long note
; is open, and takes light. Three lights quiet a voice, or one ember.
;   0 they ask, E B C     1 one at a time, then one with the bell
;   2 the bell falls      3 the third, who was behind it, up in its breath
;   4 they bow, and the lamp may answer
turn3   EQU perch               ; the bell: which third of it moves
fell    EQU furl                ; lines it has fallen
who     EQU act                 ; bits: low, middle, bell, third
steps   EQU level
sung    EQU gale                ; bits: the note has left, a shard hangs
fed     EQU gulp
wants   EQU strip               ; lights each still wants
breath  EQU strip+3             ; the row its hot air has reached
note    EQU strip+4             ; an effect of two frames, made as it goes
LOWY    EQU 120                 ; their mouths
ALONG   EQU 144-TALL/2-4        ; where a note runs: at the height of her middle
MIDY    EQU 80                  ; notes leave four lines lower
TOPY    EQU 32
lowc    EQU fcol                ; where the low one is, a column, and the high one, a row
highr   EQU frow
ALOFT   EQU 100-TALL                  ; she is up there, by the third
LOWC    EQU 3                   ; and where they stood
HIGHR   EQU 8
BELLX   EQU 11                  ; its box, in cells and lines
BELLW   EQU 10
BELLY   EQU 16
BELLH   EQU 56

choir:  ld a,(lair)
        cp FIRST
        jp z,first
        ld ix,foe0
        ld hl,sight
        ld a,(hl)
        or a
        jr z,.on
        ld (hl),0
        ld hl,.new
        ld de,perch
        ld bc,13
        ldir
        ld (ix+LIFE),200
        ld hl,HIGHR<<8|LOWC
        ld (lowc),hl
        xor a
        ld (.phase),a
        ld a,M_CHOIR
        call marked
        jp nz,.after
.on:    ld (ix+ALIVE),0         ; a mouth shut
        ld a,(bars)
        ld hl,did
        cp (hl)
        ld (hl),a
        call nz,.bar
        call .fed
        ld a,(beat)             ; C = who is lit
        ld c,0
        cp 60
        jr nc,.dark
        cp 36
        jr nc,.lit
        ld e,a
        sub 18
        jr nc,$+3
        ld a,e
        cp 9
        jr nc,.dark
.lit:   ld a,(who)
        ld c,a
        cp 7                    ; they ask: one each
        jr nz,.dark
        ld a,(beat)
        ld c,1
        cp 18
        jr c,.dark
        inc c
        cp 36
        jr c,.dark
        ld c,4
.dark:  ld a,(struck)
        or a
        ld a,c
        jr z,$+4
        set 7,a
        ld l,a
        and 11                  ; a mouth that sings is gold, and takes light
        ld a,l
        jr z,.steady
        ld a,(stage)
        or a
        ld a,l
        jr z,.steady
        ld a,(fed)              ; once a bar
        or a
        ld a,l
        jr nz,.steady
        bit 3,a                 ; the third only from as high as it is
        jr z,.gold
        ld a,(hero+Y)
        cp ALOFT
        ld a,l
        jr nc,.steady
.gold:
        ld a,(clock)
        and 4
        ld a,l
        set 5,a
        jr z,.steady
        set 6,a
.steady:
        ld hl,seen
        cp (hl)
        ld (hl),a
        push bc
        call nz,.paint
        pop bc
        call .sing
        ld a,(stage)
        dec a
        jr z,.voices
        dec a
        jp z,.tumble
        dec a
        jr z,.voices
        dec a
        jp z,.bow
        ret

; The notes: open. The dark: it leaves.
.voices:
        call .roam
        ld iy,orb0              ; a note that fell runs along the floor
        call .lands
        ld iy,orb1
        call .lands
        ld a,(seen)
        bit 5,a
        call nz,.open
        ld a,(beat)
        cp 36
        ret c
        ld hl,sung
        cp 60
        jr nc,.leave
        ld a,(who)
        bit 2,a                 ; the bell shakes a shard loose
        ret z
        bit 1,(hl)
        ret nz
        ld a,(dark)             ; nor at what they cannot see
        or a
        ret nz
        set 1,(hl)
        ld hl,0
        ld (orb2+VX),hl
        ld (orb2+VY),hl
        ld iy,orb2
        ld (iy+SPR),S_ORB0
        ld a,(hero+X)
        add a,8
        ld (iy+X),a
        ld (iy+Y),17
        ld (iy+ALIVE),1
        ret
.open:  call .mouth
        ld (ix+X),d
        ld a,e
        sub 14
        jr nc,$+3
        xor a
        ld (ix+Y),a
        ld (ix+ALIVE),CHOIR
        ret
.leave: bit 0,(hl)
        ret nz
        set 0,(hl)
        ld hl,orb2+VY+1
        ld (hl),3
        ld a,(who)
        and 11                  ; quiet now
        ret z
        call .mouth
        ld bc,0                 ; along the floor, to where she is
        ld iy,orb0
        ld a,(who)
        rra
        jr nc,.high
        ld a,(hero+X)
        cp d
        ld hl,$0280
        jr nc,.wave
        ld hl,-$0280
        jr .wave
.high:  ld b,3                  ; or down to it first
        ld hl,-$0100
        rra
        jr c,.wave
        ld h,l                  ; the third has two: straight down,
        ld a,(hero+Y)
        cp ALOFT
        jr nc,.twins
        ld b,l                  ; or to its sides if she is up there
        ld hl,-$0280
.twins: push de
        push bc
        push hl
        call .wave
        pop hl
        pop bc
        pop de
        xor a
        sub l
        ld l,a
        sbc a,a
        sub h
        ld h,a
        ld iy,orb1
.wave:  ld (iy+VX),l
        ld (iy+VX+1),h
        ld (iy+VY),c
        ld (iy+VY+1),b
        ld (iy+SPR),S_WAVE
        ld a,d
        add a,8
        ld (iy+X),a
        ld a,e
        sub 4
        ld (iy+Y),a
        ld (iy+ALIVE),1
        ld hl,sfxspit
        jp sound
; Orb IY has come down: the first goes to her, the second away.
.lands: ld a,(iy+ALIVE)
        dec a
        ret nz
        or (iy+VY+1)
        ret z
        ld a,(iy+Y)
        cp ALONG-2
        ret c
        ld (iy+Y),ALONG
        ld (iy+VY+1),0
        ld a,(hero+X)
        add a,8
        cp (iy+X)
        sbc a,a                 ; carry: she is to the left
        push iy
        pop hl
        ld de,-orb1
        add hl,de
        ld h,a
        ld a,l
        or a
        ld a,h
        jr nz,$+3
        cpl
        ld hl,$0280
        or a
        jr z,$+5
        ld hl,-$0280
        ld (iy+VX),l
        ld (iy+VX+1),h
        ld hl,sfxland
        jp sound

; D, E = the mouth of who sings, as a foe stands and its middle.
.mouth: ld a,(who)
        rra
        jr nc,.not1
        ld a,(lowc)
        add a,a
        add a,a
        add a,a
        add a,4
        ld d,a
        ld e,LOWY
        ret
.not1:  rra
        jr nc,.not2
        ld a,(highr)
        add a,a
        add a,a
        add a,a
        add a,MIDY-HIGHR*8
        ld e,a
        ld d,204
        ret
.not2:
        ld de,116<<8|TOPY
        ret

; Light in the mouth.
.fed:   ld a,(ix+LIFE)
        ld (ix+LIFE),200
        sub 200
        ret z
        neg
        ld c,a
        ld a,1
        ld (fed),a
        call .whose
        ld a,(hl)
        sub c
        jr z,$+4
        jr nc,$+3
        xor a
        ld (hl),a
        ret nz
        ld hl,who
        ld a,(hl)
        and 4
        ld (hl),a
        ld hl,sfxbreak
        jp sound
; HL = the voice of who sings.
.whose: ld hl,wants
        ld a,(who)
        rra
        ret c
        inc hl
        rra
        ret c
        inc hl
        ret

.new:   db 0,0,0,0,255,255,0,0,0, 3,3,3, 17

; A bar begins.
.bar:   xor a
        ld (sung),a
        ld (fed),a
        ld (who),a
        ld a,(stage)
        dec a
        jr z,.two
        dec a
        jr z,.fallen
        dec a
        jr z,.third
        dec a
        jp z,.done
        ld hl,steps             ; silence, the question, and then
        ld a,(hl)
        inc (hl)
        or a
        ret z
        dec a
        ld a,7
        jr z,.sings
        ld (hl),0
        ld a,1
        ld (stage),a
.two:   ld hl,(wants)
        ld a,h
        or l
        jr z,.fall
        ld a,(bars)             ; in turn
        and 1
        inc a
        inc l
        dec l
        jr z,.alone
        inc h
        dec h
        jr nz,.sings
.alone: ld a,l                  ; or with the bell
        or a
        ld a,5
        jr nz,.sings
        inc a
.sings: ld (who),a
        ret
.says:  ld (more),hl
        ld a,3
        ld (soon),a
        ld a,1
        ld (named),a
        ret
.fall:  ld hl,(lowc)            ; each to its place first
        ld de,HIGHR<<8|LOWC
        or a
        sbc hl,de
        ret nz
        ld a,1                  ; no time for a fire on the floor
        ld (shot2+TIME),a
        inc a
        ld (stage),a
        ld a,4
        ld (who),a
        ld hl,sfxwake
        jp sound
.fallen:
        ld a,(breath)
        cp 2
        ret nc
        ld a,3
        ld (stage),a
.third: ld a,(wants+2)
        or a
        ld a,8
        jr nz,.sings
        ld a,4
        ld (stage),a
        xor a
        ld (steps),a
        ret
.done:  pop hl
        xor a
        ld (lair),a
        ld (who),a
        call .paint
        ld a,M_CHOIR
        call fulfil
        ld a,SEAL
        call loosen
        jp answer

; The bell comes down, 72 lines, a third of it a frame, and the ground breathes.
.tumble:
        ld a,(turn3)
        ld hl,steps
        or (hl)
        jr nz,.going
        ld a,(beat)
        cp 60
        ld a,$42                ; the floor says where
        jr c,.floor
        ld a,(ABASE+18*32+BELLX-1)
        call .floor
        ld hl,ABASE+2*32+BELLX
        ld bc,16<<8|BELLW
        ld a,$45
        call .tint
.going: ld a,(clock)
        and 3
        call z,renew            ; who stands before it
        ld a,(steps)
        cp .last-.pace
        jr nc,.air
        call .sink
        ld a,(steps)
        cp .last-.pace
        jr nz,.under
        ld hl,sfxbreak
        call sound
        ld a,4
        ld (seen),a
        jp .paint
.floor: ld hl,ABASE+18*32+BELLX
        ld bc,1<<8|BELLW
        jp .tint
.under: ld a,(hero+X)           ; do not stand there
        sub BELLX*8-20
        cp BELLW*8+16
        ret nc
        ld a,(fell)
        add a,BELLY+BELLH-4
        ld hl,hero+Y
        cp (hl)
        ret c
        ld b,128
        jp wound
.air:   ld a,(breath)
        cp 2
        ret c
        ld b,a                  ; B = a row of cells, one side a frame
        ld c,21
        ld hl,turn3
        inc (hl)
        bit 0,(hl)
        jr nz,.shaft
        dec a
        ld (breath),a
        ld c,8
.shaft: push bc
        ld l,b
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld b,0
        add hl,bc
        push hl
        ld de,CELL
        add hl,de
        ld a,HOT
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        pop hl
        ld de,ABASE
        add hl,de
        ld bc,1<<8|3
        ld a,$05
        call .tint
        pop bc
        push bc
        ld a,c
        ld bc,3
        call .box
        pop bc
        push bc
        ld a,b
        add a,a
        add a,a
        add a,a
        ld c,a                  ; a line
        ld b,8
.thread:
        push bc
        ld a,c
        and 31
        ld l,a
        add a,a
        add a,l
        ld l,a
        ld h,0
        ld de,THIRD+4*BELLH
        add hl,de
        ld a,c
        call .lay
        pop bc
        inc c
        djnz .thread
        pop bc
        ret

.pace:  db 1,2,3,4,6,8,8,8,8,8,8,8
.last:

; Move a third of the bell one step, the lowest first.
.sink:  ld a,BELLX
        ld bc,BELLW
        call .box
        ld a,(steps)
        ld l,a
        ld h,0
        ld de,.pace
        add hl,de
        ld e,(hl)               ; E = lines, D = the top
        ld a,(fell)
        add a,BELLY
        ld d,a
        ld hl,turn3
        inc (hl)
        ld a,(hl)
        ld bc,22<<8|BELLH-1
        dec a
        jr z,.part
        ld bc,21<<8|BELLH-23
        dec a
        jr z,.part
        ld b,0
        ld (hl),b               ; the last, and the lines it leaves
        ld a,(fell)
        add a,e
        ld (fell),a
        ld hl,steps
        inc (hl)
        ld a,BELLH-43
        ld c,a
        dec c
        add a,e
        ld b,a
.part:  ld a,d
        add a,e
        add a,c
; Lines A and up, B of them, come from E lines above, or from nothing at D.
.slide: push af
        push bc
        push de
        ld c,a
        sub e
        cp d
        jr c,.gap
        call .line
        ld de,BG
        add hl,de
        jr .copy
.gap:   ld hl,.empty
        ld a,(.wide)            ; the bell uncovers the third
        cp BELLW
        jr nz,.copy
        ld a,c
        sub BELLY
        cp BELLH
        jr nc,.copy
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,THIRD
        add hl,de
        ld de,.empty+3
        push bc
        ld bc,4
        ldir
        pop bc
        ld hl,.empty
.copy:  ld a,c
        call .lay
        ld hl,0
        ld (.empty+3),hl
        ld (.empty+5),hl
        pop de
        pop bc
        pop af
        dec a
        djnz .slide
        ret
.empty: ds BELLW

; Work on C columns from A on.
.box:   ld (.col),a
        ld (.wide),bc
        ret
; HL = line A of the box, from the top of a picture.
.line:  rrca
        rrca
        rrca
        ld h,a
        and $E0
.col    EQU $+1
        or 0
        ld l,a
        ld a,h
        and $1F
        ld h,a
        ret
; Lay the bytes at HL on line A of the room, the clean one and the screen.
.lay:   push af
        push hl
        call .line
        ld b,h
        ld c,l
        pop hl
        ld a,b
        add a,high BG
        ld d,a
        ld e,c
        call .put
        ld a,b
        add a,high BUF
        ld d,a
        ld e,c
        call .put
        pop af
        push hl
        call scraddr
        ld a,(.col)
        or l
        ld e,a
        ld d,h
        pop hl
.put:   push bc
        push hl
.wide   EQU $+1
        ld bc,0
        ldir
        pop hl
        pop bc
        ret

; They do not stand still. In the dark the one who did not sing moves: the low one glides
; to where she is, the high one goes up and down over its plinth. Quiet, each goes home.
; A step is a cell and takes four frames, a quarter of the picture in each.
.roam:  ld a,(.phase)
        ld e,a
        and 3
        jp nz,.steps
        ld a,(beat)
        cp 60
        ret c
        ld hl,(wants)
        ld a,(lowc)
        cp LOWC
        jr z,$+6
        inc l                   ; quiet, and not at home: first
        dec l
        jr z,.low
        ld a,(highr)
        cp HIGHR
        jr z,$+6
        inc h
        dec h
        jr z,.high1
        ld a,(beat)
        cp 80
        ret nc
        inc l
        dec l
        jr z,.high1
        inc h
        dec h
        jr z,.low
        ld a,(who)
        rra
        jr c,.high1
.low:   inc l
        dec l
        ld a,LOWC
        jr z,.lows
        ld a,(hero+X)           ; not too near: five cells off, on its own side
        rrca
        rrca
        rrca
        and 31
        ld b,a
        ld a,(lowc)
        cp b
        ld a,b
        jr nc,$+4
        sub 11
        add a,5
        cp 30
        jr c,$+3
        xor a
        cp LOWC
        jr nc,$+4
        ld a,LOWC
        cp 21
        jr c,.lows
        ld a,21
.lows:  ld hl,lowc
        ld e,0
        jr .sets
.high1: inc h
        dec h
        ld a,HIGHR
        jr z,.highs
        ld a,(bars)
        rrca
        and 3
        ld hl,.rows
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
.highs: ld hl,highr
        ld e,4
.sets:  sub (hl)
        ret z
        ld (.goal),a            ; the sign says where to
        ld a,e
.steps: ld a,e
        and 3
        ld d,a
        inc a
        and 3
        ld c,a
        ld a,e
        and 4
        or c
        ld (.phase),a
        ld a,(.goal)
        ld c,a
        push de
        call renew
        pop de
        bit 2,e
        jr nz,.floats
        ld a,(lowc)
        bit 7,c
        jr z,$+3
        dec a
        push bc
        ld bc,5
        call .box
        pop bc
        ld a,d
        add a,a
        add a,d
        add a,a
        add a,a
        add a,96
        ld b,12
        push de
        call .glide
        pop de
        ld hl,lowc
.moved: ld a,d                  ; it stands there now
        cp 3
        ret nz
        inc (hl)
        bit 7,c
        jr z,$+4
        dec (hl)
        dec (hl)
        ld a,254
        ld (seen),a
        ret
; B lines from A of the low one, a cell over.
.glide: push af
        push bc
        call .line
        ld de,BG
        add hl,de
        push hl
        ld d,h
        bit 7,c
        ld bc,4
        jr nz,.left
        ld a,l
        add a,c
        ld e,a
        ld l,a
        dec l
        lddr
        jr .blank
.left:  ld e,l
        inc l
        ldir
.blank: xor a
        ld (de),a
        pop hl
        pop bc
        pop af
        push af
        push bc
        call .lay
        pop bc
        pop af
        inc a
        djnz .glide
        ret

.floats:
        push bc
        ld a,25
        ld bc,4
        call .box
        pop bc
        ld a,(highr)
        add a,a
        add a,a
        add a,a
        ld (.top),a
        ld b,a
        ld a,d
        add a,a
        add a,a
        add a,a
        sub d
        add a,a                 ; 14 a frame
        bit 7,c
        jr nz,.up8
        cpl                     ; down: the lowest line first
        add a,56+8
.up8:   sub 8
        add a,b
        ld b,14
        push de
.each:  push af
        push bc
        bit 7,c
        ld b,8
        jr nz,$+4
        ld b,-8
        ld c,a
        add a,b
        ld b,a
.top    EQU $+1
        sub 0
        cp 48
        ld hl,.empty
        jr nc,.nothing
        ld a,b
        call .line
        ld de,BG
        add hl,de
.nothing:
        ld a,c
        call .lay
        pop bc
        pop af
        inc a
        bit 7,c
        jr nz,$+4
        dec a
        dec a
        djnz .each
        pop de
        ld hl,highr
        jp .moved
.goal:  db 0
.phase: db 0
.rows:  db 8,6,7,6              ; no higher than a flame from a jump

; They bow, one a beat of the signal: the head goes down four lines.
.bow:   ld hl,steps
        ld a,(hl)
        cp 12
        ret nc
        ld c,a
        rrca
        rrca
        and 3
        ld e,a                  ; whose turn
        add a,a
        ld d,a
        add a,a
        add a,a
        add a,a
        add a,d                 ; 18 beats each
        ld d,a
        ld a,(beat)
        cp d
        ret c
        inc (hl)
        ld a,c
        and 3
        ld hl,sfxland
        push de
        call z,sound
        pop de
        ld a,c
.nod:   and 3                   ; one line of it
        push af
        ld d,0
        ld hl,.heads
        add hl,de
        add hl,de
        ld a,(hl)
        inc hl
        ld d,(hl)
        ld bc,4
        call .box
        pop af
        add a,d
        ld d,a
        ld e,1
        add a,24
        ld b,25
        call .slide
        jp renew
.heads: db 3,96,25,64,14,24

; It is over: the room as they left it.
.after: ld hl,0
        ld (wants),hl
        ld (wants+1),hl
.down:  call .sink
        ld a,(steps)
        cp .last-.pace
        jr nz,.down

.up:    call .air
        ld a,(breath)
        cp 2
        jr nc,.up
        xor a
.nods:  push af
        ld c,a
        rrca
        rrca
        and 3
        ld e,a
        ld a,c
        call .nod
        pop af
        inc a
        cp 12
        jr nz,.nods
        xor a
        ld (lair),a
        ld (seen),a
        call .paint
        jp zone

; What is lit, in (seen): colour all of them.
.paint: ld a,(fell)             ; the bell, and the third over it
        or a
        jr z,.bell
        cp 72
        ret c                   ; not while it falls
        ld hl,ABASE+11*32+BELLX
        ld bc,7<<8|BELLW
        ld a,$01
        call .tint
        ld hl,ABASE+8*32+14
        ld bc,1<<8|4
        call .tint
        ld hl,ABASE+2*32+14
        ld a,(wants+2)
        ld d,a
        ld e,8
        call .one
        jr .pair
.bell:  ld hl,ABASE+2*32+BELLX
        ld bc,7<<8|BELLW
        ld a,(seen)
        bit 2,a
        ld a,$45
        jr nz,$+4
        ld a,$01
        call .tint
.pair:  ld a,(lowc)
        ld l,a
        ld h,high (ABASE+12*32)
        set 7,l
        ASSERT low (ABASE+12*32) = $80
        ld a,(wants)
        ld d,a
        ld e,1
        call .one
        ld a,(highr)
        rrca
        rrca
        rrca
        ld h,a
        and $E0
        add a,25
        ld l,a
        ld a,h
        and 3
        add a,high ABASE
        ld h,a
        ld a,(wants+1)
        ld d,a
        ld e,2
; One at HL: D lights wanted, two rows each, and the rest gone dim. E its bit.
.one:   ld a,(seen)
        and e
        ld e,$05
        jr z,.hue
        ld e,$45
        ld a,(seen)
        rla
        jr nc,.hue
        ld e,$47                ; white for a moment when hit
.hue:   push hl
        ld a,d
        add a,a
        jr z,.gone
        ld b,a
        ld c,4
        ld a,e
        call .tint
.gone:  ld a,d
        add a,a
        neg
        add a,6
        ld bc,$0004
        ld b,a
        or a
        ld a,$01
        call nz,.tint
        pop hl
        bit 6,e
        ret z
        ld a,l
        rla                     ; the low one has a deep hood
        ld bc,33
        jr nc,$+4
        ld c,65
        ld a,(seen)
        add a,a                 ; its mouth: dark, and then gold and white
        ld e,a
        bit 6,a
        ret z
        add hl,bc
        ld bc,2<<8|2
        ld a,$46
        rl e
        jr nc,$+4
        ld a,$47
; Colour A for B rows of C cells from HL, in the room and on the screen. HL goes on.
.tint:  push de
        ld e,a
.row:   push bc
        push hl
        ld b,c
.in:    ld (hl),e
        ld a,h
        add a,$58-high ABASE
        ld d,h
        ld h,a
        ld (hl),e
        ld h,d
        inc hl
        djnz .in
        pop hl
        ld bc,32
        add hl,bc
        pop bc
        djnz .row
        ld a,e
        pop de
        ret

; What C sings, E B C from the lowest. Two at once take turns, faster than the eye.
.sing:  ld a,c
        and 15
        ret z
        ld hl,(sfx)             ; something louder
        ld a,h
        or a
        jr z,.free
        ld de,-note
        add hl,de
        ld a,h
        or a
        ret nz
.free:  bit 3,c                 ; the third has all three
        jr z,.chord
        ld a,(beat)
        ld c,1
        cp 18
        jr c,.chord
        inc c
        cp 36
        jr c,.chord
        ld c,4
.chord: ld a,(clock)
        and 2
        jr nz,.first
        bit 2,c
        jr z,.first
        ld c,4
.first: ld hl,.notes
        ld a,c
        rra
        jr c,.tone
        inc hl
        inc hl
        rra
        jr c,.tone
        inc hl
        inc hl
.tone:  ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,note
        di
        ld b,2
.two2:  ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ld (hl),255
        inc hl
        djnz .two2
        ld (hl),b
        inc hl
        ld (hl),b
        ld hl,note
        ld (sfx),hl
        ld (sfxnow),hl
        ei
        ret
.notes: dw 336|13<<12,224|13<<12,212|13<<12
