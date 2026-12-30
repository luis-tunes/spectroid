; What moves without being anyone: it lives at the end of a bank, and may call
; anything but what changes the bank. Each is entered once a frame.

; Hot air is seen to rise: every eighth row is dim, and that climbs a row in four
; frames, as fast as the sail. Only the screen changes.
lights: ld a,(warm)
        dec a
        jr z,.lamp
        jp p,.rise
        ld hl,CELL              ; look once a room
        ld bc,704
        ld a,HOT
        cpir
        ld a,1
        jr nz,.told
        dec hl
        ld a,l
        and 31
        ld (.side),a
        ld b,0                  ; as wide all the way up
        ld a,HOT
.wider: inc b
        inc hl
        cp (hl)
        jr z,.wider
        ld a,b
        ld (.span),a
        ld a,2
.told:  ld (warm),a
        jr .lamp
.rise:  ld a,(clock)            ; a third of the room a frame
        ld b,a
        cpl
        rra
        rra
        and 7
        ld c,a
        ld a,b
        and 3
        add a,a
        add a,a
        add a,a
        ld b,a
        or c
        ld e,1
        call .air
        ld a,c
        inc a
        and 7
        or b
        ld e,0
        call .air

; A lamp takes the signal to light: its own cell, the four beside, all nine.
; What waited for it opens then. The great one goes on, up and down from there.
.lamp:  ld hl,taper
        ld a,(hl)
        or a
        jp z,melt
        inc (hl)
        ld c,a
        and $7F
        ld de,.near
        ld b,1
        dec a
        jr z,.cells
        ld b,4
        inc de
        cp 18
        jr z,.cells
        sub 36
        ret c
        jr nz,.spread
        bit 7,c
        jr nz,$+4
        ld (hl),0
        ld de,.wide
.cells: ld a,(de)
        inc de
        ld l,a
        rla
        sbc a,a
        ld h,a
        push bc
        ld bc,(candle)
        add hl,bc
        pop bc
        ld (hl),$46
        ld a,h
        sub high ABASE-$58
        ld h,a
        ld (hl),$46
        djnz .cells
        ret
.near:  db 0,-32,-1,1,32
.wide:  db -33,-31,31,33

.spread:
        dec a
        ld c,a                  ; so many rows from it
        cp 21
        jr c,$+4
        ld (hl),0
        ld hl,(candle)
        ld a,l
        rlca
        rlca
        rlca
        and 7
        ld l,a
        ld a,h
        sub high ABASE
        add a,a
        add a,a
        add a,a
        or l
        push af
        add a,c
        call .band
        pop af
        sub c
.band:  call .at
        ret nc
.each:  ld d,high CELL          ; the scenery: empty cells with an ink of their own
        ld a,h
        add a,high CELL-high ABASE
        ld d,a
        ld e,l
        ld a,(de)
        or a
        jr nz,.no
        ld a,(hl)
        cp $47
        jr z,.no
        ld (hl),$46
        ld a,h
        sub high ABASE-$58
        ld d,a
        ld a,(de)
        bit 6,a                 ; someone stands there
        jr nz,.no
        ld a,$46
        ld (de),a
.no:    inc l
        djnz .each
        ret
; HL = the colours of row A, B = 32, carry if there is such a row.
.at:    cp 22
        ret nc
        rrca
        rrca
        rrca
        ld l,a
        and 3
        add a,high ABASE
        ld h,a
        ld a,l
        and $E0
        ld l,a
        ld b,32
        scf
        ret

; The hot air of row A goes dim if E is 1, or bright again.
.air:   push bc
        call .at
        jr nc,.out
.side   EQU $+1
        ld a,0
        add a,l
        ld l,a
.span   EQU $+1
        ld b,0
.one:   ld a,h
        add a,high CELL-high ABASE
        ld d,a
        push de
        ld e,l
        ld a,(de)
        pop de
        cp HOT
        jr nz,.next
        ld a,h
        sub high ABASE-$58
        ld d,a
        ld c,(hl)
        bit 0,e
        push de
        ld e,l
        ld a,c
        res 6,a
        jr nz,.dim
        ld h,a                  ; what it was is the other one
        ld a,(de)
        cp h
        ld a,c
        jr .if
.dim:   ld h,a
        ld a,(de)
        cp c
        ld a,h
.if:    jr nz,$+3               ; someone stands there
        ld (de),a
        ld a,d
        add a,high ABASE-$58
        ld h,a
        pop de
.next:  inc l
        djnz .one
.out:   pop bc
        ret

; Cells on their way out have bit 7. From the top, a row at a time turns to
; light, bit 6, and is gone on the next turn, four frames later.
melt:   ld a,(going)            ; the row to light and one, bit 7 if it waits
        or a
        ret z
        jp p,.look
        and $7F
        ld b,a
        ld a,(clock)
        and 3
        ret nz
        ld a,b
.look:  dec a
        ld b,a
        ld ixl,4                ; no more than four empty rows a frame
.row:   ld d,0
        dec b
        ld e,$C0
        call p,.pass
        inc b
        ld a,b
        cp 22
        ld e,$80
        call c,.pass
        inc b
        ld a,b
        cp 23
        jr c,$+3
        xor a
        jr nc,.end
        inc a
        dec d
        jr z,.wait
        dec ixl
        jr nz,.row
        jr .end
.wait:  or $80
.end:   ld (going),a
        ret
; Row B: the cells whose top bits are E take their turn, and D is 1.
.pass:  ld a,b
        rrca
        rrca
        rrca
        ld l,a
        and 3
        add a,high CELL
        ld h,a
        ld a,l
        and $E0
        ld l,a
        ld c,a
        xor a
        REPT 32
        or (hl)
        inc l
        ENDR
        rla
        ret nc                  ; most rows have none
        ld l,c
        ld c,0
.cell:  ld a,(hl)
        and $C0
        cp e
        call z,.turn
        inc l
        inc c
        bit 5,c
        jr z,.cell
        ret
.turn:  dec d
        jr z,.known
        push hl
        push bc
        push de
        call renew
        pop de
        pop bc
        pop hl
.known: ld d,1
        bit 6,e
        jr nz,.gone
        set 6,(hl)
        ld a,$AA
        jr thin
.gone:  ld (hl),0
        xor a
; Keep only the dots A of the cell HL, row B, column C, everywhere it is drawn.
thin:   push de
        push hl
        ld e,a
        cp 1                    ; carry if nothing stays
        ld a,$46
        jr nc,$+3
        inc a
        push de
        ld de,ABASE-CELL
        add hl,de
        ld (hl),a
        ld de,$5800-ABASE
        add hl,de
        ld (hl),a
        pop de
        ld a,b
        add a,high BG
        call .rows
        ld a,b
        add a,high BUF
        call .rows
        ld a,b
        rrca
        rrca
        rrca
        and $E0
        or c
        ld l,a
        ld a,b
        and $18
        or $40
        ld h,a
        ld d,8
.line:  ld a,(hl)
        and e
        ld (hl),a
        rrc e
        inc h
        dec d
        jr nz,.line
        pop hl
        pop de
        ret
.rows:  ld h,a
        ld l,c
        ld d,8
.row:   ld a,(hl)
        and e
        ld (hl),a
        rrc e
        ld a,l
        add a,32
        ld l,a
        dec d
        jr nz,.row
        ret
