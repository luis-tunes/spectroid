; The counterweight.
; A block of 6 by 2 cells, at rest over row 18. It moves in the clean room
; itself, and what it hides waits in PRINT, 16 lines apart on the same slot.
SHAFT   EQU 13                  ; its first column
REST    EQU 128                 ; its top, at rest
LEAN    EQU 10                  ; held this long it goes, so a look or a shot does not start it
PRINT   EQU $5B28               ; the printer's buffer, the rest of it
FACE    EQU PRINT               ; the block, 16 lines of 6
UNDER   EQU FACE+96             ; what it hides
FACEC   EQU UNDER+96            ; and their colours
UNDERC  EQU FACEC+12

; Every frame in a room that has it. ride is not 0 on return if it moves.
lift:   ld ix,hero
        ld a,(ride)
        or a
        jp nz,.on
        ld hl,lean
        ld b,(hl)
        ld (hl),a
        ld hl,(air)             ; she stands on it, and holds up or down
        ld a,(stun)
        or l
        ret nz
        ld a,(ix+Y)
        cp REST-28
        ret nz
        ld a,(ix+X)
        sub SHAFT*8-8
        cp 41
        ret nc
        ld a,(named)            ; which way it goes, while nothing else is said
        or a
        jr nz,.said
        push bc
        ld a,(weight)
        and 3
        ld b,a
        ld hl,tlift-17
        ld de,17
.which: add hl,de
        djnz .which
        ex de,hl
        call tell
        pop bc
.said:  ld a,(pad)              ; no walking
        and 3
        ld hl,gun               ; no shooting: then she only aims
        or (hl)
        ret nz
        ld a,(aim)
        ld hl,weight
        and (hl)
        ret z
        ld c,a
        inc b
        ld a,b
        ld (lean),a
        cp LEAN
        ret c
        xor a
        ld (lean),a
        ld a,c
        rra
        ld a,-2
        jr c,$+4
        ld a,2
        ld (ride),a
        ld a,REST
        ld (deck),a
        call take
        xor a
        ld (pace),a
        ld (part),a
        ld (stride),a
        ld (ix+SPR),S_IDLE
        ld a,(face)
        rla
        jr nc,$+6
        ld (ix+SPR),S_IDLE_L
        ld a,(flee)             ; from the deep, with the sea under her
        and 4
        jr z,.creak
        ld a,(weight)
        dec a
        jr nz,.creak
        ld a,B_RISE
        ld hl,T_RISE
        call play
.creak: ld hl,sfxdoor
        jp sound

.on:    call .show
        ld hl,weight
        ld a,(deck)
        cp REST
        jr nz,.move
        bit 7,(hl)
        jr z,.move
        res 7,(hl)              ; there
        xor a
        ld (ride),a
        ld (ix+VY+1),a
        ld a,REST/8
        call acell
        ld a,ROCK
        call cells
        ld a,(ix+X)
        ld (backx),a
        ld a,(ix+Y)
        ld (backy),a
        ld hl,sfxland
        call sound
        ld a,3                  ; it stops, and her knees take it
        ld (squat),a
        jp puff

.move:  ld a,(flee)
        and 4
        jr z,.away
        ld a,(clock)            ; the sea is slow
        rra
        ret c
        ld a,(deck)
        rra
        rra
        rra
        and 31
        add a,4
        call drown
.away:  ld a,(ride)
        ld (ix+VY+1),a          ; leave asks which way
        add a,(ix+Y)
        ld (ix+Y),a
        jp z,leave
        cp 148
        jp z,leave
        ld a,(deck)
        ld c,a
        ld hl,ride
        add a,(hl)
        ld (deck),a
        ld b,a
        bit 7,(hl)
        jr nz,.up
        ld b,c                  ; B leaves, C is hidden
        ld a,c
        add a,16
        ld c,a
        jr .swap
.up:    ld c,a
        add a,16
        ld b,a
.swap:  call swap
        inc b
        inc c
        call swap
        ld a,(deck)             ; and the colours, a row at a time
        call middle
        ld b,a
        ld a,(deck)
        ld hl,ride
        sub (hl)
        call middle
        cp b
        jr z,.same
        jr c,.sink
        inc a                   ; up: the lower row leaves
        ld c,b
        ld b,a
        jr $+5
.sink:  inc b
        ld c,b
        ld b,a
        call swapc
.same:  call slab
        ld a,(deck)             ; to BUF, with the two lines it left
        sub 2
        ld b,20
.line:  cp 176
        ret nc
        push af
        push bc
        call lineat
        ld d,h
        ld e,l
        ld a,h
        add a,high BUF-high BG
        ld d,a
        ld bc,6
        ldir
        pop bc
        pop af
        inc a
        djnz .line
        ret

; What was drawn in the frame before goes on the screen, with the hero.
.show:  ld a,(deck)
        sub 2
        ld h,a
        ld a,176
        sub h
        jr z,.tints
        jr c,.tints
        cp 20
        jr c,$+4
        ld a,20
        ld l,SHAFT
        ld c,4
        push af
        push hl
        call blit
        pop hl
        pop af
        ld l,SHAFT+4
        ld c,2
        call blit
.tints: ld a,(deck)
        call middle
        dec a
        ld b,4
.tint:  cp 22
        jr nc,.hero
        push af
        push bc
        call acolour
        ld d,h
        ld e,l
        ld a,h
        sub high ABASE-$58
        ld d,a
        ld bc,6
        ldir
        pop bc
        pop af
        inc a
        djnz .tint
.hero:  ld a,(ix+CUR+4)
        or a
        jp nz,colour
        ret

; The sea is in row A.
drown:  cp 22
        ret nc
        ld de,ABASE
        call .row
        ld de,$5800
.row:   call by32
        ld b,32
.cell:  ld (hl),$0D
        inc hl
        djnz .cell
        ret

; Zero flag clear if the sea lifts her through a room that has no counterweight.
; HL = the one after it.
passing:
        ld a,(flee)
        and 4
        ret z
        ld a,(ride)
        or a
        ret z
        ld a,(where)
        ld hl,climb
        ld bc,CLIMB
        cpir
        ld a,1
        jr z,.yes
        dec a
.yes:   or a
        ret
; Before the stone is laid there: the way through it.
gap:    call passing
        ret z
        ld hl,CELL+SHAFT
        ld c,22
.row:   ld b,6
.cell:  ld a,(hl)
        or a
        jr z,.no
        cp HOT
        jr z,.no
        ld (hl),0
        ld de,ABASE-CELL
        ex de,hl
        add hl,de
        ld (hl),$47
        ld a,22                 ; and what was drawn, a ledge or a lid
        sub c
        add a,high BG
        ld h,a
        ld a,e
        and 31
        ld l,a
        push de
        push bc
        ld de,32
        ld b,8
.wipe:  ld (hl),d
        add hl,de
        djnz .wipe
        pop bc
        pop hl
.no:    inc hl
        djnz .cell
        ld de,26
        add hl,de
        dec c
        jr nz,.row
        ret
; The things are in their place. Once she has answered nothing bites any more.
settled:
        ld a,M_RISE
        call marked
        jr z,.in
        ld ix,foe0
        ld de,OBJ
        ld bc,4*256
.foe:   ld a,(ix+ALIVE)
        cp STATUE
        jr z,$+5
        ld (ix+ALIVE),c
        add ix,de
        djnz .foe
        ld a,c
        ld (lair),a
.in:    ld a,(ride)
        or a
        ret z
        call passing
        jr z,.home
        ld a,(hl)
        ld (pit),a
        ld a,1
        ld (weight),a
        xor a
        ld (item+ALIVE),a
        call board.in
        jr $+5
.home:  call board
        ld a,(flee)             ; up, and up, as far as it goes
        and 4
        ret z
        ld a,(ride)
        rla
        ret nc
        ld hl,weight
        bit 0,(hl)
        ret z
        res 7,(hl)
        ret

; The room is laid, and she rides in from above or below.
board:  call take
        ld b,16                 ; nothing where it will rest
        ld a,REST
.wipe:  push af
        push bc
        call lineat
        xor a
        call six
        pop bc
        pop af
        inc a
        djnz .wipe
        ld a,REST/8
        call acolour
        ld a,$47
        call cells
.in:    ld ix,hero
        xor a
        ld (ix+VY),a
        ld (ix+VY+1),a
        ld (air),a
        ld hl,weight
        set 7,(hl)
        ld a,(ride)
        rla
        ld a,0
        jr nc,$+4
        ld a,146
        ld (ix+Y),a
        add a,28
        ld (deck),a
        ld c,a                  ; hide what is there
        ld b,16
.hide:  push bc
        ld b,255
        call swap
        pop bc
        inc c
        djnz .hide
        ld a,(deck)
        call middle
        ld c,a
        ld b,255
        call swapc
        inc c
        ld b,255
        call swapc

; The block, where deck says.
slab:   ld a,(deck)
        ld de,FACE
        ld b,16
.line:  cp 176
        jr nc,.tint
        push af
        push bc
        push de
        call lineat
        pop de
        ex de,hl
        ld bc,6
        ldir
        ex de,hl
        pop bc
        pop af
        inc a
        djnz .line
.tint:  ld a,(deck)
        call middle
        ld de,FACEC
        ld b,2
.row:   cp 22
        ret nc
        push af
        push bc
        push de
        call acolour
        pop de
        ex de,hl
        ld bc,6
        ldir
        ex de,hl
        pop bc
        pop af
        inc a
        djnz .row
        ret

; Keep the block at rest as a picture. Nothing is under it, and its cells empty.
take:   ld a,REST
        ld de,FACE
        ld b,16
.line:  push af
        push bc
        push de
        call lineat
        pop de
        ld bc,6
        ldir
        pop bc
        pop af
        inc a
        djnz .line
        ld hl,UNDER
        ld bc,96*256
.zero:  ld (hl),c
        inc hl
        djnz .zero
        ld a,REST/8
        call acolour
        ld de,FACEC
        ld bc,6
        ldir
        ld bc,26
        add hl,bc
        ld bc,6
        ldir
        ld hl,UNDERC
        ld a,$47
        call six
        call six
        ld a,REST/8
        call acell
        xor a
; Fill two rows of six cells from HL with A.
cells:  call six
        ld de,26
        add hl,de
six:    REPT 6
        ld (hl),a
        inc hl
        ENDR
        ret

; Line B gets back what was hidden there, line C is hidden. Beyond the room is black.
swap:   ld a,c
        and 15
        ld e,a
        add a,a
        add a,e
        add a,a
        ld e,a
        ld d,0
        ld hl,UNDER
        add hl,de
        push hl
        ld a,b
        cp 176
        call c,lineat.from
        pop hl
        ld a,c
        cp 176
        ld a,0
        jr nc,six
        ld a,c
        ex de,hl
        push de
        call lineat
        pop de
.six:   push bc
        ld bc,6
        ldir
        pop bc
        ret

; The same with rows of colours.
swapc:  ld hl,UNDERC
        bit 0,c
        jr z,$+5
        ld hl,UNDERC+6
        push hl
        ld a,b
        cp 22
        call c,acolour.from
        pop de
        ld a,c
        cp 22
        ret nc
        push de
        call acolour
        pop de
        jr swap.six

; HL = the shaft in line A of BG, in row A of ABASE or of CELL.
lineat: ld de,BG+SHAFT
        jr by32
.from:  push hl
        call lineat
        jr acolour.to
acell:  ld de,CELL+SHAFT
        jr by32
acolour: ld de,ABASE+SHAFT
by32:   ld l,a
        ld h,0
        REPT 5
        add hl,hl
        ENDR
        add hl,de
        ret
acolour.from:
        push hl
        call acolour
acolour.to:
        pop de
        ex de,hl
        jr swap.six

; The row of cells that a block at line A mostly fills.
middle: add a,4
        rrca
        rrca
        rrca
        and 31
        ret
