; The First: a face of stone as large as the room, and seven rays. Its rays are all the
; count there is: each time light gets into it, one goes out.
;   0 asleep, until she stands still    1 it wakes, and the rays with it
;   2 an open eye takes light           3 the same behind glass, that a gleam crosses
;   4 all is light, and only a lamp put out shows the way up to its brow
;   5 the eyes go out one at a time
; An eye blinks short, short, long before it strikes in the dark of the bar.
PANE    EQU 4                   ; a cell only a gleam crosses
rays    EQU bosshp
mood    EQU stage
barno   EQU did
look    EQU act                 ; bits: which eyes, left and right
does    EQU perch               ; bits: the floor burns, an orb
lids    EQU strip               ; how open each is drawn
panel   EQU strip+2             ; lines of the glass, 57 when it holds
stair   EQU strip+3             ; the steps are there
hue     EQU strip+4             ; of the stone
ground  EQU strip+5             ; and of the floor
spot0   EQU strip+6             ; the light on it: cells, column

first:  ld hl,sight
        ld a,(hl)
        or a
        jr z,.on
        ld (hl),0
        ld hl,perch             ; to the end of strip
        ld de,perch+1
        ld bc,24
        ld (hl),0
        ldir
        ld a,7
        ld (rays),a
        ld a,255
        ld (barno),a
        ld a,(ABASE+18*32+15)
        ld (ground),a
        xor a
        ld (foe0+ALIVE),a
        ld a,200
        ld (foe0+LIFE),a
        ld (foe1+LIFE),a
.on:
        ld a,(dark)
        or a
        jr nz,.unseen
        ld a,(hero+X)
        ld (aimx),a
.unseen:
        ld a,(mood)
        or a
        jp z,.asleep
        cp 5
        jp z,.ends
        ld a,(bars)
        ld hl,barno
        cp (hl)
        ld (hl),a
        call nz,.bar
        ld a,(mood)
        dec a
        jp z,.wakes
        call .panes
        call .runs
        call .lids
        call .light
        ld a,(mood)
        cp 4
        call z,.brow
        ld a,(mood)
        cp 4
        call c,.eyes
        ld a,(beat)
        cp 60
        ret nz
        ld a,(does)
        bit 1,a
        ret z
        ld a,(look)
        rra
        push af
        ld iy,orb0
        ld b,96
        call c,.spit
        pop af
        rra
        ret nc
        ld iy,orb1
        ld b,144

; An orb from an eye at B, to where she was last seen.
.spit:  ld (iy+ALIVE),1
        ld (iy+SPR),S_ORB0
        ld (iy+X),b
        ld (iy+Y),76
        ld a,(aimx)
        add a,8
        sub b
        ld l,a
        sbc a,a
        ld h,a
        add hl,hl               ; 25 frames: times 10
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,de
        ld (iy+VX),l
        ld (iy+VX+1),h
        ld (iy+VY),0
        ld (iy+VY+1),2
        ld hl,sfxspit
        jp sound

; Asleep. She has nowhere to go, so she stops.
.asleep:
        ld hl,(pace)            ; and part
        ld a,(air)
        or l
        ld hl,steps
        jr z,$+4
        ld (hl),0
        inc (hl)
        ld a,(hl)
        cp 60
        ret c
        ld (hl),0
        ld a,1
        ld (mood),a
        ld a,$41
        call .face
        ld hl,sfxwake
        call sound
        ld a,B_FIRST
        ld hl,T_FIRST
        jp play

; A ray every beat of ten, and then the eyes.
.wakes: ld hl,steps
        ld a,(hl)
        cp 70
        jr nc,.stare
        inc (hl)
        ld b,-1
.tens:  inc b
        sub 10
        jr nc,.tens
        cp -10
        ret nz
        ld a,b
        ld c,$46
        call .ray
        ld hl,sfxland
        jp sound
.stare: ld a,3
        ld (look),a
        jp .lids

; A bar begins: what it will do. Two bars to wake.
.bar:   xor a
        ld (look),a
        ld (does),a
        ld a,(mood)
        dec a
        jr nz,.awake
        ld a,(barno)
        cp 2
        ret c
        ld a,2
        ld (mood),a
.awake: ld a,(rays)
        cp 5
        jr nc,.acts
        ld hl,mood
        cp 1
        jr z,.last
        ld (hl),3
        jr .acts
.last:  ld a,(hl)
        ld (hl),4
        cp 4
        jr z,.same
        ld a,255
        ld (stair),a
        ld hl,tlure
        call choir.says
.same:  ld a,1
.acts:  ld e,a                  ; by what is left
        ld d,0
        ld hl,.deeds
        add hl,de
        ld a,(hl)
        ld b,a
        and 3
        ld (does),a
        ld a,3
        bit 2,b                 ; both, or in turn
        jr nz,.looks
        ld a,(barno)
        and 1
        inc a
.looks: ld (look),a
        ret
; bits: the floor burns, an orb, both eyes. From one ray to seven
.deeds: db 0,7,7,3,1,7,2,1

; The lids follow the signal.
.lids:  ld a,(beat)
        ld c,0
        cp 72
        jr nc,.lid
        ld c,2
        cp 36
        jr nc,.lid
        dec c
        sub 18
        jr nc,$+4
        add a,18
        cp 9
        jr c,.lid
        dec c
.lid:   ld a,(clock)            ; one eye a frame
        rra
        ld a,(look)
        ld hl,lids
        ld e,11
        jr nc,.side
        inc hl
        ld e,17
        rra
.side:  rra
        ld b,0
        jr nc,.sees
        ld b,c
        ld a,c
        cp 2
        jr nz,.sees
        ld a,(aimx)             ; it looks where it saw her last
        add a,12
        rrca
        rrca
        rrca
        and 31
        sub e
        inc a
        cp 7
        jr c,.sees
        inc b
        rla
        jr c,.sees
        inc b
.sees:  ld a,e
; Eye at column A as B, if it is not so already.
.blink: ld c,a
        ld a,b
        cp (hl)
        ret z
        ld (hl),a
        push bc
        ld h,a                  ; 64 bytes each
        ld l,0
        srl h
        rr l
        srl h
        rr l
        ld de,EYES
        add hl,de
        ld a,c
        ld bc,4
        call choir.box
        ld a,72
.lash:  push af
        call choir.lay
        inc hl
        inc hl
        inc hl
        inc hl
        pop af
        inc a
        cp 88
        jr nz,.lash
        call renew
        pop bc
        ld a,c
        ld hl,ABASE+9*32+1
        add a,l
        ld l,a
        push bc
        ld a,b
        cp 2
        call .row
        pop bc
        ld a,b
        cp 1
.row:   ld a,(hue)
        jr c,$+4
        ld a,$46
        ld bc,1<<8|2
        jp choir.tint

; An eye that is open is where light gets in.
.eyes:  ld iy,foe0
        ld hl,lids
        ld c,92
        call .open
        ld iy,foe1
        inc hl
        ld c,140
.open:  ld a,(iy+LIFE)          ; hit?
        cp 200
        jr nc,.set
        ld a,(mood)            ; not through the glass
        cp 3
        jr nz,.in
        ld a,(hero+X)
        sub 62
        cp 116
        jr nc,.set
.in:    ld a,200
        ld (foe0+LIFE),a
        ld (foe1+LIFE),a
        xor a
        ld (foe0+ALIVE),a
        ld (foe1+ALIVE),a
        ld (look),a
        push hl
        call .out
        ld a,$47                ; it felt that
        call .face
        pop hl
        ret
.set:   ld (iy+LIFE),200
        ld (iy+X),c
        ld (iy+Y),66
        ld (iy+SPR),255
        ld a,(hl)
        cp 2
        ld a,0
        jr c,$+4
        ld a,FIRST
        ld (iy+ALIVE),a
        ret
; Light runs up the rays that are left, to the one on top.
.runs:  ld a,(clock)
        ld b,a
        and 3
        ret nz
        ld a,(hue)              ; white no more
        cp $47
        ld a,$41
        jp z,.face
        call .calls
        ld a,b
        rrca
        rrca
        or $F8
        cpl
        push af
        ld c,$47
        call .runs1
        pop af
        inc a
        and 7
        ld c,$46
.runs1: ld hl,rays
        cp (hl)
        ret nc
        jp .ray
; An open eye is gold and white: it takes light.
.calls: ld hl,lids
        ld de,ABASE+9*32+12
        call .calls1
        inc hl
        ld de,ABASE+9*32+18
.calls1:
        ld a,(hl)
        cp 2
        ret c
        cp 5
        ret nc
        push hl
        push bc
        ex de,hl
        bit 2,b
        ld a,$46
        jr z,$+4
        ld a,$47
        ld bc,2<<8|2
        call choir.tint
        pop bc
        pop hl
        ret
; A ray goes out, the lowest first.
.out:   ld hl,rays
        dec (hl)
        ld a,(hl)
        ld c,$01
        call .ray
        ld hl,sfxbreak
        jp sound

; The light on the floor: it follows her into the long note, stays, and then burns.
; Behind the glass it is all the floor there, and at the end all of it.
.light: ld a,(does)
        rra
        ret nc
        ld a,(mood)
        cp 3
        ld hl,2<<8|28
        jr nz,$+5
        ld hl,9<<8|14
        jr nc,.wide
        ld a,(aimx)
        add a,8
        rrca
        rrca
        rrca
        and 31
        dec a
        cp 2
        jr nc,$+4
        ld a,2
        cp 27
        jr c,$+4
        ld a,26
        ld h,a
        ld l,4
.wide:  ld a,(beat)
        cp 36
        ret c
        cp 66
        jr nc,.burn
        cp 48
        ret nc
        ld de,(spot0)           ; follow
        ld a,d
        cp h
        ret z
        ld (spot0),hl
        ld a,e
        or a
        push hl
        ex de,hl
        ld a,(ground)
        call nz,.strip
        pop hl
        ld a,$46
        jr .strip
.burn:  ld hl,(spot0)
        inc l
        dec l
        ret z
        cp 90
        jr nc,.cold
        ld a,(clock)
        and 2
        ld a,$42
        jr z,$+4
        ld a,$47
        push hl
        call .strip
        pop hl
        ld a,(air)
        or a
        ret nz
        ld a,(hero+Y)
        cp 116
        ret nz
        ld a,(hero+X)
        add a,12
        rrca
        rrca
        rrca
        and 31
        sub h
        cp l
        ret nc
        ld a,(hero+X)
        add a,12
        ld b,a
        jp wound
.cold:  ld de,0
        ld (spot0),de
        ld a,(ground)
; L cells of floor from column H, in A.
.strip: ld c,l
        ld l,h
        ld h,0
        ld de,ABASE+18*32
        add hl,de
        ld b,1
        jp choir.tint

; Two panes of glass come up from the floor by its sides, and go down again.
.panes: ld a,(mood)
        cp 3
        jr z,.up
        ret c
        ld a,(panel)
        or a
        ret z
        ld hl,panel
        cp 57
        jr c,$+4
        ld (hl),56
        ld c,EMPTY
        push hl
        call z,.solid
        pop hl
        ld b,4
.fall:  push bc
        dec (hl)
        ld a,143
        sub (hl)
        push hl
        ld hl,.empty
        call .both
        pop hl
        pop bc
        djnz .fall
        jp renew
.up:    ld hl,panel
        ld a,(hl)
        cp 57
        ret z
        cp 56
        jr z,.sets
        push hl
        or a
        call z,.hues
        pop hl
        ld b,4
.rise:  push bc
        ld a,143
        sub (hl)
        inc (hl)
        push hl
        push af
        and 7
        ld e,a
        ld d,0
        ld hl,.pane
        add hl,de
        pop af
        call .both
        pop hl
        pop bc
        djnz .rise
        ld a,(hl)
        cp 4
        ld hl,sfxdoor
        call z,sound
        jp renew
.sets:  ld a,(hero+X)           ; not on her
        sub 47
        cp 18
        ret c
        sub 120
        cp 18
        ret c
        ld (hl),57
        ld c,PANE
.solid: ld hl,CELL+11*32+8
        ld b,7
        ld de,32-15
.cell:  ld (hl),c
        ld a,l
        add a,15
        ld l,a
        ld (hl),c
        add hl,de
        djnz .cell
.hues:  ld a,$45
        ld hl,ABASE+11*32+8
        ld bc,7<<8|1
        call choir.tint
        ld hl,ABASE+11*32+23
        ld bc,7<<8|1
        jp choir.tint
.both:  ld bc,1
        push af
        ld a,8
        call choir.box
        pop af
        push af
        call choir.lay
        ld a,23
        ld bc,1
        call choir.box
        pop af
        jp choir.lay
.pane:  db $81,$85,$89,$91,$A1,$81,$81,$81
.empty: db 0,0,0

; All is light. In the dark the way up is there; the lamp hides it.
.brow:  ld a,(dark)
        or a
        ld a,0
        jr z,$+3
        inc a
        ld hl,stair
        cp (hl)
        jr z,.tone
        ld (hl),a
        call .steps
        call renew
        jr .waits
.tone:  or a                    ; the steps in one frame, the light in the next
        ld a,$46
        jr z,$+4
        ld a,$01
        ld hl,hue
        cp (hl)
        call nz,.face
.waits: ld iy,foe0
        ld a,(iy+LIFE)          ; hit, from as high as it is?
        cp 200
        jr nc,.shows
        ld a,(hero+Y)
        cp 72
        jr nc,.shows
        ld a,5
        ld (mood),a
        xor a
        ld (steps),a
        ld (look),a
        ld (orb0+ALIVE),a
        ld (orb1+ALIVE),a
        ld (foe0+ALIVE),a
        ld a,(ground)
        ld hl,2<<8|28
        call .strip
        ld a,$41
        call .face
        call .out
        jp zone                 ; its tune goes too
.shows: ld (iy+LIFE),200
        ld (iy+ALIVE),FIRST
        ld (iy+SPR),255
        ld (iy+X),116
        ld (iy+Y),42
        ld hl,ABASE+6*32+15
        ld bc,2<<8|2
        ld a,(clock)
        and 8
        ld a,$47
        jr z,$+4
        ld a,$46
        jp choir.tint

; Four steps of three cells, there or not.
.steps: ld hl,.where
        ld b,4
.step:  push bc
        ld e,(hl)
        inc hl
        ld d,(hl)               ; its cells, from the first of the room
        inc hl
        ld a,(hl)               ; its line
        inc hl
        push hl
        ld c,a
        ld a,(stair)
        add a,a                 ; EMPTY or a ledge
        ld hl,CELL
        add hl,de
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        ld hl,ABASE
        add hl,de
        push bc
        ld bc,1<<8|3
        ld a,$45
        call choir.tint
        pop bc
        ld a,e
        and 31
        ld b,0
        push bc
        ld c,3
        call choir.box
        pop bc
        ld a,c
        ld hl,.plank
        ld b,4
.line:  push bc
        push af
        push hl
        ld a,(stair)
        or a
        jr nz,$+5
        ld hl,.empty
        pop de
        pop af
        push af
        push de
        call choir.lay
        pop hl
        inc hl
        inc hl
        inc hl
        pop af
        inc a
        pop bc
        djnz .line
        pop hl
        pop bc
        djnz .step
        ret
.where: dw 11*32+4
        db 11*8
        dw 8*32+7
        db 8*8
        dw 11*32+25
        db 11*8
        dw 8*32+22
        db 8*8
.plank: db 255,255,255, 0,0,0, $77,$77,$77, $22,$22,$22

; The last light: one eye, the other, and then stone.
.ends:  ld hl,steps
        inc (hl)
        ld a,(hl)
        cp 2
        jr nz,.one
        ld b,2                  ; both look at her
        push bc
        ld a,11
        ld hl,lids
        call .blink
        pop bc
        ld a,17
        ld hl,lids+1
        jp .blink
.one:   cp 60
        jr nz,.two
        ld hl,lids+1
        ld a,17
        jr .shuts
.two:   cp 120
        jr nz,.stone
        ld hl,lids
        ld a,11
.shuts: ld b,0
        call .blink
        ld hl,sfxland
        jp sound
.stone: cp 180
        ret c
        ld a,$01
        call .face
        xor a
        ld (lair),a
        ld a,M_FIRST
        call fulfil
        ld a,SEAL
        jp loosen

; The whole of it in A, but for the rays, which keep what they have.
.face:  ld (hue),a
        ld hl,255<<8|255        ; and the eyes again
        ld (lids),hl
        ld hl,ABASE+5*32+10
        ld bc,11<<8|12
        call choir.tint
        ld b,7
.each:  push bc
        ld a,b
        dec a
        ld hl,rays
        cp (hl)
        ld c,$46
        jr c,$+4
        ld c,$01
        call .ray
        pop bc
        djnz .each
        ret
; Ray A in C, in the order they go out from the last.
.ray:   push bc
        ld e,a
        ld d,0
        ld hl,.order
        add hl,de
        ld a,(hl)
        ld hl,RAYS
        or a
        jr z,.found
        ld b,a
.skip:  ld e,(hl)
        inc hl
        add hl,de
        add hl,de
        djnz .skip
.found: ld b,(hl)
        inc hl
        pop de                  ; E its colour
.dot:   ld a,(hl)
        inc hl
        push hl
        ld h,(hl)
        ld l,a
        ld (hl),e
        ld a,h
        add a,$58-high ABASE
        ld h,a
        ld (hl),e
        pop hl
        inc hl
        djnz .dot
        ret
.order: db 3,4,2,5,1,6,0

        INCLUDE "rays.inc"
