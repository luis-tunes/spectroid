; What runs every frame but draws nothing and pages nothing. It lives in a bank
; that the screen does not slow down. Go there with swift.

each:   call shimmer
        call player
        jp creatures

; Short, short, long, dark: every fourth bar light falls through the scenery,
; a row a frame, down to the ground. Only the screen changes: ABASE says what to
; go back to.
signal: ld a,(bars)
        ld hl,bar
        cp (hl)
        jr z,.fall
        ld (hl),a
        and 3
        jr nz,.fall
        ld (fall),a
.fall:  ld a,(dash)             ; it waits for a dash
        or a
        ret nz
        ld a,(fall)
        cp 72
        ret nc
        ld c,a
        inc a
        ld (fall),a
        ld hl,.edges
        ld b,6
.edge:  ld a,c
        sub (hl)
        inc hl
        cp 18                   ; so no two of a kind fall at once
        call c,.row
        djnz .edge
        ret
.edges: db 0,6,18,24,36,54      ; on, off
.row:   push bc
        push hl
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,ABASE
        add hl,de
        inc l                   ; the walls stay dark
        inc l
        ld e,l
        ld a,h
        sub high ABASE-$58
        ld d,a
        ld a,(sham)
        or a
        call nz,.wall
        ld ixl,7
        bit 0,b
        jr nz,.off
        ld a,h
        add a,high CELL-high ABASE
        ld b,a
        ld c,l
.on:    REPT 4
        ld a,(hl)
        dec a                   ; only blue and red, and never bright
        cp 2
        jr nc,1F
        ld a,(bc)
        or a                    ; rock keeps its colour
        jr nz,1F
        ld a,(de)
        cp (hl)                 ; someone stands there
        jr nz,1F
        rra                     ; blue to cyan, red to magenta
        ld a,5
        jr c,$+4
        ld a,3
        ld (de),a
1       inc c
        inc l
        inc e
        ENDR
        dec ixl
        jr nz,.on
        jr .end
.off:   REPT 4
        ld a,(de)
        cp (hl)
        jr z,1F
        xor (hl)
        and $FA                 ; bright: someone stands there
        jr nz,1F
        ld a,(hl)
        ld (de),a
1       inc l
        inc e
        ENDR
        dec ixl
        jr nz,.off
.end:   pop hl
        pop bc
        ret

; The light goes through false rock as well: that is what gives it away. A = its side.
.wall:  push hl
        push de
        ld c,a
        ld a,l
        and $E0
        or c
        ld l,a
        ld e,a
        ld c,h
        inc h
        inc h
        inc h
        ASSERT CELL-ABASE = 3*256
        ld a,(hl)
        ld h,c
        dec a                   ; true rock over it and under
        jr z,.true
        call .half
        dec l
        dec e
        call .half
.true:  pop de
        pop hl
        ret
.half:  ld a,(de)
        bit 0,b
        jr nz,.back
        cp (hl)                 ; someone stands there
        ret nz
        ld a,7
        ld (de),a
        ret
.back:  cp 7
        ret nz
        ld a,(hl)
        ld (de),a
        ret

; Barriers and items flicker.
shimmer:
        ld a,(clock)
        and 3
        ret nz
        ld a,(clock)
        rrca
        rrca
        and 3
        ld e,a
        ld d,0
        ld hl,.tints
        add hl,de
        ld c,(hl)
        ld a,(sham)             ; the glass behind false rock does not
        or a
        jr nz,.item
        ld hl,ABASE+13*32
        ld a,(CELL+13*32)       ; to the west
        cp BARRIER
        call z,.post
        ld hl,ABASE+13*32+30
        ld a,(CELL+13*32+30)    ; to the east
        cp BARRIER
        call z,.post
.item:  ld a,(clock)
        and 4
        ld a,$46
        jr z,$+4
        ld a,$47
        ld (item+INK),a
        ret
.post:  ld b,5
.row:   ld (hl),c
        inc hl
        ld (hl),c
        push hl
        ld de,$5800-ABASE
        add hl,de
        ld (hl),c
        dec hl
        ld (hl),c
        pop hl
        ld de,31
        add hl,de
        djnz .row
        ret
.tints: db $43,$47,$43,$03

player: ld ix,hero
        ld b,varsdown-safe      ; what counts down
        ld hl,safe
.tick:  ld a,(hl)
        or a
        jr z,$+3
        dec (hl)
        inc hl
        djnz .tick
        ld a,(press)            ; a jump is remembered for six frames
        ld c,a
        bit 2,c
        jr z,$+7
        ld a,6
        ld (want),a
        ld hl,lead              ; of two ways held, the last
        ld a,c
        and 3
        jr z,$+3
        ld (hl),a
        ld a,(dash)
        or a
        jp nz,dashing
        ld a,(stun)             ; thrown: no say for a moment
        or a
        jp nz,.move
        bit 5,c
        jr z,.walk
        ld a,(powers)
        and 2
        jr z,.walk
        ld a,(cool)
        or a
        jr nz,.walk
        ld a,10
        ld (dash),a
        ld a,30
        ld (cool),a
        ld hl,sfxdash
        call sound
        jp dashing
.walk:  ld a,(pad)
        and 3
        jr z,.free
        cp 3
        jr nz,$+3
        ld a,(hl)
        rra
        ld e,1
        jr nc,$+4
        ld e,-1
        ld a,e
        ld (face),a
        ld a,(pace)             ; B = speed along the way held
        call turn
        ld b,a
        ld a,(air)
        or a
        ld c,STEER
        ld a,b
        jr nz,.air
        ld c,RUN
        rla                     ; on the ground a turn is at once
        jr c,.kick
        ld a,b
.air:   or a
        jr z,.kick
        add a,c
        jp m,.run
        cp FAST
        jr c,.run
        ld a,FAST
        jr .run
.kick:  ld a,KICK
        call turn
        ld (part),a
        ld a,KICK
.run:   call turn
        jr .set
.free:  ld a,(air)
        or a
        ld c,STOP
        jr z,$+4
        ld c,DRIFT
        ld a,(pace)
        ld e,a
        call turn               ; its size
        sub c
        jr z,.halt
        jr c,.halt
        call turn
        jr .set
.halt:  xor a
        ld (part),a
        ld (stride),a
.set:   ld (pace),a
.move:  ld a,(pace)             ; a step of two pixels when 64 have gathered
        ld hl,part
        add a,(hl)
        ld e,a
        ld d,2
        rla
        jr nc,$+4
        ld d,-2
        ld a,e
        call turn
        cp 64
        jr c,.less
        sub 64
        call turn
        ld (hl),a
        call step
        jr nz,.wall
        ld hl,stride
        inc (hl)
        ld a,(hl)
        cp 24
        jr c,.jump
        ld (hl),1               ; 0 is standing
        jr .jump
.less:  ld (hl),e
        jr .jump
.wall:  ld a,(air)              ; missed a ledge by three pixels: climb it
        or a
        jr z,.stop
        ld a,(hero+VY+1)
        rla
        jr c,.stop
        ld e,(ix+Y)
        ld a,e
        add a,27
        and $F8
        sub 28
        ld c,a
        ld a,e
        sub c
        cp 4
        jr nc,.stop
        ld (ix+Y),c
        call step
        jr nz,.back
        call step
        ld (ix+4),0
        jr .jump
.back:  ld (ix+Y),e
.stop:  xor a
        ld (pace),a
        ld (part),a
        ld (stride),a
.jump:  ld a,(stun)
        or a
        jr nz,.fly
        ld a,(want)
        or a
        jr z,.fly
        ld b,a
        ld a,(air)
        or a
        jr z,.leap
        dec a
        jr nz,.fly
        ld a,(edge)             ; just walked off: still good
        or a
        jr nz,.leap
        ld a,(powers)           ; wings: once more in the air
        rra
        jr nc,.fly
        dec b
        jr z,.flap
        ld a,(hero+VY+1)        ; but wait for ground this near
        or a
        jp m,.flap
        ld c,a
        add a,a
        add a,c
        add a,28
        add a,(ix+Y)
        ld c,a
        call floor.under
        jr nz,.fly
.flap:  ld a,2
        ld (air),a
        call puff
        jr .up
.leap:  ld a,1
        ld (air),a
.up:    ld hl,LEAP
        ld (hero+VY),hl
        ld hl,0
        ld (want),hl            ; and edge
        ld a,3
        ld (squat),a
        ld hl,sfxjump
        call sound
.fly:   ld a,(air)
        or a
        jr nz,.airborne
        call floor              ; walked off?
        jp nz,.pose
        ld a,1
        ld (air),a
        ld a,6
        ld (edge),a
        ld hl,0
        ld (hero+VY),hl
.airborne:
        ld de,FALL
        ld hl,(hero+VY)
        bit 7,h
        jr z,.fall
        ld de,GRAV*3            ; let go to fall sooner
        ld a,(pad)
        bit 2,a
        jr z,.fall
        ld de,GRAV
        ld a,h                  ; hang a little at the top
        inc a
        jr nz,.fall
        bit 7,l
        jr z,.fall
        ld de,GRAV/2
.fall:  add hl,de
        ld a,h
        cp 6
        jr nz,$+5
        ld hl,$05FF
        ld a,(powers)           ; jump held in the air: the sail
        and 16
        jr z,.fell
        ld a,(pad)
        bit 2,a
        call nz,sail
.fell:  ld (hero+VY),hl
        ex de,hl
        ld hl,(hero+4)
        ld a,h
        ld (wasy),a
        add hl,de
        bit 7,d
        jr z,.descend
        ld a,h                  ; rising: mind the ceiling
        cp 200
        jr c,$+5
        ld hl,0
        ld (hero+4),hl
        ld a,h
        add a,2
        ld c,a
        ld a,(ix+X)
        add a,8
        ld b,a
        ld e,0                  ; 1 left corner, 2 right, 3 both
        call hard
        jr z,$+3
        inc e
        ld a,b
        add a,7
        ld b,a
        call hard
        jr z,$+4
        set 1,e
        ld a,e
        or a
        jr z,.pose
        ld a,(wasy)
        ld h,a
        ld l,0
        ld (hero+4),hl
        ld a,b                  ; one corner by a little: slip round it
        sub 3
        ld d,2
        dec e
        jr z,.slip
        dec a
        ld d,-2
        dec e
        jr nz,.bump
.slip:  ld b,a
        call hard
        jr nz,.bump
        call step
        jr z,.pose
.bump:  ld hl,0
        ld (hero+VY),hl
        ld a,(ix+X)             ; a hatch opens to a head from below
        add a,12
        ld b,a
        ld a,(ix+Y)
        sub 3
        ld c,a
        call cellat
        cp HATCH
        call z,gate
        jr .pose
.descend:
        ld (hero+4),hl
        call floor
        jr z,.pose
        ld a,(ix+Y)             ; stand on the top of the cell
        add a,28
        and $F8
        sub 28
        ld h,a
        ld l,0
        ld (hero+4),hl
        ld a,(hero+VY+1)        ; the faster, the deeper the knees
        ld (squat),a
        cp 4
        jr c,.soft
        ld a,(want)             ; from high up it is heard, and raises dust
        or a
        ld hl,sfxland
        call z,sound
        call puff
.soft:  xor a
        ld (air),a
        ld h,a
        ld l,a
        ld (hero+VY),hl
.pose:  ld a,(press)
        and $88
        ld hl,pad
        bit 4,(hl)              ; the ember gathers
        jr z,$+3
        inc a
        ld hl,shot2+ALIVE       ; or waits to be let go
        bit 2,(hl)
        jr z,$+3
        inc a
        or a
        ld hl,trigger
        call nz,light

; Her picture, from what she does.
show:   ld b,$47
        ld a,(dark)             ; her lamp is out
        or a
        jr z,$+4
        ld b,$41
        ld a,(safe)             ; hurt puts the light out for a while
        or a
        jr z,.ink
        ld b,$07
        cp 48
        jr c,.ink
        ld b,$42
.ink:   ld (ix+INK),b
        cp 48
        ld a,S_HURT
        jp nc,.show
        ld a,(gun)              ; a shot is felt
        cp 12
        jr nz,.still
        ld hl,squat
        ld a,(hl)
        cp 2
        jr nc,.still
        ld (hl),2
.still: ld a,(aim)              ; the lamp up or down, unless running
        or a
        jr z,.ahead
        ld a,(air)
        or a
        jr nz,.point
        ld a,(stride)
        or a
        jr nz,.ahead
.point: call aimed
        dec a
        ld c,a
        ld a,S_AIMX
        jp z,.show
        dec c
        ld a,S_AIMU
        jp z,.show
        ld a,S_AIMD
        jp .show
.ahead: ld a,(air)
        or a
        jr z,.floor
        ld a,(gun)
        or a
        ld a,S_SHOT
        jp nz,.show
        ld a,(powers)           ; the sail, open for as long as jump is held
        and 16
        jr z,.bare
        ld a,(pad)
        and 4
        jr z,.bare
        ld a,(ix+X)
        add a,12
        ld b,a
        ld a,(ix+Y)
        add a,27
        ld c,a
        call cellat
        cp HOT
        jr z,.sail
        bit 7,(ix+VY+1)
        jr nz,.bare
.sail:  ld a,(clock)            ; her legs swing below it
        and 16
        jr z,$+7
        ld a,1
        ld (squat),a
        ld a,S_SAIL
        jp .show
.bare:  ld a,(ix+VY+1)
        rla
        ld a,S_JUMP
        jp c,.show
        ld a,S_FALL
        jp .show
.floor: ld a,(stride)
        or a
        jr z,.idle
        srl a
        srl a
        add a,a
        add a,S_RUN0
        jr .show
.idle:  ld a,(gun)
        or a
        ld a,S_SHOT
        jr nz,.show
        ld a,(fanfare)          ; something was found, or lit: hold up the lamp
        cp 90
        ld a,S_AIMU
        jr nc,.show
        ld a,(bars)             ; the eyes know the signal: short, short, long
        rra
        ld a,S_IDLE
        jr nc,.show
        ld a,(beat)
        cp 36
        jr nc,.long
        cp 18
        jr c,$+4
        sub 18
        cp 7
        jr .eyes
.long:  cp 54
.eyes:  ld a,S_IDLE2
        jr c,.show
        ld a,S_IDLE
.show:  ld c,a
        ld a,(face)
        rla
        jr nc,$+3
        inc c
        ld (ix+SPR),c
        ret

; Six pixels a frame, through barriers, untouchable.
dashing:
        ld a,(face)             ; come out of it running
        rrca
        rrca
        and $C0
        ld (pace),a
        ld hl,0
        ld (hero+VY),hl
        ld a,(safe)
        cp 4
        jr nc,$+7
        ld a,4
        ld (safe),a
        ld iy,ghost0            ; the images left behind
        ld a,(clock)
        rra
        jr c,$+6
        ld iy,ghost1
        ld (iy+ALIVE),10
        ld (iy+TIME),6
        ld (iy+INK),$45
        ld a,(ix+X)
        ld (iy+X),a
        ld a,(ix+Y)
        ld (iy+Y),a
        ld a,(face)
        rla
        ld c,S_DASH
        jr nc,$+3
        inc c
        ld (iy+SPR),c
        ld b,3
.on:    push bc
        ld a,(face)
        add a,a
        ld d,a
        call step
        pop bc
        jr nz,.hit
        djnz .on
        jr .pose
.hit:   xor a                   ; stopped by rock, even inside a barrier
        ld (dash),a
.pose:  ld a,1
        ld (air),a
        ld a,(face)
        rla
        ld a,S_DASH
        jr nc,$+3
        inc a
        ld (ix+SPR),a
        ld a,(dash)             ; never stop inside a barrier
        cp 1
        ret nz
        ld a,(ix+X)
        add a,8
        ld b,a
        ld a,(ix+Y)
        add a,14
        ld c,a
        call cellat
        cp WALL
        jr z,.more
        ld a,b
        add a,8
        ld b,a
        call cellat
        cp WALL
        ret nz
.more:  ld a,3
        ld (dash),a
        ret

; HL = how she falls under the sail, from how she would fall. Feet in hot air rise.
sail:   ld a,(want)             ; a jump asked for just above the ground: stay shut
        or a
        jr z,.open
        bit 7,h
        jr nz,.open
        ld b,a                  ; E = how far she falls while it is remembered
        xor a
.far:   add a,h
        djnz .far
        ld e,a
        push hl
        ld d,8                  ; a cell further each time
.look:  ld a,(ix+Y)
        add a,28
        add a,d
        ld c,a
        call floor.under
        jr nz,.shut
        ld a,d
        cp e
        jr nc,.none
        add a,8
        ld d,a
        jr .look
.shut:  pop hl
        ret
.none:  pop hl
.open:  ex de,hl
        ld a,(ix+X)
        add a,12
        ld b,a
        ld a,(ix+Y)
        add a,27
        ld c,a
        call cellat
        ex de,hl
        cp HOT
        jr nz,.glide
        ld a,(cold)
        or a
        jr z,.hot
.glide:
        ld a,h
        dec a                   ; under GLIDE already?
        ret m
        ld de,-FALL-$80
        add hl,de
        ld a,h
        dec a
        ret p
        ld hl,GLIDE
        ret
.hot:   ld de,-$C0
        add hl,de
        bit 7,h
        ret z
        ld a,h                  ; at the top, unless she comes fast, she hovers
        inc a
        jr nz,.fast
        ld a,c
        sub 8
        ld c,a
        ex de,hl
        call cellat
        ex de,hl
        cp HOT
        ret z
        ld a,l
        cp low -HOVER
        ret nc
        ld l,low -HOVER
        ret
.fast:  ld a,h
        cp high LIFT
        ret nc
        ld hl,LIFT
        ret

; A with the sign turned if E is negative.
turn:   bit 7,e
        ret z
        neg
        ret
