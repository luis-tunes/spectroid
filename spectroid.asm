; SPECTROID. A descent for the ZX Spectrum 128K, 50 frames a second.
;
; Every room is one painted screen, unpacked on entry.
; BG    the clean room.   BUF  the room with sprites.
; Each frame: copy last frame's changes to the screen ahead of the beam,
; run the game, erase from BG, draw into BUF. Music runs on the interrupt.

        DEVICE ZXSPECTRUM128
BG      EQU $6000               ; 176 rows of 32
ABASE   EQU $7600               ; the room's colours
CELL    EQU $7900               ; what each cell is made of
THINGS  EQU CELL+704
TABLES  EQU $7C00
BUF     EQU $A000
GRAV    EQU $0040               ; rising
FALL    EQU $0060               ; heavier on the way down
LEAP    EQU -$0500
KICK    EQU 32                  ; walking, in 32nds of a pixel a frame
FAST    EQU 64
RUN     EQU 8                   ; gained a frame on the ground
STEER   EQU 12                  ; and in the air
STOP    EQU 16                  ; lost with no key held
DRIFT   EQU 8

EMPTY   EQU 0                   ; cells
ROCK    EQU 1
BARRIER EQU 4
SAVE    EQU 9                   ; places: a lamp to come back to
TOUCH   EQU 10                  ; one that a touch lights
STRIKE  EQU 11                  ; one that a shot lights
LIT     EQU 12                  ; one that is lit
PLACES  EQU 3
STATUE  EQU 13                  ; those that do not bite: stands
MOTH    EQU 14                  ; drifts
WALKER  EQU 15                  ; a statue that walks, and does
PLANK   EQU 2
RDOOR   EQU 3
WALL    EQU 4
LOCK    EQU 8                   ; and above: rock until a mark opens it

OPEN    EQU 63                  ; a thing: cells that go

; object
ALIVE   EQU 0                   ; kind, 0 none
SPR     EQU 1
X       EQU 3                   ; 8.8, this is the whole part
Y       EQU 5
VX      EQU 6
VY      EQU 8
TIME    EQU 10
INK     EQU 11                  ; 0 keeps the colours of the place
CUR     EQU 12                  ; col, row, height, width, ink, ink col, ink width, picture
OLD     EQU 20
LIFE    EQU 28
STILL   EQU 29                  ; needs no drawing
OBJ     EQU 30
NOBJ    EQU 14

        ORG TABLES                 ; what the rooms are made of
        INCLUDE "rooms.inc"
        ASSERT $ <= $8000

        ORG $8000
start:  jp load

begin:  di
        ld sp,$C000
        ld hl,$BE00             ; interrupt table
        ld de,$BE01
        ld bc,256
        ld (hl),$BD
        ldir
        ld a,$C3
        ld ($BDBD),a
        ld hl,isr
        ld ($BDBE),hl
        ld a,$BE
        ld i,a
        im 2
        call stick
        ld a,B_SURFACE
        ld hl,T_SURFACE
        call play
        ei
title:  halt                    ; the loading picture waits for a key
        ld hl,clock
        inc (hl)
        ld a,(beat)             ; short, short, long, dark
        cp 36
        jr nc,.long
        cp 18
        jr c,$+4
        sub 18
        cp 9
        jr .lit
.long:  cp 60
.lit:   ld a,$47
        jr c,$+4
        ld a,$41
        ld hl,$5800+22*32+6
        ld b,20
.blink: ld (hl),a
        inc hl
        djnz .blink
        ld a,(told)
        or a
        ld a,1
        ld (told),a
        ld de,22<<8|6
        ld hl,tstart
        ld b,20
        call z,print
        call input
        ld a,(press)
        or a
        jr z,title
        ld hl,(23672)
        ld a,(clock)
        xor l
        or 1
        ld l,a
        ld (seed),hl

newgame:
        ld hl,vars
        ld de,vars+1
        ld bc,varsend-vars-1
        ld (hl),0
        ldir
        ld a,5
        ld (hp),a
        ld (maxhp),a
        IFDEF LAB
        ld (ammo),a
        ld a,7
        ld (powers),a
        ENDIF
        ld a,1
        ld (face),a
        ld (hero+ALIVE),a
        ld a,$47
        ld (hero+INK),a
        ld a,48
        ld (hero+X),a
        ld a,116
        ld (hero+Y),a
        call cls
        call enter

main:   ld hl,ticks             ; one game frame per interrupt, or late
.sync:  ld a,(hl)
        or a
        jr nz,.go
        halt
        jr .sync
.go:    ld (hl),0
        call present
        call think
        call render
        jr main

; ---------------------------------------------------------------- rooms

; Unpack room (where) and show it.
enter:  ld hl,hero+X            ; where to return after a fall
        ld a,(hl)
        ld (backx),a
        inc hl
        inc hl
        ld a,(hl)
        ld (backy),a
        ld hl,$5800             ; lights out
        ld de,$5801
        ld bc,703
        ld (hl),0
        ldir
        ld hl,hero+OBJ          ; everything but the hero goes
        ld de,hero+OBJ+1
        ld bc,OBJ*(NOBJ-1)-1
        ld (hl),0
        ldir
        ld hl,hero+CUR
        ld b,16
.clean: ld (hl),0
        inc hl
        djnz .clean
        ld a,(where)            ; visited
        call mark
        ld a,(where)            ; record: two packed streams
        ld l,a
        ld h,0
        ld d,h
        ld e,l
        add hl,hl
        add hl,de
        add hl,hl
        ld de,rooms
        add hl,de
        ld a,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ex de,hl
        call setbank
        ld de,BUF
        call dzx0_standard
        pop hl
        ld a,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        call setbank
        ld de,BG                ; colours, cells and things in one
        call dzx0_standard
        ld hl,BG
        ld de,ABASE
        ld bc,704
        ldir
        ld de,CELL
        ld bc,704+64
        ldir
        ld de,BUF               ; columns to rows
        ld hl,BG
        ld bc,32
        ld ixl,c
.col:   push hl
        ld a,22
.down:  ex af,af'
        REPT 8
        ld a,(de)
        inc de
        ld (hl),a
        add hl,bc
        ENDR
        ex af,af'
        dec a
        jr nz,.down
        pop hl
        inc hl
        dec ixl
        jr nz,.col
        call rock
        call things
        call reveal
        call title2
        ld a,(lair)
        or a
        jr z,.calm
        ld a,(dead)
        or a
        jr nz,.calm
        ld a,24
        ld (bosshp),a
        ld hl,150
        ld (sight),hl
        xor a
        ld (fanfare),a
        ld a,B_IDOL
        ld hl,T_IDOL
        jr play
.calm:  ld a,(fanfare)
        or a
        ret nz
; The tune of the zone, unless it plays already.
zone:   ld a,(where)
        call zoneof
        inc hl
        inc hl
        inc hl
        ld c,(hl)               ; its bank
        inc hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld de,(playing)
        or a
        sbc hl,de
        add hl,de
        jr nz,.new
        ld a,(tunebank)         ; same place, another bank?
        xor c
        and 7
        ret z
.new:   ld (playing),hl         ; it comes in on the next pulse
        di
        ld (next),hl
        ld a,c
        or $10
        ld (nextbank),a
        ei
        ret

; Cut to the tune at HL in bank A.
play:   di
        or $10
        ld (tunebank),a
        ld (song),hl
        ld (playing),hl
        xor a
        ld (left),a
        ld (next+1),a
        ld hl,255<<8|95         ; bar 0 begins on the next interrupt
        ld (beat),hl
        ei
        ret

; The clean room to BUF, and on to the screen.
reveal: ld hl,BG
        ld de,BUF
        ld a,176
.line:  call copy32
        dec a
        jr nz,.line
; Whole room from BUF and ABASE to the screen.
paintall:
        ld hl,BUF
        ld c,0
.row:   push bc
        push hl
        ld a,c
        call scraddr
        ex de,hl
        pop hl
        call copy32
        pop bc
        inc c
        ld a,c
        cp 176
        jr nz,.row
        ld hl,ABASE
        ld de,$5800
        ld bc,704
        ldir
        ret

copy32: REPT 32
        ldi
        ENDR
        ret

; HL = what is known of the zone of room A: stone, colour on the map, whether
; its lamps spit, bank and place of its tune. Last come a mark and the zone
; it is like until then.
zoneof: ld hl,themes
        ld e,a
        ld d,0
        add hl,de
        ld a,(hl)
.like:  add a,a
        add a,a
        add a,a
        ld e,a
        ld hl,zones+6
        add hl,de
        ld a,(hl)
        or a
        jr z,.this
        push hl
        call marked
        pop hl
        jr nz,.this
        inc hl
        ld a,(hl)
        ld d,0
        jr .like
.this:  ld de,-6
        add hl,de
        ret

; Lay the zone's rock in every rock cell of BG: a picture of 16 by 8 cells, and
; a strip for the tops. The edges are trimmed; dim cells lose every other dot.
rock:   ld a,B_STONE
        call setbank
        ld a,(where)
        call zoneof
        ld b,(hl)
        inc hl
        inc hl
        ld a,(hl)
        ld (spits),a
        inc b
        ld hl,STONE-1152
        ld de,1152
.zone:  add hl,de
        djnz .zone
        ld (.stone),hl
        ld de,1024
        add hl,de
        ld (.tops),hl
        ld a,(where)            ; each room begins elsewhere in the picture
        ld c,a
        add a,a
        add a,c
        ld (.down),a
        add a,c
        add a,c
        and 15
        ld (.along),a
        ld ix,CELL
        ld b,0                  ; B row, C column
.row:   ld c,0
.cell:  ld a,(ix+0)
        or a
        jp z,.next
        call isrock
        jp nz,.next
        push bc
        ld a,c
.along  EQU $+1
        add a,0
        ld e,a
        and 15
        ld l,a
        ld a,b
        or a
        jr z,.body
        ld a,(ix-32)
        call isrock
        jr z,.body
        ld h,0
.tops   EQU $+1
        ld de,0
        jr .from
.body:  ld a,b
.down   EQU $+1
        add a,0
        bit 4,e                 ; past its side the picture goes on lower
        jr z,.level
        add a,4
.level: and 7
        add a,a
        add a,a
        add a,a
        add a,a
        or l
        ld l,a
        ld h,0
.stone  EQU $+1
        ld de,0
.from:  add hl,hl
        add hl,hl
        add hl,hl
        add hl,de               ; HL = eight bytes of rock
        ld a,b
        add a,high BG
        ld d,a
        ld e,c                  ; DE = the cell in BG
        ld b,255                ; what the sides leave
        ld a,c
        or a
        jr z,.right
        ld a,(ix-1)
        call isrock
        jr z,.right
        res 7,b
.right: ld a,c
        cp 31
        jr z,.lay
        ld a,(ix+1)
        call isrock
        jr z,.lay
        res 0,b
.lay:   ld c,8
.line:  ld a,(hl)
        and b
        ld (de),a
        inc hl
        ld a,e
        add a,32
        ld e,a
        dec c
        jr nz,.line
        pop bc
        push bc
        ld a,b                  ; open below?
        cp 21
        jr z,.dim
        ld a,(ix+32)
        call isrock
        jr z,.dim
        ld a,e
        add a,224
        ld l,a
        ld h,d
        ld (hl),0
.dim:   push ix
        pop hl
        ld bc,ABASE-CELL
        add hl,bc
        bit 6,(hl)
        jr nz,.done
        ex de,hl
        ld de,32
        ld bc,8<<8|$AA
.dots:  ld a,(hl)
        and c
        ld (hl),a
        add hl,de
        rrc c
        djnz .dots
.done:  pop bc
.next:  inc ix
        inc c
        ld a,c
        cp 32
        jp nz,.cell
        inc b
        ld a,b
        cp 22
        jp nz,.row
        ret

; Zero flag set if A is a cell that looks like rock.
isrock: cp ROCK
        ret z
        cp LOCK
        ret

; Clear the way of kind A for good, and show it.
gate:   ld e,a
        ld hl,THINGS
.find:  ld a,(hl)
        cp 255
        ret z
        inc hl
        cp 64
        jr c,.skip
        ld d,a                  ; the mark of what comes next
        jr .find
.skip:  cp OPEN
        ld a,(hl)
        inc hl
        inc hl
        jr nz,.find
        cp e
        jr nz,.find
        ld a,d
; Mark A comes true, and whatever waited for it opens.
fulfil: and 63
        or 64
        ld (.mark),a
        call mark
        ld hl,THINGS
.find:  ld a,(hl)
        cp 255
        jr z,.done
        inc hl
        cp 64
        jr c,.skip
        ld d,a
        jr .find
.skip:  cp OPEN
        jr nz,.other
.mark   EQU $+1
        ld a,0
        cp d
        ld a,(hl)
        push de
        push hl
        call z,clear
        pop hl
        pop de
.other: inc hl
        inc hl
        jr .find
.done:  call renew
        call reveal
        ld hl,sfxdoor
        jp sound

; The place at IY lights up, and its mark comes true.
happen: ld b,(iy+1)
        ld c,(iy+2)
        ld (iy+0),0
        call shine
        ld a,(iy+3)
        call fulfil
        jp zone

; Light the nine cells round B, C.
shine:  ld a,c
        and $F8
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld a,b
        rrca
        rrca
        rrca
        and 31
        ld e,a
        ld d,0
        add hl,de
        ld de,ABASE-33
        add hl,de
        ld de,30
        ld b,3
.row:   ld (hl),$46
        inc hl
        ld (hl),$46
        inc hl
        ld (hl),$46
        add hl,de
        djnz .row
        ret

; Places the hero touches: a lamp to come back to, or one that sets a mark.
touch:  ld a,(spot)             ; none in most rooms
        cp low places
        ret z
        ld iy,places
        ld b,PLACES
.next:  push bc
        ld a,(iy+0)
        cp SAVE
        jr c,.no
        cp STRIKE
        jr nc,.no
        ld a,(iy+1)
        add a,4
        ld b,a
        ld a,(iy+2)
        add a,4
        ld c,a
        call herod
        ld hl,14<<8|20
        call near
        jr c,.yes
.no:    ld de,4
        add iy,de
        pop bc
        djnz .next
        ret
.yes:   pop bc
        ld a,(iy+0)
        cp SAVE
        jr z,.save
        call happen
        jp answer
.save:  ld a,(air)              ; stand there first
        or a
        ret nz
        ld hl,where
        ld a,(camp)
        dec a
        cp (hl)
        ret z
        ld a,(hl)
        inc a
        ld (camp),a
        ld a,(hero+X)
        ld (campx),a
        ld a,(hero+Y)
        ld (campy),a
        ld a,(maxhp)
        ld (hp),a
        ld b,(iy+1)
        ld c,(iy+2)
        call shine
        call renew
        call reveal
        ld hl,sfxitem
        jp sound

; Remove every cell of kind A from CELL, ABASE and BG.
clear:  ld (.kind),a
        ld hl,CELL
        ld bc,0                 ; B row, C column
.cell:  ld a,(hl)
.kind   EQU $+1
        cp 0
        jr nz,.next
        ld (hl),EMPTY
        push hl
        ld de,ABASE-CELL
        add hl,de
        ld (hl),$47
        ld a,b                  ; BG + row*256 + col
        add a,high BG
        ld h,a
        ld l,c
        ld de,32
        push bc
        ld b,8
        xor a
.wipe:  ld (hl),a
        add hl,de
        djnz .wipe
        pop bc
        pop hl
.next:  inc hl
        inc c
        ld a,c
        cp 32
        jr nz,.cell
        ld c,0
        inc b
        ld a,b
        cp 22
        jr nz,.cell
        ret

; Put the room's things in place: kind, x, y. A byte of 64 or more comes before
; one that needs a mark, or with 128, that needs it missing.
things: xor a
        ld (lair),a
        ld (places),a
        ld (places+4),a
        ld (places+8),a
        ld hl,places
        ld (spot),hl
        ld hl,THINGS
        ld ix,foe0
.next:  ld a,(hl)
        cp 255
        ret z
        inc hl
        cp 64
        jr c,.put
        ld c,a
        ld (last),a
        push hl
        call marked
        pop hl
        ld a,c
        jr nz,$+4
        xor 128
        rla
        jr nc,.next
        inc hl                  ; not now
        inc hl
        inc hl
        jr .next
.put:   ld b,(hl)
        inc hl
        ld c,(hl)
        inc hl
        cp OPEN
        jr nz,.live
        push hl
        ld a,b
        call clear
        pop hl
        jr .next
.other: cp STATUE
        jr nc,.foe
        push hl
        cp LIT
        jr z,.lit
        ld hl,(spot)
        ld (hl),a
        inc hl
        ld (hl),b
        inc hl
        ld (hl),c
        inc hl
        ld e,a
        ld a,(last)
        ld (hl),a
        inc hl
        ld (spot),hl
        ld a,e
        cp SAVE
        jr nz,.placed
        ld a,(camp)
        dec a
        ld hl,where
        cp (hl)
        jr nz,.placed
.lit:   call shine
.placed: pop hl
        jp .next
.lair:  ld (lair),a
        jr .next
.live:  cp 1                    ; start
        jr z,.next
        cp 8                    ; idol
        jr z,.lair
        jr nc,.other
        cp 6
        jr nc,.foe
        ld iy,item
        ld (iy+ALIVE),a
        add a,S_WING-2
        ld (iy+SPR),a
        ld a,b
        sub 8
        ld (iy+X),a
        ld (iy+Y),c
        ld (iy+INK),$46
        ld a,(last)             ; to mark when taken
        ld (iy+LIFE),a
        jp .next
.foe:   ld (ix+ALIVE),a
        ld (ix+X),b
        cp 7
        jr z,.crawl
        cp STATUE
        jr z,.tall
        cp WALKER
        jr z,.tall
        ld (ix+LIFE),2
        ld (ix+VX+1),1
        ld a,c
        ld (ix+TIME),a
        ld (ix+VY),c            ; the height it keeps
        ld (ix+Y),c
        jr .on
.crawl: ld (ix+LIFE),3
        ld (ix+VX+1),1
        ld a,c
        sub 8
        ld (ix+Y),a
        jr .on
.tall:  ld (ix+LIFE),4
        ld (ix+VX+1),1
        ld (ix+SPR),S_SALT
        ld a,c                  ; its feet where shorter ones have theirs
        sub 12
        ld (ix+Y),a
.on:    ld de,OBJ
        add ix,de
        jp .next

; Marks: 64 things that can have happened. The first are the rooms seen.
mark:   call bitof
        or (hl)
        ld (hl),a
        ret

; Zero flag clear if mark A is there.
marked: call bitof
        and (hl)
        ret

; A = bit of mark A, HL = its byte. Bits 6 and 7 of A do not count.
bitof:  ld hl,marks
        and 63
        ld d,0
        ld e,a
        srl e
        srl e
        srl e
        add hl,de
        and 7
        ld b,a
        inc b
        ld a,$80
.l:     rlca
        djnz .l
        ret

; The room's name.
title2: ld a,(where)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,names
        add hl,de
        ld de,22<<8|8
        ld b,16
        call print
        ld a,100
        ld (named),a
        ld a,$47
        jr named2
named2: ld hl,$5800+22*32+8
        ld b,16
.l:     ld (hl),a
        inc hl
        djnz .l
        ret

; Print B characters from HL at row D, column E, in the ROM's letters.
print:  push bc
        push hl
        ld l,(hl)
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld bc,$3C00
        add hl,bc
        push de
        ld a,d
        and $18
        or $40
        ld b,a
        ld a,d
        rrca
        rrca
        rrca
        and $E0
        or e
        ld e,a
        ld d,b
        ld b,8
.l:     ld a,(hl)
        srl a                   ; heavier
        or (hl)
        ld (de),a
        inc hl
        inc d
        djnz .l
        pop de
        inc e
        pop hl
        inc hl
        pop bc
        djnz print
        ret

cls:    ld hl,$4000
        ld de,$4001
        ld bc,$1AFF
        ld (hl),0
        ldir
        ld hl,.glyph            ; one pip in every cell of the last row
        ld de,$50E0
        ld c,8
.line:  ld b,32
        ld a,(hl)
        inc hl
.cell:  ld (de),a
        inc e
        djnz .cell
        ld e,$E0
        inc d
        dec c
        jr nz,.line
        ret
.glyph: db 0,$3C,$7E,$7E,$7E,$7E,$3C,0

; ---------------------------------------------------------------- screen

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
        ld c,b                  ; BC = bytes to go
        ld b,0
        jr z,.two
        sla c
        sla c
.r4:    ldi
        ldi
        ldi
        ldi
        jp po,.out
        ld e,ixl
        ld a,l
        add a,28
        ld l,a
        jr nc,$+3
        inc h
        inc d
        ld a,d
        and 7
        jr nz,.r4
        call .down
        jr .r4
.two:   sla c
.r2:    ldi
        ldi
        jp po,.out
        ld e,ixl
        ld a,l
        add a,30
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
; The hero lights only the cells it mostly fills.
cellbox:
        cp 28
        jr nz,.all
        ld a,h
        add a,4
        and $F8
        ld c,a
        ld a,h
        add a,32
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

colour: ld a,(ix+CUR+2)
        ld h,(ix+CUR+1)
        ld l,(ix+CUR+5)
        call cellbox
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
alone:  ld h,b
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
        jr nc,$+4
        neg
        cp 39
        jr nc,.was
        ld a,(iy+Y)
        sub e
        jr nc,$+4
        neg
        cp 28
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
        cp 28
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
        add a,a
        ld c,a
        ld b,0
        jr .in4
.r4:    ld a,l
        add a,28
        ld l,a
        ld e,a
        jr nc,.in4
        inc h
        inc d
.in4:   ldi
        ldi
        ldi
        ldi
        jp pe,.r4
        ret
.two:   add a,a
        ld c,a
        ld b,0
        jr .in2
.r2:    ld a,l
        add a,30
        ld l,a
        ld e,a
        jr nc,.in2
        inc h
        inc d
.in2:   ldi
        ldi
        jp pe,.r2
        ret

; Draw object IX into BUF. Sprites hold keep-mask, pixels; four shifts.
draw:   ld a,(ix+SPR)
        cp 255
        ret z
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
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
        ld c,(hl)               ; width
        ld (ix+CUR+2),b
        ld (ix+CUR+3),c
        ld a,(ix+INK)
        ld (ix+CUR+4),a
        ld (ix+CUR+6),c
        ld a,(ix+X)             ; DE += shift * height * width * 2
        rrca
        and 3
        jr z,.at
        push bc
        ld h,0
        ld l,b
        add hl,hl
        add hl,hl
        bit 2,c
        jr z,.w
        add hl,hl
.w:     ex de,hl
        ld b,a
.sh:    add hl,de
        djnz .sh
        ex de,hl
        pop bc
.at:    ld a,(ix+X)
        rrca
        rrca
        rrca
        and 31
        ld (ix+CUR),a
        ld (ix+CUR+5),a
        ld l,a
        ld a,(ix+X)
        rrca
        rrca
        rrca
        and $C0
        xor (ix+SPR)
        ld (ix+CUR+7),a
        ld a,l
        bit 2,c
        jr z,.tint
        ld (ix+CUR+6),3
        bit 2,(ix+X)
        jr z,.tint
        inc (ix+CUR+5)
.tint:
        ld a,(ix+Y)
        ld (ix+CUR+1),a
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
        bit 2,c
        jr z,.two
        ex de,hl                ; sprites start on an even address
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

setbank:
        ld (bank),a
        push bc
        or $10
        ld bc,$7FFD
        out (c),a
        pop bc
        ret

; Put the eye pixels at HL on BG, BUF and the screen.
eyes:   push hl
        call renew
        pop hl
        ld b,24
        ld c,56
        ld de,BG+56*32+11
.row:   push bc
        push de
        push hl
        ld bc,10
        ldir
        pop hl
        pop de
        push de
        push hl
        ld a,d
        add a,high BUF-high BG
        ld d,a
        ld bc,10
        ldir
        pop hl
        pop de
        pop bc
        push bc
        push de
        push hl
        ld a,c
        call scraddr
        ld a,l
        add a,11
        ld e,a
        ld d,h
        pop hl
        ld bc,10
        ldir
        pop de
        ex de,hl
        ld bc,32
        add hl,bc
        ex de,hl
        pop bc
        inc c
        djnz .row
        ret

; ---------------------------------------------------------------- game

think:  ld hl,clock
        inc (hl)
        ld hl,freeze            ; a kill holds the world for a moment
        ld a,(hl)
        or a
        jr z,$+4
        dec (hl)
        ret
        ld a,(named)
        or a
        jp z,.named
        dec a
        ld (named),a
        cp 40
        ld a,$45
        call z,named2
        ld a,(named)
        cp 20
        ld a,$41
        call z,named2
        ld a,(named)
        or a
        call z,named2
.named: ld hl,fanfare
        ld a,(hl)
        or a
        jr z,.tuned
        dec (hl)
        call z,zone
.tuned: call shimmer
        ld a,(over)
        or a
        jp nz,ending
        call input
        ld a,(press)
        bit 6,a
        jp nz,map
        call player
        call foes
        call shots
        call orbs
        call pickup
        call touch
        ld a,(lair)
        or a
        push af
        call nz,boss
        pop af
        call z,signal           ; the idol has its halo
        call status
        jp leave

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

; Barriers and items flicker.
shimmer:
        ld a,(clock)
        and 3
        ret nz
        ld a,(CELL+13*32)       ; one to the west, one to the east
        cp BARRIER
        jr nz,.item
        ld a,(clock)
        rrca
        rrca
        and 3
        ld e,a
        ld d,0
        ld hl,.tints
        add hl,de
        ld c,(hl)
        ld hl,ABASE+13*32
        call .post
        ld hl,ABASE+13*32+30
        call .post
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

; Walk out of a side and into the next room.
leave:  ld ix,hero
        ld c,2
        ld a,(ix+X)
        or a
        jr z,.out               ; west
        inc c
        cp 230
        jr nc,.out              ; east
        ld c,1
        ld a,(ix+Y)
        cp 148
        jr nc,.out              ; south
        dec c
        cp 2
        ret nc
        bit 7,(ix+VY+1)
        ret z                   ; north
.out:   ld a,(where)            ; four neighbours a room
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld b,h
        add hl,bc
        ld de,around
        add hl,de
        ld a,(hl)
        cp 255
        ret z
        ld (where),a
        dec c
        jp m,.north
        jr z,.south
        dec c
        ld a,226
        jr z,$+4
        ld a,4
        ld (ix+X),a
        jp enter
.south: ld (ix+Y),2
        jp enter
.north: ld (ix+Y),146
        ld hl,LEAP
        ld (hero+VY),hl
        jp enter

; pad: 0 left 1 right 2 jump 3 shoot 4 rocket 5 dash 6 map
input:  ld e,0
        ld bc,$DFFE
        in a,(c)
        rra
        jr c,$+4
        set 1,e                 ; P
        rra
        jr c,$+4
        set 0,e                 ; O
        ld hl,aim
        ld (hl),0
        ld b,$FB
        in a,(c)
        rra
        jr c,$+4
        set 2,e                 ; Q
        rra
        jr c,$+4
        ld (hl),1               ; W
        ld b,$FD
        in a,(c)
        rra
        jr c,$+4
        set 4,e                 ; A
        rra
        jr c,$+4
        set 5,e                 ; S
        rra
        jr c,$+4
        ld (hl),2               ; D
        ld b,$7F
        in a,(c)
        rra
        jr c,$+4
        set 3,e                 ; SPACE
        ld b,$BF
        in a,(c)
        rra
        jr c,$+4
        set 6,e                 ; ENTER
        ld b,$EF                ; Sinclair stick: 6 7 8 9 0
        in a,(c)
        cpl
        and 31
        ld d,0
        rra
        rl d                    ; fire
        rra
        rl d                    ; up
        rra
        rl d                    ; down
        rra
        rl d                    ; right
        rra
        rl d                    ; left
        ld a,(kempston)
        or a
        jr z,.mix
        in a,(31)               ; right 0, left 1, down 2, up 3, fire 4
        ld l,a
        rra
        jr nc,$+4
        set 1,d
        rra
        jr nc,$+4
        set 0,d
        ld a,l
        and $1C
        or d
        ld d,a
.mix:   ld a,d                  ; left 0, right 1, down 2, up 3, fire 4
        and 3
        or e
        ld e,a
        bit 3,d
        jr z,$+4
        set 2,e
        bit 2,d                 ; down dashes, or makes fire a rocket
        jr nz,.low
        bit 4,d
        jr z,.got
        set 3,e
        jr .got
.low:   bit 4,d
        jr nz,.gun
        set 5,e
        jr .got
.gun:   set 4,e
.got:   ld hl,pad
        ld a,(hl)
        ld (hl),e
        cpl
        and e
        ld (press),a
        ret

; A Kempston port that is not there does not read as steady zero.
stick:  ld bc,2000
        ld e,0
.l:     in a,(31)
        or e
        ld e,a
        dec bc
        ld a,b
        or c
        jr nz,.l
        ld a,e
        or a
        ld a,1
        jr z,.set
        xor a
.set:   ld (kempston),a
        ret

; A = what fills pixel B across, C down. Beyond the room is empty.
cellat: ld a,c
        cp 176
        jr nc,.none
        rrca
        rrca
        rrca
        ld l,a
        and 3
        ld h,a
        ld a,l                  ; row*32: low three bits of row
        rrca
        rrca
        rrca
        and $E0
        ld l,a
        ld a,c
        rlca
        rlca
        and 3
        ld h,a
        ld a,b
        rrca
        rrca
        rrca
        and 31
        or l
        ld l,a
        ld a,h
        add a,high CELL
        ld h,a
        ld a,(hl)
        ret
.none:  xor a
        ret

; Zero flag clear if BC is in something solid to the hero.
hard:   call cellat
        cp LOCK
        jr nc,.yes
        cp ROCK
        jr z,.yes
        cp RDOOR
        jr z,.yes
        cp WALL
        jr nz,.no
        ld a,(dash)
        or a
        jr z,.yes
.no:    xor a
        ret
.yes:   or 1
        ret

; Move the hero two pixels, D = -2 or 2. Zero flag clear if blocked.
step:   ld a,(ix+X)
        add a,16
        bit 7,d
        jr z,$+4
        sub 9
        add a,d
        ld b,a
        ld a,(ix+Y)
        add a,3
        ld c,a
        call hard
        ret nz
        ld a,c
        add a,12
        ld c,a
        call hard
        ret nz
        ld a,c
        add a,12
        ld c,a
        call hard
        ret nz
        ld a,(ix+X)
        add a,d
        cp 231
        ccf
        jr c,.edge
        ld (ix+X),a
.edge:  xor a
        ret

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
        ld (hero+VY),hl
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
        ld a,(hero+VY+1)        ; from high up it is heard
        cp 4
        jr c,.soft
        ld a,5
        ld (land),a
        ld a,(want)
        or a
        ld hl,sfxland
        call z,sound
.soft:  xor a
        ld (air),a
        ld h,a
        ld l,a
        ld (hero+VY),hl
.pose:  ld a,(press)
        bit 3,a
        ld a,0
        call nz,fire
        ld a,(press)
        bit 4,a
        jr z,.anim
        ld a,(ammo)
        or a
        ld a,1
        call nz,fire
.anim:  ld a,(safe)
        cp 48
        ld a,S_HURT
        jr nc,show
        ld a,(aim)              ; the lamp up or down, unless running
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
        jr z,show
        dec c
        ld a,S_AIMU
        jr z,show
        ld a,S_AIMD
        jr show
.ahead: ld a,(air)
        or a
        jr z,.floor
        ld a,(gun)
        or a
        ld a,S_SHOT
        jr nz,show
        ld a,(ix+VY+1)
        rla
        ld a,S_JUMP
        jr c,show
        ld a,S_FALL
        jr show
.floor: ld a,(stride)
        or a
        jr z,.idle
        srl a
        srl a
        add a,a
        add a,S_RUN0
        jr show
.idle:  ld a,(gun)
        or a
        ld a,S_SHOT
        jr nz,show
        ld a,(land)             ; knees and eyes give
        or a
        ld a,S_IDLE2
        jr nz,show
        ld a,(clock)
        and 32
        ld a,S_IDLE
        jr z,show
        ld a,S_IDLE2
show:   ld c,a
        ld a,(face)
        rla
        jr nc,$+3
        inc c
        ld a,(safe)             ; blink while safe
        and 2
        jr z,$+4
        ld c,255
        ld (ix+SPR),c
        ret

; A with the sign turned if E is negative.
turn:   bit 7,e
        ret z
        neg
        ret

; Zero flag clear if there is ground under the hero's feet, or at height C.
floor:  ld a,(ix+Y)
        add a,28
        ld c,a
.under: ld a,(ix+X)
        add a,8
        ld b,a
        call .foot
        ret nz
        ld a,b
        add a,7
        ld b,a
.foot:  call hard
        ret nz
        call cellat
        cp PLANK
        jr z,.plank
        xor a
        ret
.plank: ld a,(air)              ; only from above
        or a
        jr z,.yes
        ld a,(wasy)
        add a,27
        xor c
        and $F8
        ret
.yes:   or 1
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

; A burst under the feet.
puff:   ld iy,ghost0
        ld (iy+ALIVE),11
        ld (iy+TIME),9
        ld (iy+SPR),S_BOOM1
        ld (iy+INK),$45
        ld a,(ix+X)
        ld (iy+X),a
        ld a,(ix+Y)
        add a,14
        cp 150
        jr c,$+4
        ld a,150
        ld (iy+Y),a
        ret

; Where the lamp points: A = 0 ahead, 1 up ahead, 2 up, 3 down ahead, 4 down.
; Walking tilts it; standing still it points straight, but not into the floor.
aimed:  ld a,(aim)
        or a
        ret z
        ld c,a
        ld a,(pad)
        and 3
        ld a,c
        jr nz,.tilt
        dec a
        ld a,2
        ret z
        ld a,(air)
        or a
        ld a,3
        ret z
        inc a
        ret
.tilt:  dec a
        ld a,1
        ret z
        ld a,3
        ret

; A = 0 beam, 1 rocket.
fire:   ld e,a
        IFDEF SHOT              ; not before that has happened
        push de
        ld a,SHOT
        call marked
        pop de
        ret z
        ENDIF
        ld iy,shot0
        ld b,3
.find:  ld a,(iy+ALIVE)
        or a
        jr z,.free
        push de
        ld de,OBJ
        add iy,de
        pop de
        djnz .find
        ret
.free:  ld a,e
        inc a
        ld (iy+ALIVE),a
        ld (iy+TIME),60
        ld a,12
        ld (gun),a
        call aimed
        ld c,a                  ; five bytes a direction
        add a,a
        add a,a
        add a,c
        ld c,a
        ld b,0
        ld hl,ways
        add hl,bc
        ld a,(hl)
        inc hl
        add a,(ix+Y)
        ld (iy+Y),a
        ld a,(face)             ; carry: to the left, all mirrored
        rla
        ld a,(hl)
        jr nc,.right
        ld a,16
        sub (hl)
.right: inc hl
        add a,(ix+X)
        cp 247
        jr c,.in
        cp 250
        ld a,246
        jr c,.in
        xor a
.in:    ld (iy+X),a
        ld b,(hl)               ; picture of a rocket
        inc hl
        push hl
        ld a,e
        or a
        jr nz,.rocket
        ld (iy+SPR),S_SHOT0
        ld (iy+INK),$46
        ld hl,sfxfire
        jr .bang
.rocket:
        ld a,(face)
        rla
        ld a,b
        jr nc,.pic
        ld a,4
        sub b
        and 7
.pic:   add a,S_ROCK0
        ld (iy+SPR),a
        ld (iy+INK),$43
        ld hl,ammo
        dec (hl)
        ld hl,sfxrock
.bang:  call sound
        pop hl
        ld a,(face)
        rla
        ld a,(hl)
        inc hl
        jr nc,$+4
        neg
        push hl
        call .speed
        ld (iy+VX),l
        ld (iy+VX+1),h
        pop hl
        ld a,(hl)
        call .speed
        ld (iy+VY),l
        ld (iy+VY+1),h
        ret
.speed: ld l,a                  ; sixteenths of a pixel; a rocket starts at half
        rla
        sbc a,a
        ld h,a
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,e
        or a
        ret nz
        add hl,hl
        ret
; down, along, rocket, speed along, speed down
ways:   db 13,18,0,80,0
        db 2,17,1,56,-56
        db -4,14,2,0,-80
        db 15,17,7,56,56
        db 20,8,6,0,80

; Move IX. No carry if it left the room.
move:   ld c,231
.until: ld l,(ix+2)
        ld h,(ix+X)
        ld e,(ix+VX)
        ld d,(ix+VX+1)
        add hl,de
        ld a,h
        cp c
        ret nc
        ld (ix+2),l
        ld (ix+X),h
        ld l,(ix+4)
        ld h,(ix+Y)
        ld e,(ix+VY)
        ld d,(ix+VY+1)
        add hl,de
        ld a,h
        cp 166
        ret nc
        ld (ix+4),l
        ld (ix+Y),h
        ret

shots:  ld ix,shot0
        call shot
        ld ix,shot1
        call shot
        ld ix,shot2
        call shot
        ld ix,ghost0
        call fade
        ld ix,ghost1
fade:   ld a,(ix+ALIVE)
        or a
        ret z
        dec (ix+TIME)
        ret nz
        ld (ix+ALIVE),0
        ret

shot:   ld a,(ix+ALIVE)
        or a
        ret z
        cp 3
        jp nc,boom
        dec (ix+TIME)
        jr z,.gone
        cp 2
        jr nz,.fly
        ld l,(ix+VX)            ; rockets gather speed
        ld h,(ix+VX+1)
        call .push
        ld (ix+VX),l
        ld (ix+VX+1),h
        ld l,(ix+VY)
        ld h,(ix+VY+1)
        call .push
        ld (ix+VY),l
        ld (ix+VY+1),h
.fly:   ld c,247                ; small, so it can reach the door
        call move.until
        jr nc,.gone
        ld a,(ix+X)
        add a,4
        ld b,a
        ld a,(ix+Y)
        add a,4
        ld c,a
        call cellat
        cp ROCK
        jr z,burst
        cp WALL
        jr z,burst
        cp RDOOR
        jr z,.door
        cp LOCK
        jr nc,burst
        call target
        ret nc
        jr burst
.gone:  ld (ix+ALIVE),0
        ret
.push:  ld a,h
        or l
        ret z
        ld de,$0028
        bit 7,h
        jr z,$+5
        ld de,-$0028
        add hl,de
        ret
.door:  bit 1,(ix+ALIVE)
        jr z,burst
        push bc
        ld a,RDOOR
        call gate
        pop bc
; Turn IX, centred on BC, into an explosion; a spent beam only sparks.
burst:  ld a,(ix+ALIVE)
        dec a
        jr nz,blast
        ld (ix+ALIVE),9
        ld (ix+TIME),4
        ld (ix+INK),$47
        ld (ix+SPR),S_ORB0
        ret
blast:  ld a,b
        sub 12
        jr nc,$+3
        xor a
        cp 230
        jr c,$+4
        ld a,230
        ld (ix+X),a
        ld a,c
        sub 12
        jr nc,$+3
        xor a
        cp 152
        jr c,$+4
        ld a,152
        ld (ix+Y),a
        ld (ix+ALIVE),9
        ld (ix+TIME),12
        ld (ix+INK),$47
        ld (ix+SPR),S_BOOM0
        ret
boom:   dec (ix+TIME)
        ld a,(ix+TIME)
        jr nz,.on
        ld (ix+ALIVE),0
        ret
.on:    bit 7,(ix+LIFE)
        cp 8
        ld b,$46
        ld c,S_BOOM1
        jr z,.set
        cp 4
        ret nz
        ld b,$42
        ld c,S_BOOM2
.set:   ld (ix+INK),b
        ld (ix+SPR),c
        ret

; Has the shot IX at BC hit anyone? Carry if so, and it hurts them.
target: ld a,(spot)
        cp low places
        jr z,.foes
        ld iy,places
        ld a,PLACES
.place: ld (count),a
        ld a,(iy+0)
        cp STRIKE
        jr nz,.miss
        ld a,(iy+1)
        add a,4
        ld d,a
        ld a,(iy+2)
        add a,4
        ld e,a
        ld hl,10<<8|12
        call near
        jr nc,.miss
        push bc
        call happen
        pop bc
        scf
        ret
.miss:  ld de,4
        add iy,de
        ld a,(count)
        dec a
        jr nz,.place
.foes:  ld iy,foe0
        ld a,4
.next:  ld (count),a
        ld a,(iy+ALIVE)
        cp 6
        jr z,.try
        cp 7
        jr z,.try
        cp WALKER
        jr nz,.skip
        ld a,(iy+Y)
        add a,14
        ld hl,12<<8|17
        jr .tall
.try:   ld a,(iy+Y)
        add a,8
        ld hl,12<<8|11
.tall:  ld e,a
        ld a,(iy+X)
        add a,12
        ld d,a
        call near
        jr c,.hit
.skip:  ld de,OBJ
        add iy,de
        ld a,(count)
        dec a
        jr nz,.next
        ld a,(open)             ; the idol's eyes
        or a
        ret z
        ld d,109
        ld e,69
        ld hl,13<<8|10
        call near
        jr c,.idol
        ld d,149
        call near
        ret nc
.idol:  ld a,10
        ld (hurt),a
        ld hl,sfxhit
        call sound
        call harm
        ld e,a
        ld a,(bosshp)
        sub e
        jr nc,$+3
        xor a
        ld (bosshp),a
        scf
        ret nz
        ld a,1
        ld (dead),a
        ld (over),a
        ld a,250
        ld (wait),a
        scf
        ret
.hit:   call harm
        ld e,a
        ld a,(iy+LIFE)
        sub e
        jr c,.kill
        jr z,.kill
        ld (iy+LIFE),a
        ld (iy+INK),$47
        ld a,4
        ld (struck),a
        ld hl,sfxhit
        call sound
        scf
        ret
.kill:  ld (iy+ALIVE),0
        ld a,3
        ld (freeze),a
        ld (ix+ALIVE),2         ; worth a real explosion
        ld b,d                  ; blow up where it was
        ld a,(iy+Y)
        add a,8
        ld c,a
        ld a,(powers)           ; and it leaves a rocket
        and 4
        jr z,.none
        ld a,(ammo)
        cp 5
        jr nc,.none
        inc a
        ld (ammo),a
.none:  ld hl,mercy             ; every other one mends you
        inc (hl)
        bit 0,(hl)
        jr nz,.whole
        ld a,(maxhp)
        ld hl,hp
        cp (hl)
        jr z,.whole
        inc (hl)
.whole: ld hl,sfxbreak
        call sound
        scf
        ret
harm:   ld a,1
        bit 1,(ix+ALIVE)
        ret z
        ld a,3
        ret

; Carry if points BC and DE are closer than H by L.
near:   ld a,b
        sub d
        jr nc,$+4
        neg
        cp h
        ret nc
        ld a,c
        sub e
        jr nc,$+4
        neg
        cp l
        ret

; DE = middle of the hero.
herod:  ld a,(hero+X)
        add a,12
        ld d,a
        ld a,(hero+Y)
        add a,15
        ld e,a
        ret

; Half of them act on each frame.
foes:   ld ix,foe0
        ld b,4
.next:  push bc
        ld a,(struck)           ; white for a moment when hit
        or a
        jr nz,.pale
        ld (ix+INK),$42
        ld a,(ix+ALIVE)
        cp 6
        jr z,.pale
        ld (ix+INK),$46
        cp STATUE
        jr c,.pale
        ld (ix+INK),$45
.pale:  ld a,(clock)
        add a,b
        rra
        jr c,.rest
        ld a,(ix+ALIVE)
        cp 6
        call z,lamp
        ld a,(ix+ALIVE)
        cp MOTH
        call z,lamp
        ld a,(ix+ALIVE)
        cp 7
        call z,crawler
        ld a,(ix+ALIVE)
        cp WALKER
        call z,crawler
.rest:  pop bc
        ld de,OBJ
        add ix,de
        djnz .next
        ret

; Lamps drift on a wave, look at you, and spit in the deeper rooms.
lamp:   inc (ix+TIME)
        ld a,(ix+TIME)
        and 63
        ld l,a
        ld h,0
        ld de,sine
        add hl,de
        ld a,(hl)
        add a,(ix+VY)
        ld (ix+Y),a
        ld l,(ix+2)
        ld h,(ix+X)
        ld e,(ix+VX)
        ld d,(ix+VX+1)
        add hl,de
        ld a,h
        cp 24
        jr c,.turn
        cp 208
        jr nc,.turn
        ld (ix+2),l
        ld (ix+X),h
        jr .look
.turn:  call reverse
.look:  ld a,(ix+ALIVE)
        cp MOTH
        ld a,(ix+TIME)
        jr nz,.stare
        and 4
        ld a,S_MOTH0
        jr z,$+4
        ld a,S_MOTH1
        ld (ix+SPR),a
        ret
.stare: ld a,(hero+X)
        cp (ix+X)
        ld a,S_DRON0
        jr c,$+4
        ld a,S_DRON0_L
        bit 3,(ix+TIME)
        jr z,$+4
        add a,2
        ld (ix+SPR),a
        call bite
        ld a,(spits)
        or a
        ret z
        ld a,(ix+TIME)
        and 63
        ret nz
        ld a,(ix+X)
        add a,8
        ld b,a
        ld a,(ix+Y)
        add a,4
        ld c,a
        jp spit

; A = the row to touch IX at: of the last 16, the middle.
waist:  ld a,(ix+ALIVE)
        cp WALKER
        ld a,(ix+Y)
        jr nz,$+4
        add a,12
        add a,8
        ret

reverse:
        xor a
        sub (ix+VX)
        ld (ix+VX),a
        sbc a,a
        sub (ix+VX+1)
        ld (ix+VX+1),a
        ret

; Crawlers walk until there is a wall or no floor.
crawler:
        inc (ix+TIME)
        ld a,(ix+X)
        add a,20
        bit 7,(ix+VX+1)
        jr z,$+4
        sub 17
        ld b,a
        call waist
        add a,4
        ld c,a
        call cellat
        or a
        jr nz,.turn
        ld a,c
        add a,6
        ld c,a
        call cellat
        or a
        jr z,.turn
        call move
        jr c,.walk
.turn:  call reverse
.walk:  ld a,(ix+ALIVE)
        cp WALKER
        ld a,S_SALT0
        jr z,$+4
        ld a,S_CRAW0
        bit 3,(ix+TIME)
        jr z,$+4
        add a,2
        bit 7,(ix+VX+1)
        jr z,$+3
        inc a
        ld (ix+SPR),a
; Touching IX hurts, and throws away from BC.
bite:   ld a,(ix+X)
        add a,12
        ld b,a
        call waist
        ld c,a
        call herod
        ld hl,12<<8|18
        call near
        ret nc
wound:  ld a,(safe)
        or a
        ret nz
        ld a,60
        ld (safe),a
        ld a,10
        ld (stun),a
        ld a,(hero+X)
        add a,12
        cp b
        ld a,FAST
        jr nc,$+4
        ld a,-FAST
        ld (pace),a
        ld hl,-$0240
        ld (hero+VY),hl
        ld hl,air
        ld a,(hl)
        or a
        jr nz,$+3
        inc (hl)
        ld hl,sfxhurt
        call sound
        ld hl,hp
        dec (hl)
        ret nz
        ld a,2
        ld (over),a
        ld a,100
        ld (wait),a
        ret

; An orb leaves BC for the hero and takes 64 frames.
spit:   ld iy,orb0
        ld h,3
.find:  ld a,(iy+ALIVE)
        or a
        jr z,.free
        ld de,OBJ
        add iy,de
        dec h
        jr nz,.find
        ret
.free:  ld (iy+ALIVE),1
        ld (iy+X),b
        ld (iy+Y),c
        ld (iy+SPR),S_ORB0
        ld (iy+INK),$45
        call herod
        ld a,d
        sub b
        call .speed
        ld (iy+VX),l
        ld (iy+VX+1),h
        ld a,e
        sub c
        call .speed
        ld (iy+VY),l
        ld (iy+VY+1),h
        ld hl,sfxspit
        jp sound
.speed: ld l,a                  ; carry: negative
        sbc a,a
        ld h,a
        add hl,hl
        add hl,hl
        ret

orbs:   ld ix,orb0
        call orb
        ld ix,orb1
        call orb
        ld ix,orb2
orb:    ld a,(ix+ALIVE)
        or a
        ret z
        cp 3
        jp nc,boom
        ld a,(clock)
        and 4
        ld a,$45
        jr z,$+4
        ld a,$47
        ld (ix+INK),a
        call move
        jr nc,.gone
        ld a,(ix+X)
        add a,4
        ld b,a
        ld a,(ix+Y)
        add a,4
        ld c,a
        call cellat
        cp ROCK
        jr z,.gone
        cp LOCK
        jr nc,.gone
        call herod
        ld hl,8<<8|14
        call near
        ret nc
        call wound
.gone:  ld (ix+ALIVE),0
        ret

; Items: 2 wings, 3 rockets, 4 dash, 5 tank.
answer: ld a,B_FOUND            ; the tune that answers
        ld hl,T_FOUND
        call play
        ld a,180                ; two bars, less than a pulse early
        ld (fanfare),a
        ret

pickup: ld ix,item
        ld a,(ix+ALIVE)
        or a
        ret z
        ld a,(ix+X)
        add a,12
        ld b,a
        ld a,(ix+Y)
        add a,8
        ld c,a
        call herod
        ld hl,14<<8|20
        call near
        ret nc
        ld a,(ix+LIFE)
        call mark
        call answer
        ld a,(ix+ALIVE)
        ld (ix+ALIVE),0
        ld hl,powers
        ld de,twings
        cp 2
        jr nz,.pod
        set 0,(hl)
        jr .tell
.pod:   ld de,trocket
        cp 3
        jr nz,.haste
        set 2,(hl)
        ld a,5
        ld (ammo),a
        jr .tell
.haste: ld de,tdash
        cp 4
        jr nz,.tank
        set 1,(hl)
        jr .tell
.tank:  ld de,ttank
        ld a,(maxhp)
        add a,2
        ld (maxhp),a
        ld (hp),a
.tell:  ex de,hl
        ld de,22<<8|8
        ld b,16
        call print
        ld a,200
        ld (named),a
        ld a,$46
        jp named2

; The idol sleeps, wakes, stares.
boss:   call halo
        call flash
        ld a,(dead)
        or a
        ret nz
        ld hl,(sight)
        dec hl
        ld (sight),hl
        ld a,(open)
        or a
        jr nz,.awake
        ld a,h
        or l
        jr z,.wake
        ld a,l
        cp 100
        ret nz
        ld ix,foe0              ; its lamp comes first, from afar
        ld b,40
        ld a,(hero+X)
        cp 120
        jr nc,$+4
        ld b,190
        ld a,(ix+ALIVE)
        or a
        ret nz
        ld (ix+ALIVE),6
        ld (ix+X),b
        ld (ix+VY),84
        ld (ix+VX),$80
        ld (ix+VX+1),1
        ld (ix+LIFE),2
        ld (ix+INK),$42
        ld (ix+TIME),b
        ret
.wake:  ld a,1
        ld (open),a
        ld hl,400
        ld (sight),hl
        ld hl,eyeopen
        call eyes
        ld a,1
        call glow
        ld hl,sfxwake
        jp sound
.awake: ld a,h
        or l
        jr z,.sleep
        ld a,l
        and 7
        jr nz,.eye
        ld a,l
        rrca
        rrca
        rrca
        and 1
        call glow
.eye:   ld a,(sight)
        and 63
        ret nz
        ld b,105
        ld a,(sight)
        and 64
        jr z,$+4
        ld b,145
        ld c,68
        jp spit
.sleep: xor a
        ld (open),a
        ld hl,200
        ld (sight),hl
        ld hl,eyeshut
        call eyes
        call eyeink
        ld c,0
        jp paint

; The eyes' own colours, back from the room.
eyeink: ld hl,keep
        ld de,ABASE+7*32+11
        ld a,3
.row:   ld bc,10
        ldir
        push hl
        ld hl,22
        add hl,de
        ex de,hl
        pop hl
        dec a
        jr nz,.row
        ret

; Colour the open eyes, brighter if A is 1.
glow:   ld c,$42
        or a
        ld b,$46
        jr nz,$+4
        ld b,$42
        push bc
        ld hl,ABASE+7*32+11
        ld a,3
.row:   ld b,5
        ld (hl),c
        inc hl
        djnz $-2
        inc hl
        ld b,4
        ld (hl),c
        inc hl
        djnz $-2
        ld de,22
        add hl,de
        dec a
        jr nz,.row
        pop bc
        ld a,b
        ld hl,ABASE+8*32+12
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        inc hl
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        inc hl
        ld (hl),a
        ld a,(hurt)
        or a
        ret nz
        ld c,0
        ld a,3
        ld hl,ABASE+7*32+10
        jr paint.rows
; Colour the face with C, or with ABASE if 0.
paint:  ld hl,ABASE+2*32+10
        ld a,12
.rows:  ld d,h
        ld e,l
        ex af,af'
        ld a,d
        add a,$58-high ABASE
        ld d,a
        ld a,c
        or a
        jr nz,.flat
        ex af,af'
.row:   ld bc,12
        ldir
        ld c,20
        add hl,bc
        ex de,hl
        add hl,bc
        ex de,hl
        dec a
        jr nz,.row
        ret
.flat:  ex af,af'
        ex de,hl
.line:  ld b,12
.x:     ld (hl),c
        inc hl
        djnz .x
        ld de,20
        add hl,de
        dec a
        jr nz,.line
        ret

; Whiten the face while hurt counts down.
flash:  ld a,(hurt)
        or a
        ret z
        dec a
        ld (hurt),a
        cp 5
        ld c,$47
        jr z,paint
        or a
        ret nz
        ld c,a
        jr paint

; The halo beats with the music, sweeping down two rows of cells a frame.
halo:   ld a,(beat)
        ld c,$43
        cp 48
        jr c,$+4
        sub 48
        cp 12
        jr c,$+4
        ld c,$03
        ld hl,tint              ; tint, sweep
        ld a,(hl)
        cp c
        ld (hl),c
        inc hl
        jr z,$+4
        ld (hl),0
        ld a,(hl)
        cp 11
        ret nc
        inc (hl)
        rrca
        rrca
        ld e,a
        and $C0
        ld l,a
        ld a,e
        and 3
        add a,high ABASE
        ld h,a
        add a,$58-high ABASE
        ld d,a
        ld e,l
        ld b,64
.some:  ld a,(hl)
        and $3F
        cp 3
        jr nz,.no
        ld a,c
        ld (hl),a
        ld (de),a
.no:    inc l
        inc e
        djnz .some
        ret

; Life, rockets, powers and the idol's life are only colours.
status: ld hl,$5800+23*32+1
        ld a,(maxhp)
        ld b,a
        ld a,(hp)
        ld c,$42
        call .bar
        ld hl,$5800+23*32+14
        ld a,(powers)
        ld e,a
        and 4
        jr z,.wing
        ld a,(ammo)
        ld bc,5<<8|$43
        call .bar
.wing:  ld hl,$5800+23*32+20
        ld a,(powers)
        ld bc,2<<8|$45
        call .own
        ld a,(lair)
        or a
        ret z
        ld hl,$5800+23*32+23
        ld a,(bosshp)
        add a,3
        srl a
        srl a
        ld bc,6<<8|$46
.bar:   ld d,a
.cell:  ld a,d
        or a
        ld a,$01
        jr z,.dark
        dec d
        ld a,c
.dark:  ld (hl),a
        inc hl
        djnz .cell
        ret
.own:   rra
        jr nc,$+3
        ld (hl),c
        inc hl
        djnz .own
        ret

; over: 1 the idol fell, 2 the hero fell.
ending: ld ix,hero
        ld a,(wait)
        or a
        jp z,.after
        dec a
        ld (wait),a
        ld a,(over)
        dec a
        jr z,.idol
        ld (ix+SPR),S_HURT
        ld a,(clock)
        and 4
        ret z
        ld (ix+SPR),255
        ret
.idol:  xor a
        ld (foe0),a
        ld (foe1),a
        ld (orb0),a
        ld (orb1),a
        ld (orb2),a
        ld (open),a
        ld (hurt),a
        ld (pad),a
        ld (press),a
        call player
        call halo
        ld ix,shot0
        call shot
        ld ix,shot1
        call shot
        ld ix,shot2
        call shot
        ld a,(wait)
        cp 60
        jp z,.dark
        ret c
        and 15
        ret nz
        ld ix,shot0             ; explosions wander over the face
        ld a,(wait)
        and 16
        jr z,$+6
        ld ix,shot1
        call random
        and 63
        add a,96
        ld b,a
        call random
        and 63
        add a,30
        ld c,a
        call blast
        ld hl,sfxbreak
        call sound
        ld a,(wait)
        rrca
        rrca
        rrca
        rrca
        and 7
        or $42
        ld c,a
        jp paint
.dark:  ld hl,eyeshut
        call eyes
        ld a,B_FOUND            ; the answer, then the surface again
        ld hl,T_FOUND
        call play
        ld a,180
        ld (fanfare),a
        ld hl,ABASE+2*32+10     ; the stone goes cold
        ld de,20
        ld c,12
.cold:  ld b,12
.x:     ld (hl),$01
        inc hl
        djnz .x
        add hl,de
        dec c
        jr nz,.cold
        call paint
        ld hl,tend
        ld de,22<<8|6
        ld b,20
        call print
        xor a
        ld (named),a
        ld hl,$5800+22*32+6
        ld b,20
.lit:   ld (hl),$47
        inc hl
        djnz .lit
        ret
.after: ld a,(over)
        dec a
        jr z,.key
        xor a                   ; try the room again
        ld (over),a
        ld a,(maxhp)
        ld (hp),a
        ld a,60
        ld (safe),a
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
        ld (open),a
        ld (hurt),a
        ld a,1
        ld (air),a
        ld hl,0
        ld (hero+VY),hl
        jp enter
.key:   call input
        ld a,(press)
        or a
        ret z
        pop hl                  ; from the top
        jp newgame

; The map: a block for each room seen, in its zone's colour.
map:    ld hl,sfxitem
        call sound
        ld hl,$4000
        ld de,$4001
        ld bc,$0FFF
        ld (hl),0
        ldir
        ld hl,$5000             ; the last third down to the status rows
        ld b,8
.third: push bc
        push hl
        ld b,192
.w:     ld (hl),0
        inc l
        djnz .w
        pop hl
        inc h
        pop bc
        djnz .third
        ld hl,$5800
        ld de,$5801
        ld bc,703
        ld (hl),$47
        ldir
        ld hl,tmap
        ld de,1<<8|8
        ld b,16
        call print
.draw:  xor a
.room:  ld (count),a
        call marked
        jr z,.next
        ld a,(count)            ; zone colour
        call zoneof
        inc hl
        ld c,(hl)
        ld a,(count)
        ld e,a
        ld a,(where)
        cp e
        jr nz,.box
        ld a,(clock)
        and 16
        jr nz,.box
        ld c,$7F
.box:   ld d,0
        ld hl,spots
        add hl,de
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        push hl
        ld a,BOXH
.rows:  ld b,BOXW
.cells: ld (hl),c
        inc hl
        djnz .cells
        ld de,32-BOXW
        add hl,de
        dec a
        jr nz,.rows
        ld a,(count)
        ld hl,links
        ld e,a
        ld d,0
        add hl,de
        ld a,(hl)
        pop hl
        rra
        jr nc,.south
        push hl
        ld de,BOXH/2*32+BOXW
        add hl,de
        ld b,BOXGAP
.east:  ld (hl),$38
        inc hl
        djnz .east
        pop hl
.south: rra
        jr nc,.next
        ld de,BOXH*32+BOXW/2
        add hl,de
        ld (hl),$38
.next:  ld a,(count)
        inc a
        cp ROOMS
        jp nz,.room
        halt
        ld hl,clock
        inc (hl)
        call input
        ld a,(press)
        or a
        jp z,.draw
        call paintall
        ld ix,hero              ; colours of what stands there
        xor a
        ld (press),a
        ld (ticks),a
        ret

random: push hl
        ld hl,(seed)
        ld a,h
        rra
        ld a,l
        rra
        xor h
        ld h,a
        ld a,l
        rra
        ld a,h
        rra
        xor l
        ld l,a
        xor h
        ld h,a
        ld (seed),hl
        pop hl
        ret

; ---------------------------------------------------------------- sound

; Play the effect at HL, unless a weightier one is still sounding.
; They lie in memory from light to heavy. HL is in the tune's bank.
sound:  push af
        push de
        di
        ld a,(sfx+1)
        or a
        jr z,.play
        ld de,(sfxnow)
        ld a,l
        sub e
        ld a,h
        sbc a,d
        jr c,.keep
.play:  ld (sfx),hl
        ld (sfxnow),hl
.keep:  ei
        pop de
        pop af
        ret

isr:    push af
        push bc
        push de
        push hl
        ld hl,ticks
        inc (hl)
        ld hl,beat
        inc (hl)
        ld a,(hl)
        cp 96
        jr c,.bar
        ld (hl),0
        inc hl
        inc (hl)
.bar:   ld a,(beat)
        or a
        jr z,.pulse
        cp 48
        jr nz,.same
.pulse: ld hl,(next)            ; tunes change every 48 frames, or not at all
        ld a,h
        or a
        jr z,.same
        ld (song),hl
        ld a,(nextbank)
        ld (tunebank),a
        ld hl,0
        ld (beat),hl            ; and bar 0
        ld a,l
        ld (next+1),a
        ld (left),a
.same:  ld bc,$7FFD
        ld a,(tunebank)
        out (c),a
        call music
        call effect
        ld hl,regs              ; all registers, every frame
        ld de,ports
.out:   ld a,(de)
        inc e
        cp 13                   ; envelope shape only when asked
        jr nz,.reg
        bit 7,(hl)
        jr nz,.skip
.reg:   ld b,$FF
        ld c,$FD
        out (c),a
        ld b,$C0                ; outi counts B down before it writes
        outi
        dec hl
.skip:  inc hl
        cp 10
        jr nz,.out
.quiet: ld a,(bank)
        or $10
        ld bc,$7FFD
        out (c),a
        pop hl
        pop de
        pop bc
        pop af
        ei
        ret

; Three streams, a channel each: a byte says which of its registers change
; and how many frames to rest after, then come the values.
music:  ld a,(left)
        or a
        jr nz,.frame
        ld hl,(song)
.quarter:
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,d
        or e
        jr nz,.play
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jr .quarter
.play:  ld (chana+1),de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld (chanb+1),de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld (chanc+1),de
        ld (song),hl
        xor a
        ld (chana),a
        ld (chanb),a
        ld (chanc),a
        ld a,24
.frame: dec a
        ld (left),a
        ld hl,chana
        ld de,mine
        call .chan
        ld hl,chanb
        ld de,mine+6
        call .chan
        ld hl,chanc
        ld de,mine+11
        call .chan
        ld hl,mine
        ld de,regs
        ld bc,14
        ldir
        ld a,255
        ld (mine+5),a
        ret
.chan:  ld a,(hl)
        or a
        jr z,.new
        dec (hl)
        ret
.new:   push hl
        inc hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,(hl)
        inc hl
        ld c,a
        rlca
        rlca
        and 3
        ld b,a                  ; rest
        ld a,c
        and 63
        ld c,a
.bit:   srl c
        jr nc,.no
        ld a,(hl)
        ld (de),a
        inc hl
.no:    inc de
        jr nz,.bit              ; inc de and ld keep the zero flag of srl
        ex de,hl
        pop hl
        ld (hl),b
        inc hl
        ld (hl),e
        inc hl
        ld (hl),d
        ret

; Effects borrow channel B. A frame is period low, volume and period high in
; one byte, noise (255 none). 0 volume ends.
; They open every bank that has a tune, so the bank of the tune will do.
effect: ld hl,(sfx)
        ld a,h
        or a
        ret z
        ld a,(hl)
        ld (regs+6),a
        inc hl
        ld a,(hl)
        and 15
        ld (regs+7),a
        ld a,(hl)
        inc hl
        rrca
        rrca
        rrca
        rrca
        and 15
        ld (regs+8),a
        jr z,.end
        ld a,(regs+10)
        and %11101101
        ld c,a
        ld a,(hl)
        inc hl
        cp 255
        jr z,.tone
        ld (regs+9),a
        ld a,c
        jr .mix
.tone:  ld a,c
        or %00010000
.mix:   ld (regs+10),a
        ld (sfx),hl
        ret
.end:   ld h,a
        ld (sfx),a
        ld (sfx+1),a
        ret

        INCLUDE "dzx0.asm"

tstart: db "PRESS A KEY TO START"
twings: db " WINGS: Q TWICE "
trocket: db " ROCKETS: KEY A "
tdash:  db "  HASTE: KEY S  "
ttank:  db "   MORE LIFE    "
tend:   db " THE NADIR IS QUIET "
tmap:   db "      MAP       "

told:   db 0
seed:   dw 1
song:   dw 0
tune:   dw 0
tunebank: db 0
next:   dw 0                    ; what waits for the pulse
nextbank: db 0
playing: dw 0
left:   db 0
bank:   db 0
ticks:  db 0
beat:   db 0                    ; these two together
bars:   db 0
bar:    db 0
fall:   db 72
sfx:    dw 0
sfxnow: dw 0
kempston: db 0
chana:  ds 3                    ; rest, where
chanb:  ds 3
chanc:  ds 3
mine:   ds 5                    ; registers in the order of ports
        db 255
        ds 8
regs:   ds 5
        db 255
        ds 8
        ALIGN 16
ports:  db 0,1,8,11,12,13,2,3,9,6,7,4,5,10
; Fetch the banks with the ROM loader.
load:   ld hl,$C000             ; a 48K machine has no second bank
        xor a
        call .bank
        ld (hl),$55
        ld a,1
        call .bank
        ld (hl),$AA
        xor a
        call .bank
        ld a,(hl)
        cp $55
        jr nz,.small
        ld hl,.list
.next:  ld a,(hl)
        inc hl
        cp 255
        jp z,begin
        push hl
        call .bank
        ld ix,$C000
        ld de,$4000
        ld a,$FF
        scf
        call $0556
        pop hl
        jr .next
.bank:  or $10
        ld bc,$7FFD
        out (c),a
        ld ($5B5C),a
        ret
.small: ld a,2
        call $1601
        ld hl,.text
        ld b,.textend-.text
.put:   ld a,(hl)
        rst 16
        inc hl
        djnz .put
        ret
.list:  db 0,4,1,3,7,6,255
.text:  db 22,11,6,16,7,17,2,"NEEDS A 128K SPECTRUM"
.textend:
codeend:
        ASSERT codeend <= BUF

        ORG BUF+5632
        INCLUDE "data.inc"

vars:
hero:   ds OBJ
shot0:  ds OBJ
shot1:  ds OBJ
shot2:  ds OBJ
foe0:   ds OBJ
foe1:   ds OBJ
foe2:   ds OBJ
foe3:   ds OBJ
orb0:   ds OBJ
orb1:   ds OBJ
orb2:   ds OBJ
item:   ds OBJ
ghost0: ds OBJ
ghost1: ds OBJ
where:  db 0
marks:  ds 8
last:   db 0
powers: db 0                    ; 0 wings, 1 dash, 2 rockets
ammo:   db 0
hp:     db 0
maxhp:  db 0
safe:   db 0                    ; these count down
gun:    db 0
cool:   db 0
dash:   db 0
want:   db 0                    ; a jump asked for
edge:   db 0                    ; a jump still allowed
stun:   db 0
land:   db 0
struck: db 0
varsdown:
pace:   db 0                    ; walking speed, right is positive
part:   db 0                    ; of a step
lead:   db 0
freeze: db 0
clock:  db 0
pad:    db 0
press:  db 0
face:   db 0
air:    db 0
stride: db 0
wasy:   db 0
camp:   db 0                    ; room of the last lamp and one, 0 none
campx:  db 0
campy:  db 0
places: ds PLACES*4             ; kind, x, y, mark
spot:   dw 0
backx:  db 0
backy:  db 0
tint:   db 0                    ; the halo's colour and how far down it is
sweep:  db 0
fanfare: db 0
aim:    db 0                    ; 0 ahead, 1 up, 2 down
named:  db 0
count:  db 0
open:   db 0
sight:  dw 0
hurt:   db 0
bosshp: db 0
lair:   db 0                    ; the idol lives in this room
spits:  db 0                    ; the lamps of this zone spit
mercy:  db 0
dead:   db 0
over:   db 0
wait:   db 0
varsend:

allend:
        ASSERT allend <= $BDBD

        ORG $5D00
basic:  db 0,10
        dw .end-.line
.line:  db $FD,$B0,'"31743":',$E7,$B0,'"0":',$DA,$B0,'"0":',$D9,$B0,'"0":',$FB,':',$EF,'""',$AA,':'
        db $F4,$B0,'"23739",',$B0,'"111":',$EF,'""',$AF,':',$F9,$C0,$B0,'"32768"',13
.end:
        EMPTYTAP "spectroid.tap"
        SAVETAP "spectroid.tap",BASIC,"SPECTROID",basic,basic.end-basic,10
        ORG $4000
        INCBIN "title.scr"
        SAVETAP "spectroid.tap",CODE,"SPECTROID",$4000,6912
        SAVETAP "spectroid.tap",CODE,"SPECTROID",TABLES,allend-TABLES
        SLOT 3
        MACRO BANK n,file
        PAGE n
        ORG $C000
        INCBIN file
        SAVETAP "spectroid.tap",HEADLESS,$C000,$4000
        ENDM
        BANK 0,"bank0.bin"
        BANK 4,"bank4.bin"
        BANK 1,"bank1.bin"
        BANK 3,"bank3.bin"
        BANK 7,"bank7.bin"
        BANK 6,"bank6.bin"
