; Rooms: unpacked, laid with stone, opened, and what is in them.

; Unpack room (where) and show it.
enter:  ld a,(where)            ; the first time, a page of the story
        call marked
        push af
        ld a,(where)
        call z,leaf
        pop af
        jr nz,.known
        call theme
        and 64
        jr z,.known
        ld a,200                ; four seconds in, something knocks
        ld (knock),a
.known:
        ld hl,hero+X            ; where to return after a fall
        ld a,(hl)
        ld (backx),a
        inc hl
        inc hl
        ld a,(hl)
        ld (backy),a
        cp 30-TALL              ; up and down the old room stays until the new one is
        jr z,.seen              ; ready: see unveil
        cp 174-TALL
        call nz,black
.seen:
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
        ld (taper),bc            ; and going
        ld (going),bc           ; and warm
        ld a,(where)            ; visited
        call mark
        call drawing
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
        ld hl,gap
        call afar
        call rock
        call things
        ld hl,settled
        call afar
        call shut
        call fresh
        call plinth
        ld hl,greet
        call swift
        ld hl,unveil
        ld a,B_EVENTS
        call afar.to
        ld hl,arrive            ; where are we?
        call afar
        ld hl,flight            ; and does something happen here?
        ld a,B_EVENTS
        call afar.to
        ld a,TALL               ; a boss may be taller
        ld (alone.tall),a
        ld (alone.tall2),a
        ld a,(lair)
        or a
        jr z,.calm
        ld a,24
        ld (bosshp),a
        ld hl,150
        ld (sight),hl
        xor a
        ld (fanfare),a
        ld a,(lair)
        cp FIRST                ; it sleeps, in silence
        jr z,.calm
        cp BOSS
        ld a,B_FALENA
        ld hl,T_FALENA
        jp z,play
        ASSERT B_CHOIR = B_FALENA
        ld hl,T_CHOIR
        jp play
.calm:  ld a,(fanfare)
        ld hl,flee
        or (hl)
        ret nz
; The tune of the zone, unless it plays already.
zone:   ld a,(where)
        call zoneof
        inc hl
        inc hl
        ld b,128|3              ; only the bass at first: see score
        ld a,(hl)               ; its boss
        or a
        jr z,.reigns
        push hl
        call marked
        pop hl
        ld b,128|3
        jr z,.reigns
        set 6,b
.reigns: inc hl
        ld c,(hl)               ; its bank
        inc hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        push hl
        call theme
        pop hl
        rla
        jr nc,.loud
        ld hl,T_WIND            ; by a lamp there is rest
        ld c,B_WIND
.loud:  ld de,T_WIND
        or a
        sbc hl,de
        add hl,de
        jr nz,$+4
        ld b,0                  ; the wind has no layers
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
        ld a,b
        ld (layer),a
        ld (next),hl
        ld a,c
        or $10
        ld (nextbank),a
        ei
        ret

; A = the theme of room (where), 128 if it has a lamp to come back to, 64 if something
; knocks there. Keeps BC.
theme:  ld a,(where)
        ld e,a
        ld d,0
        ld hl,themes
        add hl,de
        ld a,(hl)
        ret

; The drawing of room (where) to BUF, by columns. HL = what comes after it in the
; record of the room: two packed streams.
drawing:
        ld a,(where)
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
        ret

; Cut to the tune at HL in bank A.
play:   di
        or $10
        ld (tunebank),a
        ld (song),hl
        ld (playing),hl
        xor a
        ld (left),a
        ld (layer),a
        ld (next+1),a
        ld hl,255<<8|95         ; bar 0 begins on the next interrupt
        ld (beat),hl
        ei
        ret

; The clean room to BUF, and on to the screen.
reveal: call fresh
; Whole room from BUF and ABASE to the screen.
paintall:
        call dots
        ld hl,ABASE
        ld de,$5800
        ld bc,704
        ldir
        ret
; All but its colours.
dots:   ld hl,BUF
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
        ret

; The clean room to BUF.
fresh:  ld hl,BG
        ld de,BUF
        ld a,176
.line:  call copy32
        dec a
        jr nz,.line
        ret

; A statue that never moves becomes part of the room, and takes no time.
plinth: ld ix,foe0
        ld b,4
.next:  push bc
        ld a,(ix+ALIVE)
        cp STATUE
        jr nz,.no
        ld (ix+INK),$01         ; as dark as the scenery: it does no harm
        bit 0,(ix+X)            ; a keeper with its light again
        jr z,.dim
        res 0,(ix+X)
        ld (ix+INK),$46
.dim:
        call draw
        call colour.box
        ld a,h
        add a,high ABASE-$58
        ld h,a
        call colour.at
        ld l,(ix+Y)
        ld h,0
        ld (ix+ALIVE),h
        ld (ix+CUR+2),h
        ld (ix+CUR+4),h
        REPT 5
        add hl,hl
        ENDR
        ld de,BG
        add hl,de
        ld d,h
        ld e,l
        ld a,h
        add a,high BUF-high BG
        ld h,a
        ld bc,TALL*32
        ldir
.no:    ld de,OBJ
        add ix,de
        pop bc
        djnz .next
        ret

copy32: REPT 32
        ldi
        ENDR
        ret

; HL = what is known of the zone of room A: stone, colour on the map, a spare
; byte, bank and place of its tune. Last come a mark and the zone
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
; a hem for what is open below. The sides are trimmed. What does not touch the air stays
; black, and where one walks there is only a line, and dots under it.
rock:   ld a,B_STONE
        call setbank
        ld a,(where)
        call zoneof
        ld l,(hl)
        ld h,0
        add hl,hl
        ld de,STONE
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld de,BUF               ; nothing is there yet
        call dzx0_standard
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
        cp LOCK
        call nz,isrock
        jp nz,.next
        push ix
        pop hl
        ld de,ABASE-CELL
        add hl,de
        bit 6,(hl)
        jr nz,.edge
        ld a,b                  ; false rock may have left a floor here
        or a
        jp z,.next
        ld a,(ix-32)
        call isrock
        jp z,.next
.edge:  push bc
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
        ld hl,.floor
        jr .top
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
        ld de,BUF
.from:  add hl,hl
        add hl,hl
        add hl,hl
        add hl,de
.top:   ld a,b                  ; HL = eight bytes of rock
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
        jr z,.done
        ld a,(ix+32)
        call isrock
        jr z,.done
        ld a,e
        add a,224
        ld e,a                  ; the last line of the cell, and three up
        ld hl,BUF+1024
        bit 0,c
        jr z,$+6
        inc hl
        inc hl
        inc hl
        inc hl
        ld b,4
.hem:   ld a,(de)
        and (hl)
        ld (de),a
        inc hl
        ld a,e
        sub 32
        ld e,a
        djnz .hem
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
.floor: db $FF,0,$55,0,0,0,0,0

; Zero flag set if A is a cell of rock for the one beside it. A door is not: it opens.
isrock: cp ROCK
        ret z
        cp FALSE
        ret

; The lines of the hot air in BG: those of BUF, by columns, if A is 255, none if 0. Ink alone
; would not hide them while it is cold, for a shot lends its own to what it goes by.
warmth: ld (.keep),a
        ld hl,CELL
        ld bc,0                 ; B row, C column
.cell:  ld a,(hl)
        cp HOT
        jr nz,.next
        push hl
        push bc
        ld l,c                  ; (column*22+row)*8
        ld h,0
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,de
        add hl,hl
        add hl,de
        add hl,hl
        ld e,b
        add hl,de
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,BUF
        add hl,de
        ld a,b
        add a,high BG
        ld d,a
        ld e,c
        ld b,8
.line:  ld a,(hl)
.keep   EQU $+1
        and 0
        ld (de),a
        inc hl
        ld a,e
        add a,32
        ld e,a
        djnz .line
        pop bc
        pop hl
.next:  inc hl
        inc c
        bit 5,c
        jr z,.cell
        ld c,0
        inc b
        ld a,b
        cp 22
        jr nz,.cell
        ret

; Colour the hot air with A.
airs:   ld hl,CELL
        ld de,ABASE
        ld bc,704
        push af
.cell:  ld a,(hl)
        cp HOT
        jr nz,.no
        pop af
        push af
        ld (de),a
.no:    inc de
        cpi
        jp pe,.cell
        pop af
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
.skip:  cp BLOW
        jr z,.blow
        cp OPEN
        jr nz,.other
.mark   EQU $+1
        ld a,0
        cp d
        ld a,(hl)
        call z,loosen
.other: inc hl
        inc hl
        jr .find
.blow:  ld a,(.mark)            ; it waited for the lack of this mark
        xor 192
        cp d
        jr nz,.other
        xor a
        ld (cold),a
        ld a,(hl)
        push hl
        call airs
        ld a,(bank)
        push af
        call drawing
        pop af
        call setbank
        ld a,255
        call warmth
        call renew
        call reveal
        pop hl
        jr .other
.done:  ld a,(.mark)            ; a door sounds as what it is made of
        and 63
        ld hl,sfxcrumble
        cp M_SALT
        jr z,.heard
        cp M_CRUST
        jr z,.heard
        ld hl,sfxsilk
        cp M_FALENA
        jr z,.heard
        cp M_FALENA2
        jr z,.heard
        cp M_WICK
        jr z,.heard
        ld hl,sfxdoor
.heard: jp sound

; A boss is here: is she ready for it? Then nobody leaves before the end.
; Silk comes over every way out. When it is over loosen takes it away.
shut:   ld a,(lair)
        sub BOSS
        ret c
        ld hl,.asks
        ld c,a
        ld b,0
        add hl,bc
        ld b,(hl)
        or a
        ld a,M_FALENA
        jr z,.met
        dec c
        ld a,M_CHOIR
        jr z,.met
        ld a,M_FIRST
.met:   push bc
        call marked
        pop bc
        jr z,.new
        ld a,(lair)             ; she is met twice, but only by who can end it
        cp BOSS
        ret nz
        ld b,12
        call .able
        jr z,.silk
        xor a
        ld (lair),a
        ld (foe0),a
        ret
.new:   call .able
        ret nz                  ; who cannot win may go
.silk:  ld hl,CELL
        ld bc,0                 ; B row, C column
.cell:  ld a,c
        dec a
        cp 29
        jr nc,.edge
        ld a,b                  ; no room of theirs has a way down
        cp 2
        jr nc,.next
.edge:  ld a,(hl)
        cp HOT+1
        jr nc,.next
        cp WALL                 ; glass is a way out for a gleam
        jr nz,.open
        ld a,(powers)
        and 2
        jr z,.next
        xor a
.open:  or a
        jr z,.spin
        cp HOT
        jr nz,.next
.spin:  ld (hl),SEAL
        push hl
        ld de,ABASE-CELL
        add hl,de
        ld (hl),$47
        ld a,b
        add a,high BG
        ld h,a
        ld l,c
        push bc
        ld de,.web
        ld b,8
.line:  ld a,(de)
        inc de
        ld (hl),a
        ld a,l
        add a,32
        ld l,a
        djnz .line
        pop bc
        pop hl
.next:  inc hl
        inc c
        bit 5,c
        jr z,.cell
        ld c,0
        inc b
        ld a,b
        cp 22
        jr nz,.cell
        ret
; Zero if she has the powers in B.
.able:  ld a,(powers)
        and b
        cp b
        ret
.asks:  db 0,16,10
.web:   db $81,$42,$24,$18,$18,$24,$42,$81

; Every cell of kind A is on its way out: still rock, but melt will have it.
loosen: push hl
        ld hl,going
        ld (hl),1
        ld hl,CELL
        ld bc,704
.next:  cpir
        jr nz,.out
        dec hl
        set 7,(hl)
        inc hl
        jp pe,.next
.out:   pop hl
        ret

; The place at IY lights up, and its mark comes true.
happen: ld b,(iy+1)
        ld c,(iy+2)
        ld (iy+0),0
        bit 1,b                 ; no lamp, but the end of a cord
        call z,blaze
        ld a,(iy+3)
        call fulfil
        jp zone

; The lamp at B, C begins to burn: moves.asm does the rest.
blaze: call nine
        ld (candle),hl
        ld a,b
        rra                     ; bit 7 if all the scenery comes last
        ld a,2
        rra
        ld (taper),a
        ret

; HL = colour of the cell of B, C.
nine:   ld a,c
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
        ld de,ABASE
        add hl,de
        ret

; Light the nine cells round B, C, or with bit 0 of B all the scenery, or with bit 1 none.
shine:  bit 1,b
        ret nz
        bit 0,b
        jr nz,.all
        call nine
        ld de,-33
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
.all:   ld hl,CELL
        ld de,ABASE
        ld bc,704
.cell:  ld a,(de)               ; scenery is empty cells with an ink of their own
        cp $47
        jr z,.no
        ld a,(hl)
        or a                    ; EMPTY
        jr nz,.no
        ld a,$46
        ld (de),a
.no:    inc de
        cpi
        jp pe,.cell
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
        ld hl,12<<8|TALL/2+6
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
        ld a,(where)            ; the great lamp gives her the shot
        cp GREAT
        jp nz,answer
        ld a,1
        ld (fest),a
        ret
.save:  ld a,(air)              ; stand there first
        or a
        ret nz
        ld (iy+0),a             ; once each time she comes in
        ld a,(maxhp)
        ld hl,hp
        cp (hl)
        call nz,.heal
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
        ld b,(iy+1)
        ld c,(iy+2)
        call blaze
.heal:  ld b,(iy+1)
        ld c,(iy+2)
        call nine
        ld (hearth),hl
        ld a,1
        ld (fest),a
        ld (mend),a
        ret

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
things: ld hl,0                 ; nobody is dazed here
        ld (daze),hl
        ld (daze+2),hl
        xor a
        ld (charge),a
        ld (lair),a
        ld (weight),a
        ld (cold),a
        ld (shade),a
        ld (sham),a
        ld (heart),a
        ld (places),a
        ld (places+4),a
        ld (places+8),a
        ld (sigil+1),a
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
.not:   ld a,(hl)               ; not now
        inc hl
        cp 64
        jr nc,.not
        inc hl
        inc hl
        jr .next
.put:   ld b,(hl)
        inc hl
        ld c,(hl)
        inc hl
        cp SIGIL
        jr z,.sign
        cp SHAM
        jr z,.sham
        cp GLOW
        jr z,.glow
        cp GLOOM
        jr z,.gloom
        cp HEART
        jr z,.heart
        cp BLOW
        jr z,.cold
        cp OPEN
        jp nz,.live
        push hl
        ld a,b
        call clear
        pop hl
        jr .next
.sign:  ld (sigil),bc
        jp .next
.heart: ld (heart),a
        jp .next
.gloom: add a,b
        ld (shade),a
        ld de,gloom
        jr .cells
.sham:  ld a,b
        ld (sham),a
        ld de,hollow
        jr .cells
.glow:  ld de,recolour
.cells: push hl
        ex de,hl
        ld a,c
        call light
        pop hl
        jp .next
.cold:  ld (cold),a
        push hl
        xor a
        call airs
        xor a
        call warmth
        pop hl
        jp .next
.other: cp STATUE
        jr c,.lamp
        cp WEIGHT
        jp nz,.foe
        ld a,b
        ld (weight),a
        ld a,c
        ld (pit),a
        jp .next
.lamp:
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
.live:  cp SAIL
        ld e,S_CAPE
        jr z,.item
        cp SNUFF
        ld e,S_SNUFF
        jr z,.item
        cp 1                    ; start
        jp z,.next
        cp 8
        jr nc,.other
        cp 6
        jr nc,.foe
        ld d,a
        add a,S_WING-2
        ld e,a
        ld a,d
.item:  ld iy,item
        ld (iy+ALIVE),a
        ld (iy+SPR),e
        ld (iy+X),b
        ld a,c
        add a,8
        ld (iy+Y),a
        ld (iy+INK),$46
        ld a,(last)             ; to mark when taken
        ld (iy+LIFE),a
        jp .next
.foe:   ld (ix+ALIVE),a
        ld (ix+SPR),255         ; unseen until it acts
        ld (ix+X),b
        cp BOSS
        jr c,$+5
        ld (lair),a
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
.tall:  ld (ix+LIFE),4
        ld (ix+VX+1),1
        ld (ix+SPR),S_SALT
        ld a,c                  ; its feet where shorter ones have theirs
        sub TALL-16
        ld (ix+Y),a
.on:    ld de,OBJ
        add ix,de
        jp .next

; Marks: 64 things that can have happened. The first are the rooms seen.
mark:   call bitof
        or (hl)
        ld (hl),a
        ret

; Lights out in the room.
black:  ld hl,$5800
        ld de,$5801
        ld bc,703
        ld (hl),0
        ldir
        ret

; Page A of the story, if there is one, on a black screen and before the room is
; unpacked, for it is read from BUF. A line is a row, a column, how many letters,
; and the letters; 0 ends the page, 255 the last. It is typed, a key heard for each letter, and
; cannot be hurried: at the end a push goes on. Not left or right, which she holds on
; her way in. The night does not count it. The very first is no page: see prologue.asm.
leaf:   ld c,a
        ld a,(bank)
        push af
        push bc
        ld a,B_PAGES
        call setbank
        ld hl,PAGES
        ld de,BUF
        call dzx0_standard
        pop bc
        ld hl,BUF
.find:  ld a,(hl)
        inc hl
        cp c
        jr z,.show
        inc a
        jr z,.done
.skip:  ld a,(hl)
        inc hl
        or a
        jr nz,.skip
        jr .find
.show:  push hl
        call black
        ld hl,$5800+22*32+3     ; and in the line under it, but for the flame
        ld de,$5800+22*32+4
        ld bc,28
        ld (hl),b
        ldir
        ld a,B_STORY
        ld hl,T_STORY
        call play
        pop hl
.line:  ld d,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld b,(hl)
        inc hl
.type:  push bc
        ld a,(hl)
        cp " "
        push hl
        ld hl,sfxkey
        call nz,sound
        pop hl
.letter EQU $+1
        ld b,5
        call .hold
        ld bc,1<<8|$45
        call .put
        inc e
        pop bc
        djnz .type
.pause  EQU $+1
        ld b,50
        call .hold
        ld a,(hl)
        or a
        jr nz,.line
        ld hl,tstart            ; SPACE
        ld de,20<<8|13
        ld bc,5<<8|$05
        call .put
.key:   call .ask
        jr z,.key
        xor a
        ld (ticks),a
.done:  pop af
        jp setbank
; B frames.
.hold:  halt
        djnz .hold
        ret
; A frame. Zero flag clear if she pushed.
.ask:   halt
        push bc
        push de
        push hl
        call input
        pop hl
        pop de
        pop bc
        ld a,(press)
        and $FC
        ret
; Print, and ink it in C.
.put:   push bc
        push de
        call print
        pop de
        pop bc
        push hl
        ld a,d
        rrca
        rrca
        rrca
        ld l,a
        and 3
        or $58
        ld h,a
        ld a,l
        and $E0
        or e
        ld l,a
.ink:   ld (hl),c
        inc hl
        djnz .ink
        pop hl
        ret
.end:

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
