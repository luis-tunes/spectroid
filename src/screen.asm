; The screen: what changed goes there ahead of the beam, and sprites into BUF.

; HL = screen address of row A.
scraddr:
        ld l,a
        and 7
        ld h,a
        ld a,l
        and $C0
        rrca
        rrca
        rrca
        or h
        or $40
        ld h,a
        ld a,l
        add a,a
        add a,a
        and $E0
        ld l,a
        ret

; Copy what changed from BUF to the screen, colours included.
present:
        ld ix,hero
        ld b,NOBJ
.un:    ld a,(ix+STILL)
        or a
        jr nz,.kept
        ld a,(ix+OLD+4)
        or a
        call nz,uncolour
.kept:
        ld de,OBJ
        add ix,de
        djnz .un
        ld ix,hero
        ld b,NOBJ
.next:  push bc
        ld a,(ix+STILL)
        or a
        jr nz,.ink
        ld a,(ix+OLD+2)
        or a
        jr z,.cur
        cp (ix+CUR+2)           ; same shape, same column: one tall box
        jr nz,.two
        ld b,a
        ld a,(ix+OLD)
        cp (ix+CUR)
        jr nz,.two
        ld a,(ix+CUR+1)
        ld h,(ix+OLD+1)
        sub h
        jr z,.level
        jr nc,.lower
        neg
        ld h,(ix+CUR+1)
.lower: cp 12
        jr nc,.two
        add a,b
        ld l,(ix+CUR)
        ld c,(ix+CUR+3)
        call blit
        jr .ink
.level: ld a,(ix+OLD+7)         ; the very same picture needs no copy
        cp (ix+CUR+7)
        jr z,.ink
        xor a
        jr .lower
.two:   ld a,(ix+OLD+2)
        ld h,(ix+OLD+1)
        ld l,(ix+OLD)
        ld c,(ix+OLD+3)
        call blit
.cur:   ld a,(ix+CUR+2)
        or a
        jr z,.done
        ld h,(ix+CUR+1)
        ld l,(ix+CUR)
        ld c,(ix+CUR+3)
        call blit
.ink:   ld a,(ix+CUR+4)
        or a
        call nz,colour
.done:  pop bc
        ld de,OBJ
        add ix,de
        djnz .next
        ret

; Copy a box: A height, H row, L column, C width 2 or 4.
blit:   ld b,a
        ld a,h
        ld e,l
        push hl
        call scraddr
        ld a,l
        or e
        ld e,a
        ld d,h
        pop hl
        ld a,h                  ; HL = BUF + row*32 + col
        rrca
        rrca
        rrca
        ld h,a
        and $E0
        or l
        ld l,a
        ld a,h
        and $1F
        or high BUF
        ld h,a
        push ix
        ld ixl,e
        bit 2,c
        ld c,b                  ; BC = bytes to go but the last column, which
        ld a,b                  ; must not take E past column 31
        ld b,0
        jr z,.r2
        add a,a
        add a,c
        ld c,a
.r4:    ldi
        ldi
        ldi
        ld a,(hl)               ; the flags are still those of ldi
        ld (de),a
        jp po,.out
        ld e,ixl
        ld a,l
        add a,29
        ld l,a
        jp nc,$+4
        inc h
        inc d
        ld a,d
        and 7
        jp nz,.r4
        call .down
        jr .r4
.r2:    ldi
        ld a,(hl)
        ld (de),a
        jp po,.out
        ld e,ixl
        ld a,l
        add a,31
        ld l,a
        jr nc,$+3
        inc h
        inc d
        ld a,d
        and 7
        jr nz,.r2
        call .down
        jr .r2
.out:   pop ix
        ret
.down:  ld a,e                  ; next row of cells
        add a,32
        ld e,a
        ld ixl,a
        ret c
        ld a,d
        sub 8
        ld d,a
        ret

; HL = colour cell of a box, C = cell rows. In: H row, L col, A height.
; The hero lights only the cells it mostly fills, so a ledge over her keeps its colour.
cellbox:
        cp TALL
        jr nz,.all
        ld a,ixl                ; a statue, four lines of a cell; she, one more
        cp low hero
        ld a,3
        jr nz,$+3
        inc a
        add a,h
        and $F8
        ld c,a
        ld a,h
        add a,TALL+4
        and $F8
        ld h,c
        sub c
.all:
        ld c,a
        ld a,h
        and 7
        add a,c
        add a,7
        rrca
        rrca
        rrca
        and 31
        ld c,a
        ld a,h
        rlca
        rlca
        ld h,a
        and $E0
        or l
        ld l,a
        ld a,h
        and 3
        or $58
        ld h,a
        ret

uncolour:
        push bc
        ld a,(ix+OLD+2)
        ld h,(ix+OLD+1)
        ld l,(ix+OLD+5)
        call cellbox
        ld a,(ix+OLD+6)
        ld b,a
.row:   push bc
        push hl
        ld d,h
        ld e,l
        ld a,h
        add a,high ABASE-$58
        ld h,a
        ld c,b
        ld b,0
        ldir
        pop hl
        ld de,32
        add hl,de
        pop bc
        dec c
        jr nz,.row
        pop bc
        ret

colour: call .box
.at:    ld a,(tide)
        or a
        jr nz,.sea
        ld a,(ix+CUR+4)
        ld b,(ix+CUR+6)
        ld de,32
.row:   push hl
        push bc
.x:     ld (hl),a
        inc l
        djnz .x
        pop bc
        pop hl
        add hl,de
        dec c
        jr nz,.row
        ret

; Under the sea the paper is blue.
.sea:   push hl
        push bc
        ld a,h                  ; the row
        and 3
        ld d,a
        ld a,l
        and $E0
        or d
        rlca
        rlca
        rlca
        ld d,a
        ld a,(tide)
        dec a
        cp d
        ld a,(ix+CUR+4)
        jr nc,.dry
        and 7
        or $0C
.dry:   ld b,(ix+CUR+6)
.w:     ld (hl),a
        inc l
        djnz .w
        pop bc
        pop hl
        ld de,32
        add hl,de
        dec c
        jr nz,.sea
        ret

.box:   ld a,(ix+CUR+2)
        ld h,(ix+CUR+1)
        ld l,(ix+CUR+5)
        jp cellbox

; Erase every sprite that moved from BUF, then draw it again.
render: ld ix,hero
        ld b,NOBJ
.wipe:  push bc
        ld (ix+STILL),0
        ld a,(ix+CUR+2)
        or a
        jr nz,.drawn
        or (ix+OLD+2)
        jr z,.gone
        jr .moved
.drawn: ld a,(ix+Y)             ; would it be drawn just as it is?
        cp (ix+CUR+1)
        jr nz,.moved
        ld a,(ix+X)
        rrca
        rrca
        rrca
        ld e,a
        and 31
        cp (ix+CUR)
        jr nz,.moved
        ld a,e
        and $C0
        xor (ix+SPR)
        cp (ix+CUR+7)
        jr nz,.moved
        ld a,(ix+ALIVE)
        or a
        call nz,alone
        ld a,(ix+STILL)
        or a
        jr nz,.gone
.moved:
        push ix
        pop hl
        ld de,CUR
        add hl,de
        ld d,h
        ld e,l
        inc de
        inc de
        inc de
        inc de
        inc de
        inc de
        inc de
        inc de
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ld a,(ix+OLD+2)
        or a
        call nz,erase
.gone:  pop bc
        ld de,OBJ
        add ix,de
        djnz .wipe
        ld ix,hero+OBJ*(NOBJ-1)
        ld b,NOBJ
.draw:  push bc
        ld a,(ix+STILL)
        or a
        ld a,(ix+INK)
        jr nz,.same
        ld (ix+CUR+2),0
        ld (ix+CUR+4),0
        ld a,(ix+ALIVE)
        or a
        jr z,.on
        cp 10                   ; the images of a dash take turns
        jr nz,.see
        ld a,(clock)
        add a,b
        rra
        jr c,.on
.see:   call draw
        jr .on
.same:  ld (ix+CUR+4),a
.on:    pop bc
        ld de,-OBJ
        add ix,de
        djnz .draw
        ret

; The room was painted over: nothing is still.
renew:  ld hl,hero+CUR+7
        ld de,OBJ
        ld b,NOBJ
.l:     ld (hl),254             ; data.py keeps this from being a picture
        add hl,de
        djnz .l
        ret

; IX, number B, is still if no other object is near, where it was or will be.
alone:  ld a,(lair)
        cp FIRST                ; who wears another knows better
        jr nz,.all
        ld a,B_HYMN
        call setbank
        jp first.alone
.all:   ld h,b
        ld l,NOBJ
        ld d,(ix+X)
        ld e,(ix+Y)
        ld iy,hero
        ld bc,OBJ
.next:  ld a,l
        cp h
        jr z,.far
        ld a,(iy+ALIVE)
        or a
        jr z,.was
        ld a,(iy+X)
        sub d
        jr nc,.east
        neg
        cp 24                   ; two columns do not reach so far
        jr c,.level
        bit 2,(iy+CUR+3)
        jr z,.was
.east:  cp 39
        jr nc,.was
.level: ld a,(iy+Y)
        sub e
        jr nc,$+4
        neg
.tall   EQU $+1
        cp TALL
        ret c
.was:   ld a,(iy+CUR+2)
        or a
        jr z,.far
        ld a,(iy+CUR)
        add a,a
        add a,a
        add a,a
        sub d
        jr nc,.east2
        neg
        cp 24
        jr c,.level2
        bit 2,(iy+CUR+3)
        jr z,.far
.east2: cp 39
        jr nc,.far
.level2:
        ld a,(iy+CUR+1)
        sub e
        jr nc,$+4
        neg
.tall2  EQU $+1
        cp TALL
        ret c
.far:   add iy,bc
        dec l
        jr nz,.next
        ld (ix+STILL),1
        ret

erase:  ld b,a
        ld a,(ix+OLD+1)
        rrca
        rrca
        rrca
        ld h,a
        and $E0
        or (ix+OLD)
        ld l,a
        ld e,a
        ld a,h
        and $1F
        ld h,a
        or high BUF
        ld d,a
        ld a,h
        or high BG
        ld h,a
        ld a,(ix+OLD+3)
        cp 4
        ld a,b
        jr nz,.two
        add a,a
        add a,b
        ld c,a
        ld b,0
        jr .in4
.r4:    ld a,l
        add a,29
        ld l,a
        ld e,a
        jp nc,.in4
        inc h
        inc d
.in4:   ldi
        ldi
        ldi
        ld a,(hl)
        ld (de),a
        jp pe,.r4
        ret
.two:   ld c,a
        ld b,0
        jr .in2
.r2:    ld a,l
        add a,31
        ld l,a
        ld e,a
        jr nc,.in2
        inc h
        inc d
.in2:   ldi
        ld a,(hl)
        ld (de),a
        jp pe,.r2
        ret

; Draw object IX into BUF. Sprites hold keep-mask, pixels; four shifts.
draw:   ld a,(ix+SPR)           ; five bytes a picture
        cp 255
        ret z
        ld l,a
        ld h,0
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,de
        ld de,sprites
        add hl,de
        ld a,(hl)
        inc hl
        call setbank
        ld b,(hl)               ; height
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld c,(hl)               ; see FORMATS
        ld (ix+CUR+2),b
        ld a,(ix+INK)
        ld (ix+CUR+4),a
        ld a,(ix+X)             ; the column, and the picture with its shift
        ld l,a
        rrca
        rrca
        rrca
        ld h,a
        and $C0
        xor (ix+SPR)
        ld (ix+CUR+7),a
        ld a,h
        and 31
        ld (ix+CUR),a
        ld (ix+CUR+5),a
        ld (ix+CUR+3),2
        ld (ix+CUR+6),2
        bit 4,c
        jr nz,.data
        ld (ix+CUR+3),4
        ld (ix+CUR+6),3
        ld a,l
        and 6
        bit 5,c                 ; the hero: two columns, and of the three she
        jr z,.wide              ; can be in, those she faces
        dec (ix+CUR+6)
        or a
        jr nz,.in
        bit 6,c
        jr nz,.data
.in:    inc (ix+CUR+5)
        jr .data
.wide:  add a,4
        bit 7,c
        jr z,$+4
        sub 2
        and 8
        jr z,.data
        inc (ix+CUR+5)
.data:  ld a,l                  ; past the shifts before this one
        rrca
        bit 7,c
        jr z,$+4
        neg                     ; the mirror of 2 is 6
        and 3
        jr z,.at
        push bc
        ex de,hl
        ld e,b
        sla e
        ld d,0
        ld b,a
        bit 4,c
        jr nz,.thin
.sh:    add hl,de
        add hl,de
        add hl,de
        rrc c
        jr nc,$+3
        add hl,de
        djnz .sh
        ld a,c
        ex de,hl
        pop bc
        res 0,c                 ; bit 0 is now that of this shift
        and 1
        or c
        ld c,a
        jr .at
.thin:  add hl,de
        add hl,de
        djnz .thin
        ex de,hl
        pop bc
.at:    ld a,(ix+Y)
        ld (ix+CUR+1),a
        ld a,ixl
        cp low hero
        jr nz,.high
        ld a,(squat)            ; the hero sinks on bent knees
        or a
        jr z,.high
        push de
        push bc
        ld h,a
        ld a,(clock)            ; never the number of the frame before, nor of a
        rrca                    ; picture: see renew
        rrca
        and $40
        or $3E
        ld (ix+CUR+7),a
        ld a,(ix+Y)
        add a,h
        ld b,KNEES
        call .part
        pop bc
        pop de
        ld a,(squat)            ; what is below, less the rows that are lost
        add a,KNEES
        ld l,a
        ld a,TALL
        sub l
        ld b,a
        ld a,l
        add a,a
        ld h,a
        add a,h
        add a,h
        bit 0,c                 ; two bytes a column, three columns or four
        jr z,$+3
        add a,h
        add a,e
        ld e,a
        jr nc,$+3
        inc d
        ld a,(ix+Y)
        add a,l
        jr .part
.high:  ld a,(ix+ALIVE)         ; who comes apart loses rows, the upper first
        cp DEAD
        ld a,(ix+Y)
        jr nz,.part
        ld l,(ix+LIFE)
        ld a,b
        sub l
        ret z
        ret c
        ld b,a
        ld (ix+CUR+2),a
        ld h,0
        add hl,hl
        ex de,hl
        add hl,de
        add hl,de
        add hl,de
        bit 0,c
        jr z,$+3
        add hl,de
        ex de,hl
        ld a,(ix+Y)
.part:  rrca
        rrca
        rrca
        ld h,a
        and $E0
        or (ix+CUR)
        ld l,a
        ld a,h
        and $1F
        or high BUF
        ld h,a
        ld a,(ix+X)
        and 6
        bit 7,c
        jr nz,.mirror
        bit 4,c
        jp nz,.two
        bit 0,c
        jr nz,.four
        cp 4                    ; three: the first or the last
        jr c,$+3
        inc l
        ex de,hl
.r3:    REPT 2
        ld a,(de)
        and (hl)
        inc l
        or (hl)
        inc hl
        ld (de),a
        inc e
        ENDR
        ld a,(de)
        and (hl)
        inc l
        or (hl)
        inc hl
        ld (de),a
        ld a,e
        add a,30
        ld e,a
        jr nc,$+3
        inc d
        djnz .r3
        ret
.four:  ex de,hl                ; sprites start on an even address
.r4:    REPT 3
        ld a,(de)
        and (hl)
        inc l
        or (hl)
        inc hl
        ld (de),a
        inc e
        ENDR
        ld a,(de)
        and (hl)
        inc l
        or (hl)
        inc hl
        ld (de),a
        ld a,e
        add a,29
        ld e,a
        jr nc,$+3
        inc d
        djnz .r4
        ret
.two:   ex de,hl
.r2:    ld a,(de)
        and (hl)
        inc l
        or (hl)
        inc hl
        ld (de),a
        inc e
        ld a,(de)
        and (hl)
        inc l
        or (hl)
        inc hl
        ld (de),a
        ld a,e
        add a,31
        ld e,a
        jr nc,$+3
        inc d
        djnz .r2
        ret

; The other way round: columns from the right, every byte through rev.
.mirror:
        push ix
        ld ixl,b
        ld b,a
        bit 4,c
        jr z,.big
        add a,$FF               ; a column more unless the shift is 0
        ld a,l
        adc a,0
        ld l,a
        ld a,34
        ld bc,.m2
        jr .turn
.big:   inc l
        inc l
        bit 0,c
        jr z,.three
        inc l
        ld a,36
        ld bc,.m4
        jr .turn
.three: ld a,b
        cp 6
        jr nz,$+3
        inc l
        ld a,35
        ld bc,.m3
.turn:  ld (.step),a
        ld (.again),bc
        push bc
        ld b,h
        ld c,l
        ld h,high rev
        ret
        MACRO TURNED            ; DE the picture, BC where to, H the table
        ld a,(de)
        ld l,a
        inc e
        ld a,(bc)
        and (hl)
        ex de,hl
        ld e,(hl)
        inc hl
        ex de,hl
        or (hl)
        ld (bc),a
        dec bc
        ENDM
.m4:    TURNED
.m3:    TURNED
.m2:    TURNED
        TURNED
.step   EQU $+1
        ld a,0
        add a,c
        ld c,a
        jr nc,$+3
        inc b
        dec ixl
.again  EQU $+1
        jp nz,0
        pop ix
        ret

; Call HL in the bank of moves.asm, and come back to the bank of the caller.
moves:  ld a,(bank)
        push af
        ld a,B_MOVES
        call afar.to
        pop af
        jr setbank

; Go on at HL, in the far bank, B_FAR.
walk:   ld hl,player            ; for what runs in the other bank
        call swift
        ld a,B_FAR
        jp setbank
swift:  ld a,B_FOES
        jr afar.to
afar:   ld a,B_FAR
.to:    call setbank
        jp (hl)

setbank:
        ld (bank),a
        push bc
        or $10
        ld bc,$7FFD
        out (c),a
        pop bc
        ret
