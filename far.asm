; Words, map and endings: they live in a bank, behind the last tune.
; It may call anything but what changes the bank, and may jump to that.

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
        jr z,.still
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
        ld a,180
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
        jr z,morning
        xor a                   ; try the room again
        ld (over),a
        ld a,(maxhp)
        ld (hp),a
        ld a,47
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
        ld (stun),a             ; nor thrown on by what struck her
        ld (pace),a
        ld a,1
        ld (air),a
        ld hl,0
        ld (hero+VY),hl
        jp enter
; The end. Every room seen lights up, and they go out one by one, the deepest
; first. Then, over what is left of Vesper, the day.
morning:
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
        ld de,3<<8|8
        ld b,16
        call c,print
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
        ld a,h
        ld (coded),a            ; anything but 0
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
arrive: ld a,(lair)             ; Falena comes back only to who can put out her lamp
        cp BOSS
        jr nz,.met
        ld a,M_FALENA
        call marked
        jr z,.met
        ld a,(powers)
        and 8
        jr nz,.met
        ld (lair),a
        ld (foe0),a
.met:   call stand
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

; A second has gone by. The sundial tells the hour.
second: ld hl,digits
        ld de,.most
        ld b,6
.l:     inc (hl)
        ld a,(de)
        cp (hl)
        jr nz,.dial
        ld (hl),0
        inc hl
        inc de
        djnz .l
.dial:  ld a,(where)
        cp DIAL
        ret nz
        ld a,(soon)             ; after the names
        or a
        ret nz
        ld a,(named)
        cp 60
        ret nc
        call hour
        ret nc
        ld c,$47
        ld a,95                 ; until the next
        jp say
.most:  db 10,6,10,6,10,10

; HL = how long the night has been, 16 letters. No carry if nobody knows, for a
; code does not say.
hour:   ld a,(coded)
        cp 1
        ret nc
        ld de,digits+5
        ld hl,.text+4
        ld b,3
.two:   call .digit
        call .digit
        inc hl
        djnz .two
        ld hl,.text
        scf
        ret
.digit: ld a,(de)
        dec de
        add a,"0"
        ld (hl),a
        inc hl
        ret
.text:  db "    00:00:00    "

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
skills: db 0,8,"QQ WINGS",9,7,"S GLEAM",17,7,"A EMBER",25,7,"F SNUFF",0,8," Q SAIL ",255 ; over the wings

tend:   db "  IT IS MORNING "
tfail:  db "YOUR LIGHT FAILS"
tflee:  db "VESPER GOES DARK"
tlamp:  db "LIT: RETURN HERE"
twings: db " WINGS: Q TWICE "
tember: db " EMBER: HOLD A  "
tdash:  db "  GLEAM: KEY S  "
tsail:  db "  SAIL: HOLD Q  "
tsnuff: db "  SNUFF: KEY F  "
ttank:  db "   MORE LIFE    "

; ---------------------------------------------------------------- counterweight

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
        ld a,(pad)              ; no walking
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


; Falena eats light. The lens is the clock: a ring goes out every four bars, or
; for every two shots that feed her, and what it loses she wears.
; Her wings light up in the rhythm of the signal and she strikes in the dark:
; from the middle out, dust; from the tips in, a dive to the other side.
GLASS   EQU ABASE+2*32+10
NEST    EQU ABASE+2*32
DIVE    EQU 64                  ; frames
SINK    EQU $0500
falena: ld ix,foe0
        ld hl,sight
        ld a,(hl)
        or a
        jr z,.on
        ld (hl),0
        ld hl,.new
        ld de,perch
        ld bc,9
        ldir
        ld (ix+TIME),b
        ld a,40
        ld (deep),a
        ld a,M_FALENA           ; the second time?
        call marked
        ld (again),a
        call nz,.return
.on:    ld a,(dark)             ; she knows where she last saw the lamp
        or a
        jr nz,.unseen
        ld a,(hero+X)
        ld (aimx),a
        ld a,(hero+Y)
        ld (aimy),a
.unseen:
        ld (ix+ALIVE),0         ; nobody yet
        ld a,(bars)
        ld hl,did
        cp (hl)
        ld (hl),a
        call nz,.bar
        ld a,(again)
        or a
        jr z,.first
        call .seek
        jr .full
.first: ld hl,gulp              ; hit: fed, once a pulse
        ld a,(hl)
        or a
        jr z,.hungry
        dec (hl)
        jr .full
.hungry:
        ld a,(ix+LIFE)
        cp 200
        jr nc,.full
        ld (hl),48
        ld hl,bosshp
        ld a,(hl)
        sub 2
        jr nc,$+3
        xor a
        ld (hl),a
.full:  ld (ix+LIFE),200
        ld a,(beat)             ; C = 1, 2, 3 lit, 4 between, 0 dark
        ld c,0
        cp 60
        jr nc,.when
        ld c,3
        cp 36
        jr nc,.when
        dec c
        sub 18
        jr nc,$+5
        dec c
        add a,18
        cp 9
        jr c,.when
        ld c,4
.when:  ld a,(did)              ; first something passes before the lens
        inc a
        cp 2
        jr nc,.here
        ld a,(again)            ; or there is no light to pass before
        or a
        ld a,(bosshp)
        jr nz,.rings
        ld a,c
        dec a
        cp 3
        sbc a,a
        cpl
        and 24
        jr .rings
.here:  call .furl
        ld a,(stage)
        dec a
        jp p,.leaving
        ld (ix+ALIVE),BOSS
        push bc
        call .fly
        call .blow
        pop bc
        ld a,(struck)
        or a
        jr nz,$+8
        call .colour
        ld (ix+INK),d
        ld hl,act
        ld a,(ix+TIME)
        or a
        jr z,.still
        ld c,0
        jr .lit
.still: or c
        ld a,(hl)
        jr nz,.tell
        ld (hl),c               ; dark: now
        or a
        push bc
        call nz,.strike
        pop bc
        jr .lit
.tell:  or a
        jr nz,$+4
        ld c,4                  ; nothing to tell
        bit 1,a
        jr z,.lit
        set 3,c
        jr .lit
.leaving:
        cp 2                    ; at the end they fill the room
        jr z,.lit
        ld c,0
.lit:   ld hl,seen
        ld a,c
        cp (hl)
        jr nz,.wings
        ld a,(bosshp)           ; the lens, when they rest
.rings: add a,3
        rrca
        rrca
        and 7
        ld hl,level
        cp (hl)
        ret z
        ld (hl),a
        ld c,a
        ld de,$0601
        ld b,12
        ld hl,GLASS
        jp rings
.wings: ld (hl),a
        call .colour
        ld e,1
        and 7
        jr z,.dark
        cp 4
        jr z,.dim
        add a,a                 ; 2, 4, all; from the tips 4, 2, all
        bit 3,c
        jr z,.wide
        ld e,d
        ld d,1
        cpl
        add a,7
        jr .wide
.dark:  ld e,a
.dim:   ld d,e
.wide:  ld c,a
        ld hl,NEST+8
        ld a,(stage)
        cp 2
        ld b,16
        jr nc,.twice
        ld a,(perch)
        add a,low NEST
        ld l,a
        ld b,8
        jp rings
.twice: sla c
        jp rings

.new:   db 22,64,0,0,255,255,255,0,0
.acts:  db 2,0,1,0, 5,2,0,5, 5,3,0,5
.acts2: db 2,2,2,2, 2,1,5,2, 3,2,5,3   ; a dive takes two bars

; A bar begins.
.bar:   ld hl,stage
        ld b,(hl)
        inc b
        djnz .leave
        cp 1
        ret c
        jr z,.open
        ld hl,bosshp
        ld b,(ix+TIME)
        ld c,a
        ld a,(again)
        or a
        jr nz,.hunts
        ld a,(hl)
        or a
        jr z,.ate
        dec (hl)
        ld a,b                  ; still in the air
        or a
        ret nz
        ld a,23
        sub (hl)
        rrca
        and $0C
        ld b,a
        ld a,c
        and 3
        or b
        ld hl,.acts
.does:  ld c,a
        ld b,0
        add hl,bc
        ld a,(hl)
        ld (act),a
        ret
.hunts: ld a,b
        or a
        ret nz
        ld a,(hl)               ; 0, 8, 16: what the lens has back
        cp 24
        jr z,.given
        rrca
        ld b,a
        ld a,c
        and 3
        or b
        ld hl,.acts2
        jr .does
.open:  ld hl,sfxwake
        call sound
        jr .again
.ate:   or b                    ; it is all hers
        ret nz
.given: ld hl,stage
.leave: inc (hl)
        ld a,(hl)
        cp 4
        jr z,.gone
        cp 3
        ld hl,sfxwake
        call z,sound
.again: xor a
        ld (furl),a
        ld (act),a
        dec a
        ld (seen),a
        ret
.gone:  pop hl
        ld a,(again)
        or a
        ld a,M_FALENA
        jr z,.done
        ld hl,answer            ; and the lamp answers her
        push hl
        ld a,M_FALENA2
.done:
        call mark
        jp enter                ; the room as she left it

; D = her colour: what she has eaten.
.colour:
        push af
        ld a,(bosshp)
        ld d,$43
        cp 17
        jr nc,.hue
        ld d,$45
        cp 9
        jr nc,.hue
        ld d,$46
.hue:   pop af
        ret

; Do A.
.strike:
        ld c,a
        ld a,(burn+1)           ; a lamp, and nobody nearer
        or a
        jr z,.dives
        ld a,(dark)
        or a
        jr z,.dives
        set 1,c
.dives: bit 1,c
        jr z,.dust
        ld (ix+TIME),DIVE
        ld a,(again)
        or a
        jp nz,.hunt
        ld hl,SINK
        ld (foe0+VY),hl
        ld a,(perch)
        cp 2
        ld hl,160*256/DIVE
        jr z,$+5
        ld hl,-160*256/DIVE
        ld (foe0+VX),hl
.off:   xor a
        ld (furl),a
        ld hl,sfxdash
        call sound
.dust:  bit 0,c
        ret z
        ld de,0
        bit 2,c
        jr z,.fall
        ld a,40
        ld (gale),a
        ld a,(perch)
        ld de,$0080
        cp 2
        jr z,.fall
        ld de,-$0080
.fall:  ld iy,orb0
        ld b,2                  ; over her, and where she is going
        ld a,(aimx)
        add a,8
        ld c,a
        cp 229                  ; no corner is out of its reach
        jr c,.mote
        ld c,228
.mote:  ld a,c
        cp 231                  ; past the wall
        jr nc,.past
        ld (iy+ALIVE),1
        ld (iy+SPR),S_ORB0
        ld (iy+X),c
        ld (iy+Y),18
        ld (iy+VX),e
        ld (iy+VX+1),d
        ld (iy+VY),$C0
        ld (iy+VY+1),1
.past:  push de
        ld a,(face)
        rla
        ld a,40
        jr nc,$+4
        ld a,-40
        add a,c
        ld c,a
        ld de,OBJ
        add iy,de
        pop de
        djnz .mote
        ld hl,sfxspit
        jp sound

; Through the air and up again on the other side.
.fly:
        ld a,(ix+TIME)
        or a
        jr z,.sit
        cp DIVE/2
        call z,.low
.moves: ld (ix+SPR),S_FAL1
        call move
        ld hl,(foe0+VY)
        ld a,(deep)
        neg
        ld e,a
        ld d,-1
        add hl,de
        ld (foe0+VY),hl
        dec (ix+TIME)
        jp nz,bite
        ld a,(perch)
        xor 2^22
        ld (perch),a
        xor a
        ld (furl),a
.sit:   ld (ix+SPR),S_FAL0
        ld a,(perch)
        add a,a
        add a,a
        add a,a
        add a,20
        ld (ix+X),a
        ld (ix+Y),40
        jp bite

; Where she turns: at a lamp she stays and drinks, and shows her belly.
.low:   ld a,(again)
        or a
        ret z
        ld a,(sip)
        or a
        jr z,.away
        cp 2
        jr z,.sips
        ld a,2
        ld (sip),a
        ld a,(bosshp)           ; less time each time
        add a,a
        neg
        add a,112
        ld (burnt),a
.sips:  pop hl
        ld (ix+SPR),S_FAL0
        jp bite
.away:  ld a,(perch)
        add a,a
        add a,a
        add a,a
        cpl
        add a,232-20+1
; A is where to be in half a dive.
.reach: sub (ix+X)
        ld l,a
        sbc a,a
        ld h,a
        add hl,hl
        add hl,hl
        add hl,hl
        ld (foe0+VX),hl
        ret

; The second meeting. She dives at the last light she saw. In the dark that is a
; lamp, if one burns.
.hunt:  ld b,40
        ld a,(burn+1)
        or a
        jr z,.her
        ld a,(dark)
        or a
        jr z,.her
        ld a,1
        ld (sip),a
        ld hl,burnt
        ld (hl),255
        ld hl,(burn)
        ld a,(hl)
        sub 12
        inc hl
        inc hl
        ld b,(hl)
        jr .goes
.her:   ld a,(aimy)
        cp 100
        ld a,(aimx)
        jr nc,.goes
        ld b,21
.goes:  push af
        ld a,b
        ld (deep),a
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld (foe0+VY),hl
        pop af
        call .reach
        jp .off

; The lens is dark, and three lamps wait for an ember.
.return:
        ld hl,burn
        ld b,4
        xor a
.none0: ld (hl),a
        inc hl
        djnz .none0
        ld (bosshp),a
        ld a,2
        ld (perch),a            ; far from the door
        ld de,.lamps
        ld b,3
.wick:  push bc
        push de
        ld a,$06
        call .glow
        pop hl
        ld de,5
        add hl,de
        ex de,hl
        pop bc
        djnz .wick
        ret

; The lamps, and what she does with one.
.seek:  ld a,(burn+1)
        or a
        jr z,.dull
        ld a,(sip)              ; hit while she drinks: she gives it back
        cp 2
        jr nz,.burns
        ld a,(ix+LIFE)
        cp 200
        jr nc,.burns
        ld hl,bosshp
        ld a,(hl)
        add a,8
        ld (hl),a
        ld hl,sfxbreak
        ld a,$01
        jr .out
.burns: ld hl,burnt
        dec (hl)
        ret nz
        ld hl,sfxland
        ld a,$06
.out:   call sound
        ld de,(burn)
        call .glow
        xor a
        ld (burn+1),a
        ld (sip),a
        ret
.dull:  ld a,(shot2+ALIVE)      ; an ember, in the air or lying
        and $FE
        cp 2
        ret nz
        ld hl,(shot2+X-1)
        ld a,h
        add a,4
        ld b,a
        ld a,(shot2+Y)
        add a,4
        ld c,a
        ld hl,.lamps
.each:  ld d,(hl)
        inc d
        ret z
        dec d
        push hl
        inc hl
        ld e,(hl)
        inc hl
        inc hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,(hl)               ; spent?
        sub $06
        jr nz,.no
        ld hl,14<<8|14
        call near
        jr .not
.no:    or a
.not:   pop hl
        jr c,.kindled
        ld de,5
        add hl,de
        jr .each
.kindled:
        ld (burn),hl
        ex de,hl
        ld a,200
        ld (burnt),a
        ld a,1
        ld (shot2+TIME),a
        ld hl,sfxhit
        call sound
        ld a,$46
; Colour A for the lamp at DE, here and on the screen.
.glow:  inc de
        inc de
        inc de
        ex de,hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld l,e
        call .six
        ld a,d
        add a,$58-high ABASE
        ld d,a
        ld a,c
.six:   ld c,a
        ld h,d
        ld b,3
.three: ld (hl),c
        set 5,l
        ld (hl),c
        res 5,l
        inc l
        djnz .three
        ld l,e
        ret
; its middle, how steep the dive, its cells
.lamps: db 5*8+4,13*8,21
        dw ABASE+12*32+4
        db 26*8+4,13*8,21
        dw ABASE+12*32+25
        db 15*8+4,17*8,36
        dw ABASE+16*32+14
        db 255

; The wind of her wings.
.blow:  ld hl,gale
        ld a,(hl)
        or a
        ret z
        dec (hl)
        rra
        ret c
        ld a,(dash)
        or a
        ret nz
        ld a,(perch)
        ld d,2
        cp d
        jr z,$+4
        ld d,-2
        ld ix,hero
        call step
        ld ix,foe0
        ret

; A row of wing a frame or two, down from the top, or as many of nothing. The last
; time they are twice as large.
.furl:  ld a,(furl)
        cp 64
        ret nc
        ld a,(stage)
        cp 3
        ret z
        push bc
        cp 2                    ; the hero may stand before the large ones
        push af
        call z,renew
        ld a,(perch)            ; and anyone before the small ones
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
        call .row
        pop af
        ccf
        sbc a,a                 ; one a frame if large or in the air
        or (ix+TIME)
        call z,.row
        pop bc
        ret
.row:   ld hl,furl
        ld a,(hl)
        inc (hl)
        ld (.y),a
        ld a,(stage)
        cp 1
        jr z,.none
        jr nc,.make
        ld a,(ix+TIME)
        or a
        jr z,.make
.none:  ld hl,strip
        ld b,8
        ld (hl),0
        inc hl
        djnz $-3
        jr .small
.make:  ld a,(.y)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,WING
        add hl,de
        ld de,strip
        ld bc,4
        ldir
        ld h,d
        ld l,e
        ld b,4
.flip:  dec hl
        ld c,(hl)
        ld a,1
.bit:   rr c
        rla
        jr nc,.bit
        ld (de),a
        inc de
        djnz .flip
        ld a,(stage)
        cp 2
        jr z,.big
.small: ld a,(perch)
        ld bc,8
        call .where
        ld a,(.y)
        add a,16
        jr .lay
.big:   ld hl,strip+7           ; every dot twice
        ld de,strip+15
        ld b,8
.byte:  ld c,(hl)
        dec hl
        call .half
        call .half
        djnz .byte
        ld a,8
        ld c,16
        call .where
        ld a,(.y)
        add a,8
        add a,a
        call .lay
        ld a,(.y)
        add a,8
        add a,a
        inc a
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
.half:  REPT 4
        rr c
        rra
        sra a
        ENDR
        ld (de),a
        dec de
        ret
.y:     db 0

; Colour B by B cells from HL: D nearer the middle than C cells, E beyond.
; Both halves of a row at once, in the room and on the screen.
rings:  ld a,b
        srl a
        ld (.mid),a
        dec a
        ld (.half),a
        add a,a
        inc a
        ld (.width),a
        ld iyh,b
.row:   push hl
        push hl
        exx
        pop hl
        ld a,l
.width  EQU $+1
        add a,0
        ld c,a
        ld e,a
        ld b,h
        ld a,h
        add a,$58-high ABASE
        ld h,a
        ld d,a
        exx
        ld a,iyh
        dec a
.mid    EQU $+1
        sub 0
        jr nc,$+3
        cpl
        ld (.down),a
.half   EQU $+2
        ld iyl,0
.cell:  ld a,iyl
.down   EQU $+1
        ld b,0
        cp b                    ; the larger and half the smaller
        jr nc,.round
        ld a,b
        ld b,iyl
.round: srl b
        add a,b
        cp c
        ld a,d
        jr c,$+3
        ld a,e
        ld (hl),a
        inc l
        exx
        ld (hl),a
        inc l
        ld (bc),a
        dec c
        ld (de),a
        dec e
        exx
        dec iyl
        jp p,.cell
        pop hl
        ld a,l
        add a,32
        ld l,a
        jr nc,$+3
        inc h
        dec iyh
        jr nz,.row
        ret

        INCLUDE "map.inc"
