; The First: the oldest light, small, in the dark. Seven rays are its crown, and the arm with
; which it throws them; seven lanterns in the room have been dead since it drank them. A ray
; that meets one of these stays there, and that is all that it can lose.
; doing is the state, as in choir.asm, and so are time, west and tired.
ASLEEP  EQU 0                   ; stone
WAKES   EQU 1                   ; the crown, a ray at a time
HANGS   EQU 2                   ; in the air, to and fro
REACHES EQU 3                   ; a hand goes to the crown
POINTS  EQU 4                   ; dots, to where she was
THROWS  EQU 5
SINKS   EQU 6                   ; its arms hang
ACHES   EQU 7
FLARES  EQU 8                   ; another way from here
TUMBLES   EQU 9                   ; to the floor
LOWERS  EQU 10                  ; the last ray, like a lance
CHARGES EQU 11
SEEKS   EQU 12                  ; she put out her lamp: it lifts what light it has
GOES    EQU 13                  ; and that goes too
DIES    EQU 14
rays    EQU bosshp
adrift  EQU strip               ; the way it goes: 1 or -1
wounded EQU strip+2             ; a ray was lost just now
px      EQU strip+6             ; the point that runs, in 256ths, and its step
py      EQU strip+8
sx      EQU strip+10
sy      EQU strip+12
beads   EQU strip+14
meets   EQU strip+15            ; the lantern there, or 255
litup   EQU gulp                ; the lanterns, a bit each
again1  EQU level               ; throws left before it rests
LAST    EQU 6                   ; the lantern over the middle
NLAMPS  EQU 7
MIDDLE  EQU 112
STANDS    EQU 144-28

first:  ld ix,foe0
        ld hl,sight
        ld a,(hl)
        or a
        call nz,.comes
        ld hl,tired
        ld a,(hl)
        or a
        jr z,$+3
        dec (hl)
        call .felt
        ld hl,time
        inc (hl)
        ld a,(doing)
        add a,a
        ld hl,.does
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,(time)
        call .go
        jp .crown
.go:    jp (hl)
.does:  dw .asleep,.wakes,.hangs,.reaches,.points,.throws,.sinks,.aches,.flares
        dw .drops,.lowers,.charges,.seeks,.goes,.ends

.comes: ld (hl),0
        ld hl,perch             ; to the end of strip
        ld de,perch+1
        ld bc,strip+15-perch
        ld (hl),0
        ldir
        ld a,32
        ld (alone.tall),a
        ld (alone.tall2),a
        ld (ix+ALIVE),FIRST
        ld (ix+X),MIDDLE
        call .kneels
        ld (ix+INK),$01
        ld (ix+LIFE),200
        ld a,1
        ld (adrift),a
        xor a
        ld (rays),a
        ld a,M_FIRST
        call marked
        push af
        ld a,0
        jr z,$+4
        ld a,127                ; it is over, and they burn
        ld (litup),a
        ld b,NLAMPS
.all:   push bc
        ld a,b
        dec a
        call .lantern
        pop bc
        djnz .all
        pop af
        ret z
        xor a
        ld (lair),a
        ld (foe1+ALIVE),a
        pop hl
        jp zone

; Lantern A, as litup has it.
.lantern:
        ld c,a
        call .which
        and (hl)
        ld b,$41
        jr z,$+4
        ld b,$46
        ld a,c
        push bc
        call .place
        ld a,c                  ; its box, and its lines
        rrca
        rrca
        rrca
        and 31
        ld c,a
        ld a,b
        push af
        ld a,c
        ld bc,1
        call choir.box
        pop af
        pop bc
        push bc
        push af
        ld hl,.glass
        ld b,16
.pane:  push bc
        push af
        call choir.lay
        pop af
        inc a
        inc hl
        pop bc
        djnz .pane
        pop af
        pop bc
        ld l,a                  ; its cell
        ld h,0
        add hl,hl
        add hl,hl
        ld a,(choir.col)
        ld e,a
        ld d,high ABASE
        add hl,de
        ld a,b
        ld bc,2<<8|1
        jp choir.tint
.glass: db $10,$10,$38,$44,$44,$FE,$82,$92,$BA,$BA,$92,$82,$FE,$7C,$38,$7C
; The bit of lantern A, and HL = litup.
.which: ld b,a
        inc b
        ld a,128
.turn:  rlca
        djnz .turn
        ld hl,litup
        ret
; C, B = where lantern A is, across and down.
.place: add a,a
        ld hl,.lamps
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld c,(hl)
        inc hl
        ld b,(hl)
        ret
.lamps: db 9*8,16*8, 22*8,16*8, 2*8,12*8, 29*8,12*8, 10*8,8*8, 21*8,8*8, 15*8,2*8

; Stone, until she is near, or has been here a while, or strikes it.
.asleep:
        cp 200
        jr z,.stirs
        ld a,(tired)            ; struck
        or a
        jr nz,.stirs
        call choir.her
        cp 44
        ret nc
.stirs: ld a,WAKES
        ld hl,sfxcrumble
        call sound
        jp choir.now

; A ray every eight frames; then it opens its eyes.
.wakes: cp 64
        jr nc,.rises
        and 7
        ret nz
        ld hl,rays
        ld a,(hl)
        cp 7
        ret nc
        inc (hl)
        ld (ix+INK),$41
        ld hl,sfxland
        jp sound
.rises: jr nz,.stares
        ld (ix+Y),STANDS
        ld (ix+SPR),S_ANC6
        ld (ix+INK),$47
        ld hl,sfxwake
        call sound
        ld a,B_FIRST
        ld hl,T_FIRST
        jp play
.stares:
        cp 100
        ret c
.again: xor a
        ld (wounded),a
        ld a,HANGS
        jp choir.now

; To and fro on an arc, low in the middle, and lower once it has four rays.
.hangs: ld (ix+INK),$45
        call .faces
        rra
        rra
        rra
        rra
        and 1
        call .pose
        ld a,(adrift)
        add a,(ix+X)
        ld (ix+X),a
        ld c,1
        cp 41
        jr c,.turns
        cp 184
        jr c,.arc
        ld c,-1
.turns: ld a,c
        ld (adrift),a
.arc:   ld a,(ix+X)
        sub MIDDLE
        jr nc,$+4
        neg
        ld c,a                  ; the square of it, over 128
        ld b,8
        ld hl,0
        ld d,h
        ld e,c
.sq:    add hl,hl
        rlc c
        jr nc,$+3
        add hl,de
        djnz .sq
        add hl,hl
        ld b,64
        ld a,(rays)
        cp 5
        jr nc,$+4
        ld b,76
        ld a,b
        sub h
        res 0,a
        ld c,(ix+Y)
        res 0,c
        bit 0,(ix+X)            ; when it is drawn elsewhere anyway: every other frame
        jr nz,.there
        cp c                    ; two lines at most
        jr z,.there
        jr nc,.below
        dec c
        dec c
        jr .by2
.below: inc c
        inc c
.by2:   ld (ix+Y),c
.there: ld a,(ix+X)
        and 7
        jp nz,choir.hurts
        ld a,(rays)
        cp 5
        ld a,56
        jr nc,$+4
        ld a,36
        ld hl,time
        cp (hl)
        jp nc,choir.hurts
        ld a,(dark)             ; at what it has not seen it does not throw
        or a
        jp nz,choir.hurts
        ld a,(rays)
        cp 5
        ld a,0
        jr nc,$+3
        inc a
        ld (again1),a
        ld a,REACHES
        call choir.now
        jp choir.hurts

; A hand to the crown. What it will throw is in it.
.reaches:
        ld (ix+SPR),S_ANC0
        call .faces
        ld a,(west)
        add a,S_ANC0
        ld (ix+SPR),a
        ld a,(time)
        dec a
        ld hl,sfxwarn2
        call z,sound
        ld a,(time)
        cp 18
        jp c,choir.hurts
        call .aims
        ld a,POINTS
        call choir.now
        ld hl,sfxdots
        call sound
        jp choir.hurts

; The line, from its eyes through where she was last seen, and on: HL DE its step.
.aims:  call .from
        ld a,(aimx)
        add a,12
        sub b
        ld d,a                  ; D how far across, and the sign in the carry
        push af
        jr nc,$+5
        neg
        ld d,a
        ld a,(aimy)
        add a,TALL/2
        sub c
        ld e,a
        push af
        jr nc,$+5
        neg
        ld e,a
        ld a,d                  ; five along the longer
        cp e
        jr c,.steep
        ld c,d
        ld a,e
        call .part
        ex de,hl
        ld hl,$0500
        jr .signs
.steep: ld c,e
        ld a,d
        call .part
        ld de,$0500
.signs: pop af
        jr nc,.down
        xor a
        sub e
        ld e,a
        sbc a,a
        sub d
        ld d,a
.down:  pop af
        jr nc,.right
        xor a
        sub l
        ld l,a
        sbc a,a
        sub h
        ld h,a
.right: ld (sx),hl
        ld (sy),de
        xor a
        ld (beads),a
; The point back to where it starts, with BC.
.start: call .from
        ld h,b
        ld l,0
        ld (px),hl
        ld h,c
        ld (py),hl
        ret
.from:  ld a,(ix+X)
        add a,12
        ld b,a
        ld a,(ix+Y)
        add a,10
        ld c,a
        ret
; HL = 5*256*A/C, A not more than C.
.part:  ld hl,0
        inc c
        dec c
        ret z
        ld b,8
.bit:   add hl,hl
        add a,a
        jr c,.takes
        cp c
        jr c,.less
.takes: sub c
        inc l
.less:  djnz .bit
        ld b,h
        ld c,l
        add hl,hl
        add hl,hl
        add hl,bc
        ret

; The next point: B, C. Carry if it is the last: rock, or a dead lantern, which is then in meets.
.point: ld hl,(px)
        ld de,(sx)
        add hl,de
        ld (px),hl
        ld b,h
        ld hl,(py)
        ld de,(sy)
        add hl,de
        ld (py),hl
        ld c,h
        ld a,255
        ld (meets),a
        ld a,c
        cp 16
        ret c
        ld a,b                  ; nor out of the door
        sub 8
        cp 240
        ccf
        ret c
        push bc
        ld e,0
.near:  ld a,e
        push de
        push bc
        call .which
        and (hl)
        pop bc
        jr nz,.not
        ld a,e
        push bc
        call .place
        ld d,c
        ld e,b
        pop bc
        ld a,d
        add a,4
        ld d,a
        ld a,e
        add a,9
        ld e,a
        ld hl,9<<8|11
        call near
        jr nc,.not
        pop de
        ld a,e
        ld (meets),a
        pop bc
        scf
        ret
.not:   pop de
        inc e
        ld a,e
        cp LAST                 ; that one is for the end
        jr nz,.near
        pop bc
        call cellat
        cp ROCK
        scf
        ret z
        cp LOCK
        ccf
        ret

; Dots, two a frame, as far as the ray would go.
.points:
        call .dot
        call .dot
        ld a,(time)
        cp 26
        jp c,choir.hurts
        ld a,THROWS
        call choir.now
        call .start
        ld a,(beads)             ; there and no further
        or a
        jr z,.still
        ld hl,sfxfire
        call sound
.still: jp choir.hurts
.dot:   ld a,(beads)
        bit 7,a
        ret nz
        call .point
        ld hl,beads
        jr nc,.more
        set 7,(hl)
        ret
.more:  inc (hl)
; Two dots at B, C, there or gone: in the room, clean and on the screen.
.blot:  ld a,(hl)
        and 127
        cp 3                    ; not on its own face
        ret c
        cp 8                    ; its own arms are drawn again
        jr nc,.off
        ld a,254
        ld (foe0+CUR+7),a
        ld (foe1+CUR+7),a
.off:
        call cellat
        or a
        ret nz
        ld a,c
        rrca
        rrca
        rrca
        ld h,a
        and $E0
        ld l,a
        ld a,b
        rrca
        rrca
        rrca
        and 31
        or l
        ld l,a
        ld a,h
        and 31
        ld h,a
        ld a,b
        and 7
        inc a
        ld e,a
        ld a,1
.roll:  rrca
        dec e
        jr nz,.roll
        ld e,a
        push hl
        ld a,h
        add a,high BG
        ld h,a
        ld a,(hl)
        xor e
        ld (hl),a
        ld d,a
        pop hl
        ld a,h
        add a,high BUF
        ld h,a
        ld (hl),d
        ld a,l
        and 31
        ld l,a
        push hl
        push de
        ld a,c
        call scraddr
        pop de
        pop bc
        ld a,l
        or c
        ld l,a
        ld (hl),d
        ld h,0                  ; and its cell, gold
        ld a,(py+1)
        and $F8
        ld l,a
        add hl,hl
        add hl,hl
        ld b,high ABASE
        add hl,bc
        ld a,$46
        ld bc,1<<8|1
        call choir.tint
        ld a,254                ; who stands there
        ld (hero+CUR+7),a
        ret

; The ray flies over the dots and takes them up.
.throws:
        ld a,(west)
        add a,S_ANC1
        ld (ix+SPR),a
        ld hl,beads
        res 7,(hl)
        ld a,(hl)
        or a
        jr z,.arrives
        ld a,(time)
        cp (hl)
        jr z,$+4
        jr nc,.arrives
        call .point
        ld hl,time
        call .blot
        ld hl,orb0
        ld a,1
        ld (hl),a
        ld a,(px+1)
        sub 4
        ld (orb0+X),a
        ld a,(py+1)
        sub 4
        ld (orb0+Y),a
        ld hl,0
        ld (orb0+VX),hl
        ld (orb0+VY),hl
        call .slant
        ld (orb0+SPR),a
        jp choir.hurts
.arrives:
        xor a
        ld (orb0+ALIVE),a
        call .point             ; what is there?
        ld a,(meets)
        cp 255
        jr z,.missed
        call .lights
        ld a,ACHES
        jp choir.now
.missed:
        ld hl,sfxrock
        call sound
        ld hl,again1
        ld a,(hl)
        or a
        jr z,.rests
        dec (hl)
        ld a,REACHES
        jp choir.now
.rests: ld a,SINKS
        jp choir.now
; Lantern A burns, and a ray is gone.
.lights:
        push af
        call .which
        or (hl)
        ld (hl),a
        pop af
        call .lantern
        ld hl,rays
        dec (hl)
        ld a,1
        ld (wounded),a
        ld a,254
        ld (hero+CUR+7),a
        ld hl,sfxstruck
        jp sound
; A = the picture of a ray that goes along sx, sy.
.slant: ld a,(sx+1)
        ld b,a
        ld a,(sy+1)
        ld c,a
        ld d,S_RAYD
        xor b
        rla
        jr nc,$+4
        ld d,S_RAYD_L
        ld a,b
        rla
        ld a,b
        jr nc,$+4
        cpl
        inc a
        ld b,a
        ld a,c
        rla
        ld a,c
        jr nc,$+4
        cpl
        inc a
        cp 2
        ld c,a
        ld a,S_RAYH
        ret c
        ld a,b
        cp 2
        ld a,S_RAYV
        ret c
        ld a,d
        ret

; It has thrown, and hangs its arms.
.sinks: ld (ix+INK),$05
        ld a,(west)
        add a,S_ANC2
        ld (ix+SPR),a
        ld a,(time)
        rra
        jr c,$+5
        inc (ix+Y)
        ld a,(time)
        cp 30
        jp nc,.again
        jp choir.hurts

; Struck, by its own light or by hers.
.aches: ld c,a
        bit 2,a
        ld a,$47
        jr z,$+4
        ld a,$45
        ld (ix+INK),a
        ld a,(west)
        add a,S_ANC3
        ld (ix+SPR),a
        ld a,c
        cp 26
        ret c
        ld a,(wounded)
        or a
        jp z,.again
        ld a,(rays)
        cp 4
        jr z,.turned
        dec a
        jp nz,.again
        ld a,TUMBLES
        jp choir.now
.turned:
        ld a,FLARES
        jp choir.now

; All of it opens: from here on it throws twice.
.flares:
        ld (ix+SPR),S_ANC6
        ld c,a
        dec a
        ld hl,sfxwake
        call z,sound
        ld a,c
        rra
        rra
        ld a,$42
        jr c,$+4
        ld a,$47
        ld (ix+INK),a
        ld a,c
        cp 40
        jp nc,.again
        jp choir.hurts

; With one ray it cannot hold itself up.
.drops: ld (ix+INK),$43
        ld b,a
        ld a,(ix+Y)
        cp STANDS
        jr nc,.lies
        add a,b
        cp STANDS
        jr c,.by
        ld a,2
        ld (freeze),a
        ld hl,sfxbreak
        call sound
        ld a,1
        ld (time),a
        ld a,STANDS
.by:    ld (ix+Y),a
        jp choir.hurts
.lies:  call .kneels
        ld a,b
        cp 50
        jp c,choir.hurts
        ld a,1                  ; it runs once, whatever she does
        ld (again1),a
        ld a,LOWERS
        jp choir.now

; It looks at her lamp along the last ray, and then it runs.
.lowers:
        ld (ix+INK),$43
        ld a,(again1)
        or a
        jr nz,.runs
        ld a,(dark)
        or a
        ld a,SEEKS
        jp nz,choir.now
.runs:  ld (ix+Y),STANDS
        call .faces
        ld a,2
        call .pose
        ld a,(time)
        cp 26
        jp c,choir.hurts
        ld a,(west)
        add a,a
        add a,a
        neg
        add a,2
        ld (adrift),a
        ld hl,sfxdash
        call sound
        ld a,CHARGES
        call choir.now
        jp choir.hurts
.charges:
        ld (ix+INK),$42
        ld hl,again1
        ld (hl),0
        ld c,a
        and 7
        ld a,2
        call .pose
        ld a,(adrift)
        add a,(ix+X)
        ld (ix+X),a
        cp 18
        jr c,.wall
        cp 214
        jr nc,.wall
        ld a,c
        cp 60
        jp c,choir.hurts
.wall:  ld a,(time)
        cp 8
        jr c,.back
        ld hl,sfxland
        call sound
.back:  ld a,LOWERS
        call choir.now
        jp choir.hurts

; In the dark it holds up the one light there is.
.seeks: ld c,a
        ld a,(ix+X)
        and $F8
        ld (ix+X),a
        ld (ix+SPR),S_ANC6
        ld a,c
        and 8
        ld a,$46
        jr z,$+4
        ld a,$47
        ld (ix+INK),a
        ld hl,wounded           ; lit again, it is dazzled for a while
        ld a,(dark)
        or a
        jr z,$+4
        ld (hl),25
        dec (hl)
        ld a,LOWERS
        jp z,choir.now
        jp choir.hurts

; The last ray leaves it, for the last lantern.
.goes:  ld (ix+SPR),S_ANC3
        ld (ix+INK),$01
        dec a
        jr nz,.up
        ld hl,rays
        ld (hl),a
        call .from
        ld a,b
        sub 4
        ld (orb0+X),a
        ld a,c
        sub 16
        ld (orb0+Y),a
        ret
.up:    ld a,1
        ld (orb0+ALIVE),a
        ld a,S_RAYV
        ld (orb0+SPR),a
        ld hl,orb0+X
        ld a,(hl)
        cp 15*8
        jr z,.over
        jr c,$+4
        dec (hl)
        dec (hl)
        inc (hl)
.over:  ld hl,orb0+Y
        ld a,(hl)
        cp 3*8
        jr c,.home
        dec (hl)
        ret
.home:  xor a
        ld (orb0+ALIVE),a
        inc a
        ld (rays),a
        ld a,LAST
        call .lights
        ld a,DIES
        call choir.now
        jp zone                 ; its tune goes too
; And it is stone again, for good.
.ends:  call .kneels
        ld a,(time)
        cp 90
        ret c
        xor a
        ld (lair),a
        ld (foe1+ALIVE),a
        ld a,M_FIRST
        call fulfil
        ld a,SEAL
        call loosen
        pop hl                  ; no crown
        ret

; A flame stops it, in the air, but not one after another. At the end it is enough.
.felt:  ld a,(ix+LIFE)
        ld (ix+LIFE),200
        cp 200
        ret nc
        ld a,(tired)
        or a
        ret nz
        ld a,(doing)
        cp SEEKS
        ld b,GOES
        jr z,.struck
        ld b,ACHES
        cp HANGS
        jr z,.struck
        cp REACHES
        jr z,.struck
        cp ASLEEP
        ret nz
        ld b,WAKES
.struck:
        ld a,90
        ld (tired),a
        ld a,(ix+X)
        and $F8
        ld (ix+X),a
        ld hl,sfxhit
        call sound
        ld a,b
        jp choir.now

; It looks at her, or at where she was. A = time.
.faces: call choir.her
        sbc a,a
        and 1
        ld (west),a
        ld a,(time)
        ret
; On the floor, and low.
.kneels:
        ld (ix+SPR),S_ANC5
        ld (ix+Y),STANDS+7
        ret
; The pictures that move: A = 0, 1 in the air, 2 with the lance.
.pose:  add a,a
        ld hl,west
        add a,(hl)
        add a,S_LORD0
        ld (ix+SPR),a
        ret

; The crown, on its head, whichever way that leans.
.crown: ld a,(ix+SPR)
        sub S_ANC0
        ld hl,.heads
        add a,a
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld iy,foe1
        ld a,(hl)
        add a,(ix+X)
        ld (iy+X),a
        inc hl
        ld a,(hl)
        add a,(ix+Y)
        ld (iy+Y),a
        ld a,(rays)
        or a
        jr z,.bare
        ld c,a
        ld a,(doing)            ; one is in its hand, or on its way
        sub POINTS
        cp 2
        ld a,c
        jr nc,$+3
        dec a
        or a
        jr z,.bare
        inc a
        srl a
        add a,S_RAY0-1
        ld (iy+SPR),a
        ld a,(ix+INK)
        ld (iy+INK),a
        ld (iy+ALIVE),FIRST
        ld (iy+LIFE),200
        jr .worn
.bare:  ld (iy+SPR),255
        ld (iy+ALIVE),0
; If either is new, both are.
.worn:  ld h,(ix+X)
        ld l,(ix+Y)
.place0 EQU $+1
        ld de,0
        ld (.place0),hl
        or a
        sbc hl,de
        ld h,(ix+SPR)
        ld a,(iy+SPR)
        ld l,a
.wears  EQU $+1
        ld de,0
        ld (.wears),hl
        jr nz,.new
        sbc hl,de
        ret z
.new:
        ld a,254
        ld (foe0+CUR+7),a
        ld (foe1+CUR+7),a
        ret

; The two of them are still if nobody else is near them, where it was or is: see alone in screen.asm.
.alone: ld a,ixl
        cp low foe0
        jr z,.both
        cp low foe1
        jp nz,alone.all
.both:  ld de,(foe0+X-1)
        ld a,(foe0+Y)
        ld e,a
        ld iy,hero
        ld bc,OBJ
        ld l,NOBJ
.other: ld a,iyl
        cp low foe0
        jr z,.far
        cp low foe1
        jr z,.far
        ld a,(iy+ALIVE)
        or a
        jr z,.was
        ld a,(iy+X)
        sub d
        jr nc,$+4
        neg
        cp 39
        jr nc,.was
        ld a,(iy+Y)
        sub e
        jr nc,$+4
        neg
        cp 40
        ret c
.was:   ld a,(iy+CUR+2)
        or a
        jr z,.far
        ld a,(iy+CUR)
        add a,a
        add a,a
        add a,a
        sub d
        jr nc,$+4
        neg
        cp 39
        jr nc,.far
        ld a,(iy+CUR+1)
        sub e
        jr nc,$+4
        neg
        cp 40
        ret c
.far:   add iy,bc
        dec l
        jr nz,.other
        ld (ix+STILL),1
        ret
.heads: INCLUDE "heads.inc"
