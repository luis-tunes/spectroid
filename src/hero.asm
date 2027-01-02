; The hero: keys, steps, jumps, the sail, the gleam, and her picture.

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
        jr z,.keys
        ld a,(aim)              ; down held, and jump: the gleam
        cp 2
        jr nz,.keys
        ld a,(powers)
        and 2
        jr z,.keys
        call aboard
        jr z,.keys
        res 2,c
        set 5,c
.keys:  bit 2,c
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
.walk:  ld a,(aim)              ; she stops to point up, but not in the air
        rra
        jr nc,.ways
        ld a,(air)
        or a
        jr z,.free
.ways:  ld a,(pad)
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
        ld a,(air)
        or a
        jr nz,.jump
        call theme              ; one foot in two is heard, on iron in THE PRESS
        and 15
        cp 6
        ld hl,sfxclink
        jr z,$+5
        ld hl,sfxtread
        call sound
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
        add a,TALL-1
        and $F8
        sub TALL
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
        add a,TALL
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
        add a,TALL
        and $F8
        sub TALL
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
        ld b,a
        ld a,(pad)              ; the ember gathers
        and 8
        or b
        ld hl,charge            ; or waits to be let go
        or (hl)
        ld hl,trigger
        call nz,light

; What she has just been through, told from what she is now: a turn, a stop after a run,
; a long fall. Only her picture minds it, so no key waits for it.
show:   ld a,(face)
        ld hl,faced
        ld b,(hl)
        ld (hl),a
        ld c,a
        ld a,(air)
        or a
        jr nz,.aloft
        ld hl,drop
        ld a,(hl)
        ld (hl),0
        cp 3                    ; 48 pixels to get there, and 18 more
        jr c,$+7
        ld a,8
        ld (knelt),a
        ld hl,ran
        ld a,c
        cp b
        jr z,.same
        ld a,3
        ld (turned),a
        jr .stood
.same:
        ld a,(pace)
        ld e,a
        call turn
        cp FAST
        jr nz,.slow
        ld a,(hl)
        cp 12
        jr z,.told
        inc (hl)
        jr .told
.slow:  or a
        jr z,.stood
        ld a,(pad)
        and 3
        jr nz,.told
        ld a,(hl)
        cp 12
        jr nz,.stood
        ld a,4                  ; as long as it takes her to stop
        ld (brake),a
.stood: ld (hl),0
        jr .told
.aloft: ld hl,(hero+VY)
        ld de,-$05FF
        add hl,de
        ld a,h
        or l
        ld hl,drop
        jr z,.fast
        ld (hl),-1
.fast:  inc (hl)
.told:

; Her picture, from what she does.
        ld a,(rise)
        or a
        call nz,rouse
        ret nz
        ld b,$47
        ld a,(dark)             ; her lamp is out
        or a
        jr z,$+4
        ld b,$41
        ld a,(safe)             ; hurt: thrown, and then she blinks
        cp 40
        jr c,.ink
        ld b,$42
.ink:   ld (ix+INK),b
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
.still: call aimed              ; the lamp up
        ld a,S_AIMU
        jp nz,.show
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
        add a,TALL-1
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
        ld a,(ix+SPR)           ; it was shut until now, and it is no blink
        inc a
        jr z,.open
        sub S_SAIL+1
        cp 2
        ld hl,sfxsail
        call nc,sound
.open:  ld a,S_SAIL
        jp .show
.bare:  ld a,(ix+VY+1)
        rla
        ld a,S_JUMP
        jp c,.show
        ld a,S_FALL
        jp .show
.floor: ld a,(gun)
        or a
        jr nz,.going
        ld a,(pad)
        ld b,a
        ld hl,knelt
        ld a,(hl)
        or a
        jr z,.up
        ld a,(press)            ; any key has her up
        or b
        ld a,S_KNEEL
        jp z,.show
        ld (hl),0
.up:    ld a,(turned)
        or a
        ld a,S_TURN
        jp nz,.show
        ld a,(brake)
        or a
        jr z,.going
        ld a,b
        and 3
        ld a,S_SKID
        jp z,.show
.going: ld a,(stride)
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
        ld a,(safe)
        cp 40
        jr nc,.seen
        and 2
        jr z,.seen
        ld c,255
.seen:  ld (ix+SPR),c
        ret

; Back at the lamp: it burns, her own lights from it, and she gets up. A key and she is
; up at once. A = frames left. Zero flag if it is over.
rouse:  ld b,a
        ld hl,pad
        ld a,(press)
        or (hl)
        jr nz,.up
        ld a,(hero+VY+1)        ; nor does she fall lying down
        cp 2
        jr nc,.up
        ld a,b
        cp 36
        ld hl,sfxlight
        call z,sound
        ld a,b
        cp 37
        ld (ix+INK),$47
        jr c,$+6
        ld (ix+INK),$41
        cp 21
        ld c,S_FALLEN
        jr nc,.way
        cp 9
        ld c,S_SUNK
        jr nc,.way
        ld c,S_KNEEL
.way:   ld a,(face)
        rla
        jr nc,$+3
        inc c
        ld (ix+SPR),c
        or 1
        ret
.up:    xor a
        ld (rise),a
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
        add a,TALL/2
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
        add a,TALL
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
        add a,TALL-1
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
