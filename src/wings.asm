; Falena's picture, drawn. It is here to page what it draws, and goes back to her bank.
wings:
; B rows more of the wings, or of nothing if she is on her way.
.rows:  push bc
        ld a,(perch)            ; who stands before them is drawn again
        ld c,a
        ld hl,hero+CUR
        ld b,NOBJ
.next:  ld a,(hl)
        sub c
        add a,4
        cp 12
        ld de,7
        jr nc,.clear
        add hl,de
        ld (hl),254
        ld de,0
.clear: add hl,de
        ld de,OBJ-7
        add hl,de
        djnz .next
        pop bc
.r:     push bc
        ld hl,furl
        ld a,(hl)
        inc (hl)
        ld (.y),a
        ld a,(stage)
        or (ix+TIME)
        jr nz,.blank
        ld a,(pose)
        call .half0
        jr .put8
.blank: ld hl,strip
        ld b,8
        ld (hl),0
        inc hl
        djnz $-3
.put8:  ld a,(perch)
        ld bc,8
        call .where
        ld a,(.y)
        add a,16
        call .lay
        pop bc
        djnz .r
        ret

; Row (.y) of picture A, 0 or 1, to strip: the left half, and its mirror.
.half0: ld c,a
        ld a,(.y)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld a,h
        add a,c
        ld h,a
        ld de,WING
        add hl,de
        ld de,strip
        ld bc,4
        ld a,B_WING
        call setbank
        ldir
        ld a,B_HYMN
        call setbank
        ld h,d
        ld l,e
        ld b,4
.flip:  dec hl
        ld c,(hl)
        REPT 8
        rr c
        rla
        ENDR
        ld (de),a
        inc de
        djnz .flip
        ret

.lay:   push af
        rrca
        rrca
        rrca
        ld h,a
        and $E0
.col    EQU $+1
        or 0
        ld l,a
        ld e,a
        ld a,h
        and $1F
        ld h,a
        or high BG
        ld d,a
        call .put
        ld a,h
        or high BUF
        ld d,a
        ld e,l
        call .put
        pop af
        call scraddr
        ld a,(.col)
        or l
        ld e,a
        ld d,h
.put:   push hl
        ld hl,strip
.size   EQU $+1
        ld bc,8
        ldir
        pop hl
        ret
.where: ld (.col),a
        ld (.size),bc
        ret
.y:     db 0

; Her cells at DE, colour A, into the room.
.moth:  exx
        ld c,a
        ld a,B_WING
        call setbank
        call .block
        call .inks
        ld de,26
        exx
        call .block
        ld b,5
.crow:  push bc
        push hl
        ld a,(de)               ; which cells have anything
        inc de
        ld c,a
        ld a,(de)               ; and in which there is more behind than her
        inc de
        ld iyh,a
        ld b,6
.ccell: ld a,iyh
        add a,a
        ld iyh,a
        sbc a,a
        ld iyl,a
        sla c
        jr nc,.none
        exx
        ld (hl),c
        exx
        push hl
        push bc
        ld bc,32
        REPT 8
        ld a,(hl)
        and iyl
        ex de,hl
        or (hl)
        ex de,hl
        ld (hl),a
        inc de
        add hl,bc
        ENDR
        pop bc
        pop hl
.none:  inc l
        exx
        inc hl
        exx
        djnz .ccell
        pop hl
        inc h
        exx
        add hl,de
        exx
        pop bc
        djnz .crow
        ld a,B_HYMN
        jp setbank

; HL = her place in BG, and of that in ABASE.
.block: ld a,(frow)
        add a,high BG
        ld h,a
        ld a,(fcol)
        ld l,a
        ret
.inks:  ld a,(frow)
        rrca
        rrca
        rrca
        ld h,a
        and $E0
        or l
        ld l,a
        ld a,h
        and 3
        add a,high ABASE
        ld h,a
        ret
; A rows of 6 from HL, 32 apart, to DE.
.keep:  ld bc,32
        REPT 6
        ldi
        ENDR
        add hl,bc
        dec a
        jr nz,.keep
        ret
; The room as it was, and where she was.
.lift:  call .stays
        call .block
        push hl
        ex de,hl
        ld hl,HIDDEN
        ld a,40
        call .back
        pop hl
        push de
        call .inks
        pop de
        ex de,hl
        ld hl,HIDDEN+240
        ld a,5
.back:  REPT 6
        ldi
        ENDR
        ex de,hl
        ld bc,26
        add hl,bc
        ex de,hl
        dec a
        jr nz,.back
        ret
; Where she was and where she is, to BUF.
.show:  call .area
.r1:    push bc
        ld a,b
        add a,high BG
        ld h,a
        add a,high BUF-high BG
        ld d,a
        ld a,(.col)
        ld l,a
        ld e,a
        ld b,8
.l1:    push bc
        call .cells
        ld a,(.rest)
        add a,l
        ld l,a
        ld e,a
        jr nc,$+4
        inc h
        inc d
        pop bc
        djnz .l1
        pop bc
        inc b
        dec c
        jr nz,.r1
        ret
; And to the screen, with its colours.
.show2: call .area
.r2:    push bc
        ld a,b
        rrca
        rrca
        rrca
        ld h,a
        and $E0
        ld l,a
        ld a,(.col)
        or l
        ld l,a
        ld e,a
        push de
        ld a,h
        and 3
        add a,high ABASE
        ld h,a
        sub high ABASE-$58
        ld d,a
        push bc
        call .cells
        pop bc
        pop de
        ld a,b
        and $18
        or $40
        ld d,a
        ld a,b
        add a,high BG
        ld h,a
        ld a,(.col)
        ld l,a
        ld b,8
.l2:    push bc
        push de
        call .cells
        pop de
        inc d
        ld a,(.rest)
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        pop bc
        djnz .l2
        pop bc
        inc b
        dec c
        jr nz,.r2
        ret
.cells: jr $+2
.skip   EQU $-1
        REPT 10
        ldi
        ENDR
        ret
; B, C = first row and how many, (.col) the column.
.area:  call renew
        ld a,(.oldc)
        ld b,a
        ld a,(.newc)
        ld c,a
        call .both
        ld a,b
        ld (.col),a
        ld a,c
        add a,6
        sub b
        cp 10                   ; she may go four cells at once
        jr c,$+4
        ld a,10
        ld c,a
        ld a,32
        sub c
        ld (.rest),a
        ld a,10
        sub c
        add a,a
        ld (.skip),a
        ld a,(.oldr)
        ld b,a
        ld a,(.newr)
        ld c,a
        call .both
        ld a,c
        add a,5
        sub b
        ld c,a
        ret
.both:  ld a,b                  ; B the less, C the more
        cp c
        ret c
        ld b,c
        ld c,a
        ret
.stays: ld a,(fcol)
        ld (.oldc),a
        ld a,(frow)
        ld (.oldr),a
        ret
.oldc:  db 0
.oldr:  db 0
.newc:  db 0
.newr:  db 0
.rest:  db 0
