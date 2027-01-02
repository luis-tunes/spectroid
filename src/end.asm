; How it ends: the hero falls, the last light goes out, the morning comes.

; over: 1 the end, 2 the hero fell, 3 the last light is out.
HUSH    EQU 240                 ; frames of quiet before the end
ending: ld ix,hero
        ld a,(wait)
        or a
        jp z,.after
        dec a
        ld (wait),a
        ld a,(over)
        cp 3
        jp z,.still
        ld a,(wait)
        cp 99
        jr nz,.dim
        ld hl,hero+OBJ+INK      ; from now on only the hero has colour
        ld de,OBJ
        ld b,NOBJ-1
.grey:  ld (hl),0
        add hl,de
        djnz .grey
        ld a,(flee)             ; no time was left: that is said already
        and 16
        ld de,tfail
        call z,tell
        ld a,(wait)
; The dark closes on the hero, a ring of cells every other frame.
.dim:   rra
        and 63
        add a,5
        ld c,a
        ld a,(hero+X)
        rrca
        rrca
        rrca
        and 31
        inc a
        ld e,a                  ; E, D the cell of the hero
        ld a,(hero+Y)
        add a,TALL/2
        rrca
        rrca
        rrca
        and 31
        ld d,a
        ld hl,$5800
        ld b,22
.row:   ld a,b                  ; how far to the side on this row
        add a,d
        sub 22
        jr nc,$+4
        neg
        sub c
        jr z,$+4
        jr nc,.lit              ; none
        push af
        add a,e
        call .out
        pop af
        neg
        add a,e
        call .out
.lit:   push de
        ld de,32
        add hl,de
        pop de
        djnz .row
        ld a,(flee)             ; the reason stays
        and 16
        jr z,.hurt
        ld hl,$5800+10*32+8
        ld b,16
.why:   ld (hl),$57
        inc hl
        djnz .why
.hurt:  ld a,(wait)
        cp 80
        jr nz,.let
        ld hl,ghost1+ALIVE      ; her lamp leaves her hand, and she sinks
        ld (hl),1
        ld a,(face)
        add a,a
        add a,a
        add a,a
        add a,a
        add a,(ix+X)
        cp 240
        jr c,$+5
        ld a,(ix+X)
        ld (ghost1+X),a
        ld a,(ix+Y)
        add a,TALL-17
        ld (ghost1+Y),a
.let:   ld a,(wait)
        cp 81
        call c,roll
        ld ix,hero
        ld a,(wait)             ; struck in the air she comes down first
        cp 96
        jr nc,.struck
        ld c,TALL
        call drops
        jr z,.struck
        ld a,(wait)
        cp 80
        jr nc,.struck
        cp 50
        ld c,S_SUNK
        jr nc,.lies
        ld (ix+INK),$07
        ld c,S_FALLEN
        jr .lies
.struck:
        ld c,S_HURT
.lies:  ld a,(face)
        rla
        jr nc,$+3
        inc c
        ld (ix+SPR),c
        ret
.out:   cp 32
        ret nc
        push hl
        add a,l
        ld l,a
        ld (hl),0
        pop hl
        ret
; The light leaves the room, a row every four frames, and it is over.
.still: ld a,(wait)
        dec a
        jr nz,$+5
        inc a
        ld (over),a
        cp HUSH-2
        jr nz,.row4
        ld a,B_FOUND
        ld hl,T_FOUND
        call play
        ld a,228
        ld (fanfare),a
        ld a,(wait)
        dec a
.row4:  ld c,a
        ld a,HUSH-2
        sub c
        ld c,a
        and 3
        ret nz
        ld a,c
        cp 88
        ret nc
        ld l,a                  ; four times the row, eight times that
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,ABASE
        push hl
        call .dull
        pop hl
        ld de,$5800
.dull:  add hl,de
        ld b,32
.d:     ld (hl),1
        inc hl
        djnz .d
        ret
.after: ld a,(over)
        dec a
        jp z,morning
        xor a                   ; try the room again
        ld (over),a
        ld a,(maxhp)
        ld (hp),a
        ld a,47
        ld (safe),a
        ld a,46
        ld (rise),a
        ld a,(camp)             ; the last lamp, or where the room began
        or a
        jr z,.here
        dec a
        ld (where),a
        ld hl,(campx)
        ld (backx),hl
.here:  ld a,(backx)
        ld (hero+X),a
        ld a,(backy)
        ld (hero+Y),a
        xor a
        ld (dash),a
        ld (stun),a             ; nor thrown on by what struck her
        ld (pace),a
        ld a,1
        ld (air),a
        ld hl,0
        ld (hero+VY),hl
        jp enter
; The lamp on the floor: it turns over four times, and its flame is the last to go.
roll:   ld ix,ghost1
        ld c,9
        call drops
        ld a,(wait)
        ld c,a
        cp 48
        ld e,S_ROLL1
        jr c,.lies
        rra
        rra
        rra
        jr c,$+3
        dec e
        rr c
        jr c,.lies              ; a pixel every other frame
        ld a,(face)
        ld d,a
        add a,(ix+X)
        cp 232
        jr nc,.lies
        ld h,a
        add a,7
        bit 7,d
        jr nz,$+4
        add a,9
        ld b,a
        ld a,(ix+Y)
        add a,6
        ld c,a
        push hl
        call hard
        pop hl
        jr nz,.lies
        ld (ix+X),h
.lies:  ld (ix+SPR),e
        ld a,(wait)
        ld b,$46
        cp 32                   ; it fails
        jr nc,.ink
        bit 3,a
        jr z,.ink
        ld b,$06
.ink:   cp 6
        jr nc,$+4
        ld b,$01
        ld (ix+INK),b
        ret
; IX, C high, falls four pixels, or stands where something holds it: zero flag clear.
drops:  ld a,(ix+Y)
        cp 148
        ccf
        sbc a,a
        ret nz
        ld a,(ix+Y)
        push bc
        add a,c
        ld c,a
        call floor.under
        ld a,c
        pop bc
        jr nz,.stand
        ld a,(ix+Y)
        add a,4
        ld (ix+Y),a
        xor a
        ret
.stand: and $F8
        sub c
        ld (ix+Y),a
        or 1
        ret

; The end, in words and then without. Every room seen lights up, and they go out one by one, the deepest
; first. Then, over what is left of Vesper, the day.
morning:
        ld a,ROOMS              ; what she did
        call leaf
        call cls
        ld a,255
.pass:  ld (soon),a
        ld a,ROOMS
.room:  dec a
        ld (count),a
        push af
        call marked
        jr z,.next
        call ink
        ld a,(soon)
        and c
        ld c,a
        call window
        ld b,7
        call .rest
.next:  pop af
        or a
        jr nz,.room
        ld b,60
        call .rest
        ld a,(soon)
        inc a
        jr z,.pass
        ld hl,$5800+23*32
        ld bc,32<<8|$7F         ; no life to count any more
        call tone.l
        ld de,sky               ; it comes from below, a row at a time
        ld hl,$5800+22*32
        ld b,23
.dawn:  push bc
        ld a,(de)
        ld c,a
        ld a,b
        and 3
        dec a
        jr nz,$+3
        inc de
        push hl
        ld b,32
        call tone.l
        ld b,8
        call .rest
        pop hl
        ld bc,-32
        add hl,bc
        pop bc
        djnz .dawn
        ld hl,tend
        ld de,1<<8|8
        ld b,16
        call print
        call hour
        push af
        ld de,3<<8|8
        ld b,16
        call c,print
        pop af
        call medal
.key:   halt
        call input
        ld a,(press)
        or a
        jr z,.key
        pop hl                  ; from the top
        jp newgame
.rest:  halt
        djnz .rest
        ret
sky:    db $78,$78,$68,$68,$28,$28

; Ink a cell: HL its colour, DE eight bytes of picture, C the ink.
stamp:  push hl
        push bc
        ld (hl),c
        ld a,h
        and 3
        add a,a
        add a,a
        add a,a
        or $40
        ld h,a
        ld b,8
.l:     ld a,(de)
        ld (hl),a
        inc de
        inc h
        djnz .l
        pop bc
        pop hl
        ret
