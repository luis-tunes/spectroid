; Lays stone over the solid cells of the clean room, wears its edges, colours it.
; In:  A        the room's number: where in the picture it starts
;      TEX      1024 bytes of stone, 16 columns of 64 lines
;      TEX+1024 128 bytes of what lies on top, 16 cells; then ink of stone, ink of top
;      PIX ATT CEL as in the room. Uses TEX to TEX+$1340. Spoils all but the shadows.
; build() in rock.py does the same and says what must come out.
TEX	equ $A000
MAP	equ $AD00		; how deep in stone each cell is, 64 a row, with a hem
PIX	equ $6000
ATT	equ $7600
CEL	equ $7900

rock	ld c,a			; ox = 5n mod 16, oy = 3n mod 8
	add a,a
	add a,c
	and 7
	ld (roy),a
	ld a,c
	add a,a
	add a,a
	add a,c
	and 15
	ld (rox),a

	ld hl,CEL		; stone is 1, all else 0
	ld de,MAP+65
	ld c,22
.row	ld b,32
.cell	ld a,(hl)
	inc hl
	dec a
	jr z,.one
	ld a,1
.one	xor 1
	ld (de),a
	inc de
	djnz .cell
	ex de,hl
	ld a,32
	add a,l
	ld l,a
	jr nc,.nc
	inc h
.nc	ex de,hl
	dec c
	jr nz,.row
	call hem
	ld c,1			; stone among stone is 2, among that 3
	call sink
	call hem
	ld c,2
	call sink

	ld de,PIX
	ld c,0
column	ld a,(rox)
	add a,c
	and 15
	ld l,a
	add a,a
	add a,a
	add a,a
	ld (rcap),a
	ld a,l
	rrca
	rrca
	ld h,a
	and $C0
	ld l,a
	ld a,h
	and 3
	or TEX>>8
	ld h,a
	ld (rcol),hl
	ld b,0
	ld ix,ATT
	add ix,bc		; b is 0
	ld iy,MAP+65
	add iy,bc
cell	ld a,(iy+0)
	or a
	jp z,air
	push bc
	ld c,a
	ld a,(iy-64)
	or a
	jr z,.top
	ld a,(roy)
	add a,b
	and 7
	add a,a
	add a,a
	add a,a
	ld hl,(rcol)
	or l
	ld l,a
	ld a,c			; ink, bright near the air
	cp 3
	ld a,(TEX+1152)
	jr nc,.dim
	or 64
.dim	ld (ix+0),a
	ld a,c
	add a,a
	add a,a
	add a,a
	add a,low(shade-8)
	ld c,a
	ld b,high(shade)
	dup 8
	ld a,(bc)
	and (hl)
	ld (de),a
	inc c
	inc l
	inc de
	edup
	jr .worn
.top	ld a,(TEX+1153)
	or 64
	ld (ix+0),a
	ld a,(rcap)
	ld l,a
	ld h,high(TEX+1024)
	dup 8
	ldi
	edup
.worn	pop bc
	ld a,(iy-1)
	or a
	jr nz,.r
	ld a,b
	ld hl,left
	call wear
	ld a,b
	ld hl,rim
	call wear.or
.r	ld a,(iy+1)
	or a
	jr nz,.d
	ld a,b
	ld hl,right
	call wear
.d	ld a,(iy+64)
	or a
	jr nz,next
	ld a,c
	ld hl,down
	call wear
	jr next
air	push bc
	push ix
	pop hl
	inc h			; the cell, $300 after its colour
	inc h
	inc h
	ld a,(hl)
	cp 2
	jr nz,.none
	ld a,(TEX+1152)		; a ledge is five lines of what lies on top
	or 64
	ld (ix+0),a
	ld a,(rcap)
	ld l,a
	ld h,high(TEX+1024)
	dup 5
	ldi
	edup
	xor a
	dup 3
	ld (de),a
	inc de
	edup
	pop bc
	jr next
.none	ld hl,8
	add hl,de
	ex de,hl
	pop bc
next	push de
	ld de,64
	add iy,de
	ld e,32
	add ix,de
	pop de
	inc b
	ld a,b
	cp 22
	jp c,cell
	inc c
	ld a,c
	cp 32
	jp c,column
	ret

; Mask the 8 lines before DE with table HL, its second half if A is odd.
wear	rrca
	jr nc,.a
	ld a,8
	add a,l
	ld l,a
.a	push de
	ex de,hl
	push bc
	ld bc,-8
	add hl,bc
	pop bc
	dup 8
	ld a,(de)
	and (hl)
	ld (hl),a
	inc hl
	inc e
	edup
	pop de
	ret
.or	rrca
	jr nc,.b
	ld a,8
	add a,l
	ld l,a
.b	push de
	ex de,hl
	push bc
	ld bc,-8
	add hl,bc
	pop bc
	dup 8
	ld a,(de)
	or (hl)
	ld (hl),a
	inc hl
	inc e
	edup
	pop de
	ret

; What is past the room's edge is like the edge.
hem	ld hl,MAP+64
	ld de,33
	ld b,22
.row	inc l
	ld a,(hl)
	dec l
	ld (hl),a
	add hl,de
	dec l
	ld a,(hl)
	inc l
	ld (hl),a
	ld a,31
	add a,l
	ld l,a
	jr nc,.nc
	inc h
.nc	djnz .row
	ld hl,MAP+64
	ld de,MAP
	ld bc,34
	ldir
	ld hl,MAP+22*64
	ld de,MAP+23*64
	ld c,34
	ldir
	ret

; Cells of at least C with no neighbour under C become C+1.
sink	ld iy,MAP+65
	ld e,22
.row	ld b,32
.cell	ld a,(iy+0)
	cp c
	jr c,.no
	ld a,(iy-65)
	cp c
	jr c,.no
	ld a,(iy-64)
	cp c
	jr c,.no
	ld a,(iy-63)
	cp c
	jr c,.no
	ld a,(iy-1)
	cp c
	jr c,.no
	ld a,(iy+1)
	cp c
	jr c,.no
	ld a,(iy+63)
	cp c
	jr c,.no
	ld a,(iy+64)
	cp c
	jr c,.no
	ld a,(iy+65)
	cp c
	jr c,.no
	inc (iy+0)
.no	inc iy
	djnz .cell
	ld d,b
	push de
	ld e,32
	add iy,de
	pop de
	dec e
	jr nz,.row
	ret

rox	db 0
roy	db 0
rcap	db 0
rcol	dw 0
	align 128
	include "wear.inc"
