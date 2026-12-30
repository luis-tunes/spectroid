; Words, map and endings: they live in a bank, behind the last tune.
; It may call anything but what changes the bank, and may jump to that.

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
        ld a,(wait)
        cp 99
        jr nz,.dim
        ld hl,hero+OBJ+INK      ; from now on only the hero has colour
        ld de,OBJ
        ld b,NOBJ-1
.grey:  ld (hl),0
        add hl,de
        djnz .grey
        ld de,tfail
        call tell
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
        add a,14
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
        ld (ix+SPR),S_HURT
        ld a,(clock)
        and 4
        ret z
        ld (ix+SPR),255
        ret
.out:   cp 32
        ret nc
        push hl
        add a,l
        ld l,a
        ld (hl),0
        pop hl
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
.key:   call blink
        call input
        ld a,(press)
        or a
        ret z
        pop hl                  ; from the top
        jp newgame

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

; A black screen. The last row is drawn once, and status colours it.
cls:    ld hl,$4000
        ld de,$4001
        ld bc,$1AFF
        ld (hl),0
        ldir
        ld c,b
        ld hl,$5800+23*32
.cell:  ld a,l
        ld de,flame
        cp $F0
        jr c,.put
        ld de,lid
        cp $F8
        jr c,.put
        ld de,spark
.put:   call stamp
        inc l
        jr nz,.cell
        ret

; A black screen, and what a code brought, if one did.
opening:
        call cls
        ld hl,told
        ld a,(hl)
        dec a
        ret z
        ld (hl),1
        ld hl,PACK+1
        ld de,marks
        ld bc,8
        ldir
        ld a,(hl)
        ld (powers),a
        inc hl
        ld a,(hl)
        ld (hp),a
        ld (maxhp),a
        inc hl
        ld a,(hl)
        ld (camp),a
        ld a,5
        ld (ammo),a
        ld a,(hl)
        dec a
        ret m
        ld (where),a
        ret

; Letters a code may have: none that looks like another.
abc:    db "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

; TEXT with no letters yet, HL its beginning.
blank:  ld hl,TEXT+24
        ld c,4
.five:  dec hl
        ld (hl)," "
        ld b,5
.l:     dec hl
        ld (hl),"."
        djnz .l
        dec c
        jr nz,.five
        ret

; A = what the 11 bytes of PACK add up to, turning.
sum:    ld hl,PACK+1
        ld bc,11<<8|ROOMS
.l:     ld a,c
        rlca
        add a,(hl)
        ld c,a
        inc hl
        djnz .l
        ret

; The state as letters, the last bits first.
encode: ld hl,marks
        ld de,PACK+1
        ld bc,8
        ldir
        ex de,hl
        ld a,(powers)
        ld (hl),a
        inc hl
        ld a,(maxhp)
        ld (hl),a
        inc hl
        ld a,(camp)
        ld (hl),a
        call sum
        ld (hl),a
        call blank
.next:  push hl
        ld e,5
.bit:   ld hl,PACK+1
        ld b,12
        or a
.r:     rr (hl)
        inc hl
        djnz .r
        rr c
        dec e
        jr nz,.bit
        ld a,c
        rrca
        rrca
        rrca
        and 31
        ld e,a
        ld d,0
        ld hl,abc
        add hl,de
        ld a,(hl)
        pop hl
        ld (hl),a
        call after
        jr nz,.next
        ret

; HL = the next letter of TEXT. Zero flag set past the last.
after:  inc hl
        ld a,(hl)
        cp " "
        jr nz,.on
        inc hl
.on:    ld a,l
        cp low TEXT+24
        ret

; The letters back to bytes. Zero flag set if they are a code.
decode: ld hl,TEXT+23
        ld c,20
.next:  dec hl
        ld a,(hl)
        cp " "
        jr z,.next
        push hl
        push bc
        call value
        add a,a
        add a,a
        add a,a
        ld c,5
.bit:   rla
        ld hl,PACK+12
        ld b,13
.l:     rl (hl)
        dec hl
        djnz .l
        dec c
        jr nz,.bit
        pop bc
        pop hl
        dec c
        jr nz,.next
        call sum
        xor (hl)
        ld c,a
        ld a,(PACK)
        and 15
        or c
        ret nz
        ld a,(PACK+11)
        cp ROOMS+1
        sbc a,a
        inc a
        ret

; A = the place of letter A in abc. Zero flag clear if it has none.
value:  ld hl,abc
        ld bc,32
        cpir
        ld a,31
        ret nz
        sub c
        cp a
        ret

; Print TEXT on row D, in ink C.
write:  ld e,4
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
        ld b,23
        call tone.l
        ld hl,TEXT
        ld b,23
        jp print

; A = the key held, as the ROM knows it, or 0.
key:    halt
        push hl
        call $028E
        ld a,0
        jr nz,.none
        call $031E
        jr c,.none
        xor a
.none:  pop hl
        ret

; Ask for a code. 0 takes a letter back, ENTER gives up.
recall: ld hl,$5800+22*32
        ld b,32
        ld c,0
        call tone.l
        call blank
        ld c,$47
.show:  push hl
        push bc
        ld d,22
        call write
        pop bc
        pop hl
.up:    call key
        or a
        jr nz,.up
.down:  call key
        or a
        jr z,.down
        ld c,$47
        cp 13
        jr z,.quit
        cp "0"
        jr z,.back
        ld e,a
        ld a,l                  ; full: only 0 helps
        cp low TEXT+24
        jr z,.show
        ld a,e
        push hl
        call value
        pop hl
        ld c,$47
        jr nz,.show
        ld (hl),e
        call after
        ld c,$47
        jr nz,.show
        push hl
        call decode
        pop hl
        ld c,$42                ; red: one is wrong
        jr nz,.show
        ld a,2
        ld (told),a
        jp newgame
.back:  ld a,l
        cp low TEXT
        jr z,.show
.b:     dec hl
        ld a,(hl)
        cp " "
        jr z,.b
        ld (hl),"."
        jr .show
.quit:  call key
        or a
        jr nz,.quit
        ld (told),a
        ld hl,$5800+22*32
        ld b,32
        ld c,a
        call tone.l
        jp title

; Come back from a code: stand by the lamp of this room.
stand:  ld a,(camp)
        or a
        ret z
        ld a,(campx)
        or a
        ret nz
        ld hl,places
        ld de,4
        ld b,PLACES
.l:     ld a,(hl)
        cp SAVE
        jr z,.here
        add hl,de
        djnz .l
        ret
.here:  inc hl
        ld a,(hl)
        sub 8
        and $FE
        ld (hero+X),a
        ld (campx),a
        inc hl
        ld a,(hl)
        sub 20
        ld (hero+Y),a
        ld (campy),a
        ld a,1                  ; and come down on the floor
        ld (air),a
        ret

; Name the room, and the zone before it if it is another.
arrive: call stand
        call region
        inc a
        ld de,known
        ex de,hl
        cp (hl)
        ld (hl),a
        ex de,hl
        ld c,$45
        jr nz,.zone
.room:  ld hl,names
        ld a,(where)
        call line
        ld c,$47
        xor a
.zone:  ld (soon),a
        ld a,100
; Say the 16 letters at HL for A frames in ink C.
say:    ld (named),a
        ld de,22<<8|8
        push bc
        ld b,16
        call print
        pop bc
tone:   ld hl,$5800+22*32+8
.on:    ld b,16
.l:     ld (hl),c
        inc hl
        djnz .l
        ret

; Say what is at DE for four seconds.
tell:   ex de,hl
        ld c,$46
        ld a,200
        jr say

; The line fades, and the next one comes.
caption:
        ld hl,named
        dec (hl)
        ld a,(hl)
        ld c,$45
        cp 40
        jr z,tone
        ld c,$41
        cp 20
        jr z,tone
        or a
        ret nz
        ld c,a
        ld a,(soon)
        or a
        jr z,tone
        jr arrive.room

; HL = the name of this zone, A its number.
region: ld a,(where)
        ld e,a
        ld d,0
        ld hl,themes
        add hl,de
        ld a,(hl)
        ld hl,regions
; HL = line A of 16 letters from HL. Keeps A.
line:   ld de,16
        ld b,a
        inc b
        jr .in
.l:     add hl,de
.in:    djnz .l
        ret

; The map, and the pause: Vesper by night. A room seen is a window in the ink
; of its zone; the one the hero is in follows the signal. A thread is a door,
; yellow where nobody went yet. A flame is a lamp to come back to.
map:    ld hl,sfxitem
        call sound
        ld hl,$5800
        ld de,$5801
        ld bc,703
        ld (hl),0
        ldir
        call region
        ld de,1<<8|8
        ld b,16
        call print
        ld hl,$5800+32+8
        ld c,$47
        call tone.on
        call encode             ; what to write down before the plug is pulled
        ld d,2
        ld c,$05
        call write
        ld ix,skills            ; what the hero can do, and its key
        ld a,(powers)
.skill: rra
        push af
        ld e,(ix+0)
        ld b,(ix+1)
        inc ix
        inc ix
        push ix
        pop hl
        jr nc,.not
        push bc
        ld d,21
        push de
        call print
        pop de
        pop bc
        ld h,high $5AA0
        ld a,e
        add a,low $5AA0
        ld l,a
        ld c,$46
        push bc
        call tone.l
        pop bc
        push ix
        pop hl
.not:   ld e,b
        ld d,0
        add ix,de
        pop af
        bit 7,(ix+0)
        jr z,.skill
        xor a
.room:  ld (count),a
        call marked
        jr z,.next
        call ink
        call window
        ld a,(count)            ; its doors: north, south, west, east
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,around
        add hl,de
        push hl
        call seat
        pop hl
        ld c,a
        ld ix,threads
        ld b,4
.door:  rr c
        jr nc,.wall
        push bc
        push de
        push hl
        push de
        ld a,(hl)
        call marked
        ld c,$07
        jr nz,$+4
        ld c,$46
        pop hl
        ld e,(ix+0)
        ld d,(ix+1)
        add hl,de
        ld e,(ix+2)
        ld d,(ix+3)
        call stamp
        pop hl
        pop de
        pop bc
.wall:  inc hl
        push bc
        ld bc,4
        add ix,bc
        pop bc
        djnz .door
.next:  ld a,(count)
        inc a
        cp ROOMS
        jr nz,.room
.draw:  ld hl,clock
        inc (hl)
        halt
        ld a,(where)
        ld (count),a
        call beacon
        ld c,$47
        jr c,.lit
        call ink
.lit:   call window
        call input
        ld a,(press)
        or a
        jr z,.draw
.close: call paintall
        ld ix,hero              ; colours of what stands there
        xor a
        ld (press),a
        ld (ticks),a
        ret

; C = the ink of the zone of room (count).
ink:    ld a,(count)
        call zoneof
        inc hl
        ld c,(hl)
        ret

; The window of room (count), in ink C.
window: call seat
        ex de,hl
        push hl
        push af
        ld b,BOXH
.row:   push bc
        push hl
        ld b,BOXW
.pane:  ld de,pane
        call stamp
        inc l
        djnz .pane
        pop hl
        ld de,32
        add hl,de
        pop bc
        djnz .row
        pop af
        pop hl
        and 16
        ret z
        ld de,BOXH/2*32+BOXW/2
        add hl,de
        ld de,flame
        ld c,$46
        jp stamp

; DE = where room (count) stands on the map; A = its doors, and 16 for a lamp.
seat:   ld a,(count)
        ld l,a
        ld h,0
        ld d,h
        ld e,l
        add hl,hl
        add hl,de
        ld de,plan
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,(hl)
        ret

threads: dw BOXW/2-32,vert
        dw BOXH*32+BOXW/2,vert
        dw BOXH/2*32-1,flat
        dw BOXH/2*32+BOXW,flat

flame:  db $08,$18,$1C,$3C,$3E,$36,$1C,$00
lid:    db $00,$18,$7E,$E7,$E7,$7E,$18,$00
spark:  db $00,$08,$08,$1C,$7F,$1C,$08,$08
pane:   db $00,$7E,$7E,$7E,$7E,$7E,$7E,$00
vert:   db $18,$18,$18,$18,$18,$18,$18,$18
flat:   db $00,$00,$00,$FF,$FF,$00,$00,$00

; by bit of powers: column, letters
skills: db 1,8,"QQ WINGS",12,7,"S HASTE",22,9,"A ROCKETS",255

tend:   db " THE NADIR IS QUIET "
tfail:  db "YOUR LIGHT FAILS"
tlamp:  db "LIT: RETURN HERE"
twings: db " WINGS: Q TWICE "
trocket: db " ROCKETS: KEY A "
tdash:  db "  HASTE: KEY S  "
ttank:  db "   MORE LIFE    "

; ---------------------------------------------------------------- counterweight

; A block of 6 by 2 cells, at rest over row 18. It moves in the clean room
; itself, and what it hides waits in PRINT, 16 lines apart on the same slot.
SHAFT   EQU 13                  ; its first column
REST    EQU 128                 ; its top, at rest
PRINT   EQU $5B28               ; the printer's buffer, the rest of it
FACE    EQU PRINT               ; the block, 16 lines of 6
UNDER   EQU FACE+96             ; what it hides
FACEC   EQU UNDER+96            ; and their colours
UNDERC  EQU FACEC+12

; Every frame in a room that has it. ride is not 0 on return if it moves.
lift:   ld ix,hero
        ld a,(ride)
        or a
        jr nz,.on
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
        ld a,(aim)
        ld hl,weight
        and (hl)
        ret z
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
        ld hl,sfxdoor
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
        jp sound

.move:  ld a,(ride)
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
        ld ix,hero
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

        INCLUDE "map.inc"
