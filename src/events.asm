; What happens to Vesper, and to whoever is in it: the way out after Falena.
; It lives at the end of a bank, with what it remembers. It may call anything
; but what changes the bank, and may jump to that.

; flee: 0 nothing, 1 the lamps go out, 128 she falls, out of it,
;       2 the great lamp goes out, 4 the sea lifts her, 8 the last light asks,
;       16 no time is left.
NOTE    EQU $5B28               ; in the printer's buffer: a sound two frames long
HIDES   EQU $5B30               ; and what each stone hides, 10 bytes a cell
LAMPS   EQU 12
STONES  EQU 4                   ; that fall at once
WIDE    EQU 5                   ; cells, at most
STONE4  EQU 8                   ; bytes a stone: time, column, row, width, cell,
                                ; frames for the next row, where HIDES

; A room is on the screen: does it begin here, go on, or end?
flight: ld ix,stones
        ld de,STONE4
        ld b,STONES
.none:  ld (ix+0),d
        add ix,de
        djnz .none
        ld hl,flee
        ld a,(hl)
        and $E5                 ; she left before it was over: again, then
        ld (hl),a
        ld a,M_RISE
        call marked
        jp nz,ascend
        ld hl,flee
        ld a,(hl)
        or a
        jr nz,.going
        ld a,(where)
        cp ASKS
        jp z,ask
        ld a,M_FALENA
        call marked
        ret z
        ld a,(where)
        cp GREAT
        jp z,wane
        cp FLIGHT
        ret nz
        ld a,M_FLED
        call marked
        ret nz
        ld a,1
        ld (flee),a
        ld hl,255<<8            ; no lamp out, and the first bar makes 0
        ld (spent),hl
        ld a,l
        ld (bell),a
        ld (doom),a
        dec a
        ld (heard),a
        ld a,116
        call .back
        ld a,B_ESCAPE1
        ld hl,T_ESCAPE1
        call play
        call .on
        ld a,1                  ; the first blast is the lens itself
        ld (bangs),a
        ld a,16
        ld (bx),a
        ld a,8
        ld (by),a
        ld hl,sfxwake
        jp sound
; Who falls comes back to this room, at height A.
.back:  ld (campy),a
        ld a,(hero+X)
        ld (campx),a
        ld a,(where)
        inc a
        ld (camp),a
        ret
.going: ld a,(where)
        bit 7,(hl)
        jr z,.run
        ld (hl),0               ; she never landed: so be it
        ret
.run:   cp HAVEN
        jr nz,.on
        ld (hl),128
        ld a,M_FLED
        call mark
        ld a,2
        call .back
        ld a,B_WIND             ; in the middle of the fall all is cut
        ld hl,T_WIND
        jp play

.on:    ld hl,places            ; no lamp of Vesper answers now
        ld (spot),hl
        ld hl,cues-1            ; what waits in this room
        ld a,(where)
        ld c,a
.find:  inc hl
        ld a,(hl)
        inc hl
        ld (cue),hl
        ld b,(hl)
        inc hl
        ld de,5
        cp 255
        jr z,.lamps             ; the end counts none
.arm:   inc hl
        cp c
        call z,.ready
        add hl,de
        dec hl
        djnz .arm
        dec hl
        cp c
        jr nz,.find
.lamps: ld a,LAMPS-1
.each:  push af
        call gutter
        ld de,lantern
        ld h,high BG
        ld b,8
.line:  ld a,(de)
        ld (hl),a
        inc de
        ld a,l
        add a,32
        ld l,a
        djnz .line
        call settle
        pop af
        dec a
        jp p,.each
        jp signs
; HL = the frames of a cue of this room. One with no place has fallen already, that high.
.ready: res 7,(hl)
        dec hl
        ld e,(hl)
        dec e
        ld e,5
        inc hl
        ret nz
        push af
        push bc
        push de
        push hl
        ld a,(hl)
        set 7,(hl)              ; and will not again
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld l,(hl)
        ld h,a
.row:   push hl
        push bc
.cell:  push hl
        push bc
        ld l,c                  ; the stone of the ceiling above it and of the
        ld h,high BG+1          ; floor below, in turn
        bit 0,b
        jr z,$+4
        ld h,high BG+19
        ld e,c
        ld a,b
        add a,high BG
        ld d,a
        ld b,8
.copy:  ld a,(hl)
        ld (de),a
        ld a,l
        add a,32
        ld l,a
        ld e,a
        djnz .copy
        pop bc
        push bc
        ld a,high CELL
        call cellof
        ld (hl),ROCK
        ld hl,ABASE+32
        ld a,c
        add a,l
        ld l,a
        ld d,(hl)
        ld a,high ABASE
        call cellof
        ld (hl),d
        call settle
        pop bc
        inc c
        pop hl
        dec l
        jr nz,.cell
        pop bc
        inc b
        pop hl
        dec h
        jr nz,.row
        pop hl
        pop de
        pop bc
        pop af
        ret
; Lamp A in its colour. Leaves B, C and L at its cell.
gutter: ld hl,spent
        cp (hl)
        ld e,$46
        jr nc,$+4
        ld e,$01
.ink:   add a,a
        add a,4
        ld c,a
        ld b,0
        ld l,a
        ld h,high ABASE
        ld (hl),e
        ld h,$58
        ld (hl),e
        ret

; The great lamp has no lens now. Seen once, the first time she comes back.
wane:   ld a,M_DIM
        call marked
        ret nz
        ld hl,last3
        ld (verse),hl
        ld a,75
        ld (lull),a
        xor a
        ld (bell),a
        ld hl,flee
        set 1,(hl)
        bit 2,(hl)
        ret nz
        jp zone
; It says short, short, long once more, and then the dark that ends it.
waning: call toll
        ld a,72                 ; the light that falls through the scenery waits: see signal
        ld (fall),a
        ld hl,lull
        dec (hl)
        ret nz
        ld hl,(verse)
        ld a,(hl)
        or a
        jr z,.out
        ld (lull),a
        inc hl
        ld c,(hl)
        inc hl
        ld a,(hl)
        inc hl
        ld (verse),hl
        or a
        jr z,.mute
        ld l,a
        ld h,0
        ld (knell),hl
        ld a,60
        ld (bell),a
; The scenery in colour C, but where someone stands.
.mute:  ld hl,ABASE
        ld de,CELL
.cell:  ld a,(de)
        or a
        jr nz,.no
        ld a,(hl)
        cp $47
        jr z,.no
        ld (hl),c
        ld b,a
        push hl
        ld a,h
        sub high ABASE-$58
        ld h,a
        ld a,(hl)
        cp b
        jr nz,$+3
        ld (hl),c
        pop hl
.no:    inc de
        inc hl
        ld a,h
        cp high CELL
        jr nz,.cell
        ret
.out:   ld hl,flee
        res 1,(hl)
        ld a,M_DIM
        jp mark
; frames, colour, note
last3:  db 40,$01,0, 12,$46,126, 12,$01,0, 12,$46,159, 12,$01,0, 48,$46,189, 14,$06,0, 60,$01,0, 0

; She has answered. The sea comes in, and nothing hurts.
ascend: ld hl,flee
        ld c,(hl)
        ld (hl),4
        ld hl,48<<8|22
        ld (flood),hl
        ld a,(where)
        cp GREAT
        jp z,wane
        cp DEEP
        jr nz,.no
        ld a,FIRSTUP
        ld (pit),a
.no:    ld a,c
        or a
        ret nz
        jp zone
rising: ld a,(ride)             ; then it is with her: see drown
        or a
        ret nz
        ld a,(where)
        cp DEEP
        ret c
        ld hl,lull
        dec (hl)
        ret nz
        ld (hl),48
        ld hl,flood             ; to her feet, and no more
        ld a,(hl)
        cp 18
        ret z
        dec (hl)
        dec a
        ld b,a
        ld c,0
        ld a,high ABASE
        call cellof
        ld a,h
        sub high ABASE-$58
        ld d,a
        ld e,l
        ld a,$0D
        ld b,32
.cell:  ld (hl),a
        ld (de),a
        inc hl
        inc de
        djnz .cell
        ret

; The last light says short, short, long, again and again. She says it back with hers.
ask:    ld a,8
        ld (flee),a
        ld hl,ask3
        ld (verse),hl
        ld hl,flood+1
        ld (hl),30
        xor a
        ld (bell),a
        ld (said),a
        dec a
        ld (lit),a
        ld a,(dark)
        ld (unlit),a
        jp zone
asking: call toll
        ld hl,lull
        dec (hl)
        jr nz,.hers
        ld hl,(verse)
        ld a,(hl)
        or a
        jr nz,$+6
        ld hl,ask3
        ld a,(hl)
        ld (lull),a
        inc hl
        ld c,(hl)
        inc hl
        ld (verse),hl
        ld hl,ABASE+ASKY*32+ASKX-33
        ld a,3
.row:   ld b,3
        push af
.cell:  ld a,h
        sub high ABASE-$58
        ld d,a
        ld e,l
        ld a,(de)
        cp (hl)
        jr nz,$+4               ; someone stands there
        ld a,c
        ld (de),a
        ld (hl),c
        inc hl
        djnz .cell
        ld de,29
        add hl,de
        pop af
        dec a
        jr nz,.row
.hers:  ld a,(dark)
        ld hl,unlit
        cp (hl)
        ld (hl),a
        ld hl,lit
        jr z,.same
        or a
        jr nz,.out
        ld (hl),a               ; it burns: the note it stands for
        ld a,(said)
        ld hl,tones
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld l,(hl)
        ld h,0
        ld (knell),hl
        ld a,60
        ld (bell),a
        ret
.out:   ld a,(hl)               ; it was short, or it says nothing
        ld hl,said
        cp 50
        jr nc,.again
        inc (hl)
        ld a,(hl)
        cp 3
        ret c
.again: ld (hl),0
        ret
.same:  or a
        ret nz
        inc (hl)
        jr nz,$+3
        dec (hl)
        ld a,(said)
        cp 2
        ret nz
        ld a,(hl)
        cp 70
        ret nz
        ld a,M_RISE             ; long. She lets go
        call mark
        call ascend
        ld a,3
        ld (squat),a
        ld bc,(ASKX*8|1)<<8|ASKY*8
        call blaze
        ld hl,sfxhit
        jp sound
; frames, colour
ask3:   db 12,$46, 14,$41, 12,$46, 14,$41, 48,$46, 100,$41, 0

; Once a frame, while flee is not 0.
fleeing:
        ld hl,flee
        bit 1,(hl)
        jp nz,waning
        bit 2,(hl)
        jp nz,rising
        bit 3,(hl)
        jp nz,asking
        bit 7,(hl)
        jr z,.run
        ld a,(air)              ; silence until her feet are on the ground
        or a
        ret nz
        ld (hl),a
        jp zone
.run:   ld a,(over)
        or a
        jr z,.alive
        ld (hl),0
        ret
.alive: ld a,(doom)
        or a
        jp nz,finale
        ld a,(bars)
        ld hl,heard
        cp (hl)
        ld (hl),a
        call nz,tock
        ld a,(past)
        inc a
        jr z,.same
        and 3
        jr nz,.same
        ld a,(beat)             ; the last half bar of four: the next tune waits
        cp 48
        jr c,.same
        ld a,(past)
        inc a
        rrca                    ; two bytes for four bars
        ld hl,runs-2
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        or h
        jr z,.same
        ld a,B_ESCAPE1|$10
        ld (nextbank),a
        di
        ld (next),hl
        ei
        ld (playing),hl
.same:  ld a,(beat)             ; the next one to go gutters
        cp 60
        jr c,.steady
        ld a,(past)
        and 3
        cp 2
        jr z,.steady
        ld a,(clock)
        and 4
        ld e,$46
        jr z,$+4
        ld e,$06
        ld a,(spent)
        call gutter.ink
.steady:
        call toll
        call alarm
        call arrows
        call bang
        call decay
        call watch
        xor a
        ld (busy),a
        ld ix,stones
        ld b,STONES
.stone: push bc
        ld a,(ix+0)
        or a
        call nz,stone
        ld de,STONE4
        add ix,de
        pop bc
        djnz .stone
        ret

; ---- what she sees of it: where to go, how long, and Vesper going

; The room as she comes in: its arrows, and how it will go.
signs:  xor a
        ld (bangs),a
        ld (stay),a
        ld (gone1),a
        ld (shard+1),a
        ld (named),a            ; the last row is for this
        dec a
        ld (tolled),a
        ld a,30
        ld (fuse),a
        call sign
        ld a,(hl)
        ld (kind),a
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld a,b
        or a
        jp z,alarm
        ld e,(hl)               ; one more column, or row
        inc hl
        ld d,(hl)
        inc hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,3
.each:  push af
        push hl
        push de
        ld a,b
        add a,high BG
        ld d,a
        ld e,c
        push bc
        ld b,8
.line:  ld a,(hl)
        srl a
        or (hl)
        ld (de),a
        inc hl
        ld a,e
        add a,32
        ld e,a
        djnz .line
        pop bc
        call settle
        pop de
        ld a,c
        add a,e
        ld c,a
        ld a,b
        add a,d
        ld b,a
        pop hl
        pop af
        dec a
        jr nz,.each
        call arrows.now
        jp alarm
; HL = what is known of this room.
sign:   ld a,(where)
        ld hl,rooms4-SIGN
        ld de,SIGN
.next:  add hl,de
        cp (hl)
        jr z,.this
        bit 7,(hl)              ; the last: she went astray
        jr z,.next
.this:  inc hl
        ret
SIGN    EQU 8
SHATTER   EQU 0
FIRE    EQU 1
ROPE    EQU 2
CRUMBLE    EQU 3
WEST    EQU $3DE0               ; < and v, as the ROM draws them
DOWN    EQU $3FB0
; room, how it goes, the first arrow, from there to the next, its picture
rooms4: db FLIGHT,SHATTER,5,16,-1,0
        dw WEST
        db WICKS,FIRE,4,16,-1,0
        dw WEST
        db ROPES,ROPE,8,14,0,1
        dw DOWN
        db DROPS,CRUMBLE,22,14,0,1
        dw DOWN
        db 255,FIRE,0,0,0,0     ; no arrows
        dw 0

; They light one after the other, the way she must go.
arrows: ld a,(clock)
        and 7
        ret nz
.now:   call sign
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld a,b
        or a
        ret z
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld a,(clock)
        rrca
        rrca
        rrca
        and 3
        ld l,a
        ld h,3
.each:  push hl
        ld a,l
        or a
        ld l,$46                ; signs, black on yellow
        jr nz,$+4
        ld l,$70
        push de
        ld e,l
        ld a,high ABASE
        call cellof
        ld d,(hl)               ; as it was
        ld (hl),e
        ld a,h
        sub high ABASE-$58
        ld h,a
        ld a,(hl)
        cp d
        jr nz,$+3               ; someone stands there
        ld (hl),e
        pop de
        ld a,c
        add a,e
        ld c,a
        ld a,b
        add a,d
        ld b,a
        pop hl
        dec l
        dec h
        jr nz,.each
        ret

; Twice a bar: what to do, and how long there is to do it.
alarm:  ld a,(past)
        inc a
        jr z,.at
        dec a
        add a,a
        ld b,a
        ld a,(beat)
        cp 48
        ccf
        ld a,b
        adc a,0
.at:    ld hl,tolled
        cp (hl)
        ret z
        ld (hl),a
        ld hl,stay
        inc (hl)
        ld c,a
        ld a,(where)
        cp FLIGHT
        jr nz,.way
        ld a,c
        cp 3
        ld hl,tfalls
        jp c,notice
.way:   ld a,2*16               ; about a second each
        sub c
        push af
        ld hl,secs
        ld (hl),"0"-1
.tens:  inc (hl)
        sub 10
        jr nc,.tens
        add a,10+"0"
        inc hl
        ld (hl),a
        call sign
        ld de,6
        add hl,de               ; the picture says which way
        ld a,(hl)
        cp high WEST
        ld hl,twest
        jr z,.write
        cp high DOWN
        ld hl,tdown
        jr z,.write
        ld hl,tback
.write:
        ld b,14
        call notice.some
        ld hl,secs
        ld b,2
        call print
        pop af
        cp 11
        ld c,$57
        jr nc,.tint
        rra
        ld hl,sfxjump
        call sound
        jr c,.tint
        ld c,$72
.tint:  call notice.tint
        ld a,(stay)             ; who stays is looked for
        cp 8
        ret c
        rra
        ret c
; A stone over her head, that breaks on whatever it meets.
hunt:   ld a,(hero+X)
        add a,4
        rrca
        rrca
        rrca
        and 31
        cp 27
        jr c,$+4
        ld a,26
        ld c,a
        ld b,1
        ld a,high CELL
        call cellof
        ld a,ROCK
        cp (hl)
        ret nz
        inc hl
        cp (hl)
        ret nz
        inc hl
        cp (hl)
        ret nz
        ld hl,prey
        ld (hl),40
        inc hl
        ld (hl),c
        dec hl
        ld a,1
        ld (rage),a
        call loose
        xor a
        ld (rage),a
        ret
; The 16 letters at HL on the last row, white on red.
notice:   ld b,16
        call .some
        ld c,$57
.tint:  ld hl,$5800+22*32+8
        ld b,16
.l:     ld (hl),c
        inc hl
        djnz .l
        ret
.some:  ld de,22<<8|8
        jp print

; A = any number.
chance: push hl
        ld hl,dice
        ld a,r
        add a,(hl)
        rrca
        ld (hl),a
        pop hl
        ret

; Now here, now there, a ring of light. Sooner and sooner. It hurts nobody.
bang:  ld a,(bangs)
        or a
        jr nz,.on
        ld hl,fuse
        dec (hl)
        ret nz
        ld a,(tolled)
        neg
        add a,40
        add a,a
        ld (hl),a
        call chance
        and 15
        add a,8
        ld (bx),a
        call chance
        and 7
        add a,5
        ld (by),a
        ld a,1
        ld (bangs),a
        ld hl,sfxbreak
        call sound
        ld a,(air)
        or a
        jr nz,.on
        ld a,3
        ld (squat),a
.on:    ld a,(clock)            ; half of it a frame
        rra
        ld a,(bangs)
        jr c,.cool
        ld c,$7F
        call ring
        ld c,$76
        jr ring
.cool:  ld hl,bangs
        inc (hl)
        cp 11
        jr c,$+4
        ld (hl),0
        ld hl,.edge-1
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        out ($FE),a
        ld a,(bangs)
        sub 3
        jr nc,$+4
        ld a,8                  ; it has just ended
        ld c,0
        jr ring
.edge:  db 7,7,6,6,2,2,0,0,0,0,0
; A circle A cells wide around the middle of it, in colour C, or as it was if C is 0.
; A goes down one.
ring:   push af
        cp 9
        jr nc,.none
        ld hl,.rounds
        ld e,a
        inc e
.find:  dec e
        jr z,.at
.skip:  bit 7,(hl)
        inc hl
        jr z,.skip
        jr .find
.at:    ld a,(hl)
        ld d,a
        res 7,d
        push hl
        call .four
        ld a,d                  ; and across
        ld d,e
        ld e,a
        call .four
        ld e,d
        pop hl
        inc e
        bit 7,(hl)
        inc hl
        jr z,.at
.none:  pop af
        dec a
        ret
; For each size, how far out it is 0, 1, 2 rows from the middle, up to the slant.
.rounds:
        db 128, 1,129, 2,130, 3,3,130, 4,4,131, 5,5,5,132, 6,6,6,5,132, 7,7,7,6,133, 8,8,8,7,7,134
; D columns and E rows from the middle, all four ways.
.four:  ld a,(by)
        add a,e
        call .two
        ld a,(by)
        sub e
.two:   cp 22
        ret nc
        call .row
        ld a,(bx)
        add a,d
        cp 32
        call c,.cell
        ld a,(bx)
        sub d
        cp 32
        ret nc
; Colour C for column A of the row HL is in, if nobody is there.
.cell:  ld b,a
        ld a,l
        and $E0
        or b
        ld l,a
        ld b,(hl)
        ld a,h
        sub high ABASE-$58
        ld h,a
        ld a,(hl)
        cp b
        jr z,.ours
        and $38                 ; light from before
        jr z,.no
.ours:  ld a,c
        or a
        jr nz,$+3
        ld a,b
        ld (hl),a
.no:    ld a,h
        add a,high ABASE-$58
        ld h,a
        ret
.row:   rrca
        rrca
        rrca
        ld l,a
        and 3
        add a,high ABASE
        ld h,a
        ret
; The same for the cell of row A, column D.
dot:    call ring.row
        ld a,d
        jr ring.cell

; The scenery goes, in each room its own way.
; Then the rock itself loses its colour, row by row, and the floor is left.
decay:  ld a,(kind)
        or a
        jr nz,.rows
        call .glass
        ld a,(tolled)
        inc a
        cp 13
        ret c
        ld hl,gone1
        ld a,(hl)
        or a
        jr nz,.rows
        ld (hl),17
.rows:  ld a,(clock)
        and 15
        ret nz
        ld hl,gone1
        ld a,(hl)
        cp 34
        ret nc
        inc (hl)
        ld c,0
        cp 17
        jr c,$+4
        ld c,$41
        push af
        call .row
        call .paint
        pop af
        inc a
        cp 17                   ; the next one burns
        ret z
        cp 34
        ret z
        call .row
        ld c,$46
.paint:        push bc
        ld a,c
        ld c,0
        push af
        ld a,high ABASE
        call cellof
        pop af
        ld c,a
        ld b,32
.cell:  call .one
        inc l
        djnz .cell
        pop bc
        ret
; B = the row that goes in turn A.
.row:   cp 17
        jr c,$+4
        sub 17
        ld b,a
        ld a,(kind)
        cp ROPE
        ld a,b
        jr z,.mid
        jr c,.up
        inc b                   ; from the top down
        ret
.up:    ld a,17                 ; from the ground up, as fire does
        sub b
        ld b,a
        ret
.mid:   rra                     ; it parts in the middle
        ld b,a
        jr c,.low
        ld a,9
        sub b
        ld b,a
        ret
.low:   ld a,10
        add a,b
        ld b,a
        ret
; The cell at HL in ABASE in colour C, if it is scenery.
.one:   ld a,(hl)
        cp $47
        ret z
        or a
        ret z
        ld d,h
        ld e,l
        ld a,h
        add a,high CELL-high ABASE
        ld d,a
        ld a,(gone1)
        cp 18
        ld a,(de)
        jr c,.free
        dec a                   ; ROCK
.free:  or a
        ret nz
        ld a,d
        sub high CELL-$58
        ld d,a
        ld a,(de)
        cp (hl)
        ld (hl),c
        ret nz                  ; someone stands there
        ld a,c
        ld (de),a
        ret
; Glass: a piece shines, and is no more.
.glass: ld a,(clock)
        and 1
        ret nz
        ld a,(shard+1)
        or a
        ld b,a
        ld a,(shard)
        ld d,a
        ld a,b
        ld c,0
        call nz,dot
        call chance
        and 15
        add a,8
        ld (shard),a
        ld c,a
        call chance
        and 15
        ld b,a
        ld (shard+1),a
        ld a,high ABASE
        call cellof
        push hl
        ld a,(hl)
        and $47
        cp 1
        pop hl
        jr c,.miss
        bit 6,a
        jr nz,.miss
        push bc
        ld c,$7F
        ld d,(hl)
        call .shine
        pop bc
        ret
.miss:  xor a
        ld (shard+1),a
        ret
.shine: ld a,h
        add a,high CELL-high ABASE
        ld d,a
        ld e,l
        ld a,(de)
        or a
        jr nz,.miss
        ld a,d
        sub high CELL-$58
        ld d,a
        ld a,(de)
        cp (hl)
        ld (hl),0
        ret nz
        ld a,c
        ld (de),a
        ret

; No time is left. All of it is white, and cools; then the dark closes, as ever. No
; flicker: some eyes must not see that.
finale: dec a
        ld (doom),a
        jr z,.over
        rra
        ret c
        rra
        rra
        and 7
        ld hl,.hues
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        push af
        rrca
        rrca
        rrca
        and 7
        out ($FE),a
        pop af
        ld hl,$5800
        ld de,$5801
        ld bc,703
        ld (hl),a
        ldir
        ret
.over:  out ($FE),a
        ld hl,ABASE
        ld de,$5800
        ld bc,704
        ldir
        ld hl,tlate
        ld de,10<<8|8
        ld b,16
        call print
        ld a,16
        ld (flee),a
        ld a,2
        ld (over),a
        ld a,100
        ld (wait),a
        ret
.hues:  db $52,$72,$76,$7E,$7F

tfalls: db "VESPER COLLAPSES"
twest:  db "RUN WEST <<<  "
tdown:  db "RUN DOWN vvv  "
tback:  db "TURN BACK     "
tlate:  db "  OUT OF TIME   "
secs:  db "00"

; Four bars a tune: a lamp goes at the second, the third and the end. Short, short, long.
tock:   ld hl,past
        inc (hl)
        ret z
        ld a,(hl)
        and 3
        cp 3
        ret z
        ld hl,spent
        ld a,(hl)
        inc (hl)
        push af
        call gutter
        pop af
        ld b,-1                 ; its note: A, F, D, and each three an octave lower
.three: inc b
        sub 3
        jr nc,.three
        add a,3
        ld hl,tones
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld l,(hl)
        ld h,0
        inc b
        jr .in
.low:   add hl,hl
.in:    djnz .low
        ld (knell),hl
        ld a,60
        ld (bell),a
        ld a,(spent)
        cp LAMPS
        ret nz
        ld a,40                 ; the last: Vesper goes, and she with it
        ld (doom),a
        ld hl,sfxhurt
        jp sound

; The note of the lamp fades, a frame at a time, under any louder sound.
toll:   ld hl,bell
        ld a,(hl)
        or a
        ret z
        dec (hl)
        ld b,a
        ld a,(sfx+1)
        or a
        jr z,.free
        cp high NOTE
        ret nz
.free:  ld a,b
        add a,a
        add a,a
        and $F0
        ld hl,(knell)
        or h
        ld h,a
        di
        ld (NOTE),hl
        ld (NOTE+3),hl
        ld a,255
        ld (NOTE+2),a
        ld (NOTE+5),a
        ld hl,0
        ld (NOTE+6),hl
        ld hl,NOTE
        ld (sfx),hl
        ld (sfxnow),hl
        ei
        ret

; Has she come to where something falls? A cue is a place, frames of warning,
; column, row and width. The place is a column she goes left of, with 128 right
; of, or 64 for the ledge itself, stood on. 1 is for what fell before she came.
watch:  ld hl,(cue)
        ld b,(hl)
        inc hl
        ld a,b
        or a
        ret z
.next:  push bc
        push hl
        ld c,(hl)
        inc hl
        bit 7,(hl)
        jr nz,.no
        push hl
        call here
        pop hl
        call c,loose
.no:    pop hl
        ld de,5
        add hl,de
        pop bc
        djnz .next
        ret
; Carry if she is at place C. HL = the frames of its cue.
here:   ld a,(hero+X)
        add a,12
        rrca
        rrca
        rrca
        and 31
        ld e,a
        bit 6,c
        jr nz,.ledge
        bit 7,c
        jr nz,.right
        cp c
        ret
.right: ld a,c
        and 31
        cp e
        ret
.ledge: ld a,(air)
        or a
        ret nz
        ld a,e
        inc hl
        sub (hl)
        jr c,.not
        inc hl
        ld d,a
        ld a,(hero+Y)
        add a,28
        rrca
        rrca
        rrca
        and 31
        cp (hl)
        jr nz,.not
        inc hl
        ld a,d
        cp (hl)
        ret
.not:   or a
        ret
; HL = the frames of a cue: a stone, or a ledge, begins to give.
loose:  ld ix,stones
        ld de,HIDES
        ld b,STONES
.free:  ld a,(ix+0)
        or a
        jr z,.this
        push de
        ld de,STONE4
        add ix,de
        pop de
        ld a,e
        add a,WIDE*10
        ld e,a
        djnz .free
        ret                     ; later, then
.this:  ld (ix+6),e
        ld a,(rage)
        ld (ix+7),a
        ld a,(hl)
        ld (ix+0),a
        set 7,(hl)
        inc hl
        ld c,(hl)
        ld (ix+1),c
        inc hl
        ld b,(hl)
        ld (ix+2),b
        inc hl
        ld a,(hl)
        ld (ix+3),a
        ld (ix+5),0
        push af
        ld a,high CELL
        call cellof
        pop af
        ld l,(hl)
        ld (ix+4),l
        ld h,a                  ; rock leaves rock behind, a ledge nothing
.cell:  push hl
        push bc
        ld a,l
        cp PLANK
        jr z,.bare
        ld a,b
        add a,high BG
        ld h,a
        ld l,c
        ld b,8
.line:  ld a,(hl)
        ld (de),a
        inc de
        ld a,l
        add a,32
        ld l,a
        djnz .line
        pop bc
        push bc
        ld a,high ABASE
        call cellof
        ld a,(hl)
        ld (de),a
        inc de
        ld a,ROCK
        jr .kept
.bare:  ld b,8
        xor a
.zero:  ld (de),a
        inc de
        djnz .zero
        ld a,$47
        ld (de),a
        inc de
        xor a
.kept:  ld (de),a
        inc de
        pop bc
        inc c
        pop hl
        dec h
        jr nz,.cell
        ld hl,sfxrock
        jp sound

; Stone IX: it warns, red as all that hurts, then falls a row at a time.
stone:  dec (ix+0)
        jr z,.fall
        ld a,(ix+5)
        or a
        ret nz
        ld b,(ix+2)
        ld c,(ix+1)
        ld a,high ABASE
        call cellof
        ld b,(ix+3)
.warn:  ld a,(clock)
        and 4
        ld c,$42
        jr z,$+3
        ld c,(hl)
        ld a,h
        ld e,l
        sub high ABASE-$58
        ld d,a
        ld a,c
        ld (de),a
        inc l
        djnz .warn
        ret
.fall:  ld hl,busy              ; one a frame: they are heavy
        ld a,(hl)
        ld (hl),1
        or a
        jr z,.turn
        ld (ix+0),1
        ret
.turn:  ld b,(ix+2)
        ld a,b
        cp 21                   ; out of the room
        jp z,gone
        inc b
        ld c,(ix+1)
        ld a,high CELL
        call cellof
        ld b,(ix+3)
.below: ld a,(hl)
        or a
        jr z,.air
        cp HOT
        jr z,.air
        cp WICK
        jr nz,.land
.air:   inc l
        djnz .below
        ld a,(ix+4)
        cp PLANK
        jr z,.down
        ld a,(ix+2)             ; is it her head that is below?
        inc a
        add a,a
        add a,a
        add a,a
        ld c,a
        ld a,(hero+Y)
        neg
        add a,c
        add a,4
        cp 32
        jr nc,.down
        ld a,(ix+1)
        add a,a
        add a,a
        add a,a
        ld b,a
        ld a,(hero+X)
        add a,15
        sub b
        jr c,.down
        ld e,a
        ld a,(ix+3)
        add a,a
        add a,a
        add a,a
        add a,7
        ld d,a
        ld a,e
        cp d
        jr nc,.down
        ld a,(ix+3)
        add a,a
        add a,a
        add a,b
        ld b,a
        call wound
.smash: ld hl,sfxbreak
        call sound
        jr gone
.land:  cp PLANK                ; a stone breaks on a ledge: no rock one cell thick
        jr nz,.firm             ; may hang in the air, for her steps would miss it
        cp (ix+4)
        jr nz,.smash
.firm:  ld a,(ix+7)
        or a
        jr nz,.smash
        call redo
        ld hl,sfxhit
        call sound
        ld a,(air)              ; and the ground is felt
        or a
        ret nz
        ld a,3
        ld (squat),a
        ret
.down:  ld a,(ix+5)             ; faster and faster
        or a
        jr nz,$+4
        ld a,8
        dec a
        cp 3
        jr nc,$+4
        ld a,3
        ld (ix+5),a
        inc a
        srl a
        ld (ix+0),a
        ld hl,sink
        call cells6
        inc (ix+2)
; Whoever is drawn in its columns is drawn again.
redo:   ld iy,hero
        ld b,NOBJ
        ld de,OBJ
.one:   ld a,(iy+CUR)           ; 4 columns at most
        sub (ix+1)
        add a,3
        ld c,a
        ld a,(ix+3)
        add a,2
        cp c
        jr c,.no
        ld (iy+CUR+7),254       ; as renew does
.no:    add iy,de
        djnz .one
        ret
; Put back what it hides, and be no more.
gone:   ld (ix+0),0
        ld hl,back
        call cells6
        jr redo

; Do HL for each cell of the stone: B, C the cell, DE what it hides.
cells6: ld (.do),hl
        ld b,(ix+2)
        ld c,(ix+1)
        ld e,(ix+6)
        ld d,high HIDES
        ld a,(ix+3)
.cell:  push af
        push bc
.do     EQU $+1
        call 0
        pop bc
        inc c
        pop af
        dec a
        jr nz,.cell
        ret
; The cell goes down a row; what it hid comes back, and it hides the next.
sink:   ld a,b
        add a,high BG
        ld h,a
        ld l,c
        push bc
        ld bc,256
        ld a,8
.line:  push af
        call trade
        ld a,l
        add a,32
        ld l,a
        pop af
        dec a
        jr nz,.line
        pop bc
        ld a,high ABASE
        call cellof
        push bc
        ld bc,32
        call trade
        pop bc
        ld a,high CELL
        call cellof
        push bc
        ld bc,32
        call trade
        pop bc
        call settle
        inc b
        jr settle
back:   ld a,b
        add a,high BG
        ld h,a
        ld l,c
        push bc
        ld b,8
.line:  ld a,(de)
        ld (hl),a
        inc de
        ld a,l
        add a,32
        ld l,a
        djnz .line
        pop bc
        ld a,high ABASE
        call cellof
        ld a,(de)
        ld (hl),a
        inc de
        ld a,high CELL
        call cellof
        ld a,(de)
        ld (hl),a
        inc de
; Cell B, C as it is in BG, to BUF and the screen.
settle: push de
        push bc
        ld a,b
        add a,high BG
        ld h,a
        ld l,c
        add a,high BUF-high BG
        ld d,a
        ld e,c
        ld a,b
        push af
        ld b,8
.buf:   ld a,(hl)
        ld (de),a
        ld a,l
        add a,32
        ld l,a
        ld e,a
        djnz .buf
        pop af
        ld b,a
        and $18
        or $40
        ld d,a
        ld a,b
        rrca
        rrca
        rrca
        and $E0
        or c
        ld e,a
        ld b,8
.scr:   ld a,(hl)
        ld (de),a
        inc d
        ld a,l
        add a,32
        ld l,a
        djnz .scr
        pop bc
        ld a,high ABASE
        call cellof
        ld a,(hl)
        ld d,a
        ld a,h
        sub high ABASE-$58
        ld h,a
        ld (hl),d
        pop de
        ret
; (DE) to HL, HL to HL+BC, and that to (DE).
trade:  ld a,(hl)
        ld (.held),a
        ld a,(de)
        ld (hl),a
        add hl,bc
        ld a,(hl)
        ld (de),a
.held   EQU $+1
        ld (hl),0
        or a
        sbc hl,bc
        inc de
        ret
; HL = cell B, C in the table that begins at A * 256.
cellof: push de
        ld d,a
        ld a,b
        rrca
        rrca
        rrca
        ld l,a
        and 3
        add a,d
        ld h,a
        ld a,l
        and $E0
        or c
        ld l,a
        pop de
        ret

lantern: db $18,$24,$7E,$42,$5A,$5A,$7E,$00
tones:  db 126,159,189
runs:   dw T_ESCAPE2,T_ESCAPE3,T_ESCAPE4,0
        INCLUDE "events.inc"
stones:                         ; of 5B30, 5B62, 5B94, 5BC6
        ds STONE4*STONES
spent:  db 0                    ; lamps out. These two together, see flight
past: db 0                   ; bars since it began, 255 none yet
heard:  db 0                    ; the last bar it knows of
bell:   db 0                    ; how long the note still sounds
knell:  dw 0
tolled: db 0                    ; half bars gone when the line was last said
stay:   db 0                    ; half bars in this room
kind:   db 0                    ; how this room goes
gone1:  db 0                    ; how far it has gone
bangs:  db 0                    ; the blast: its age, 0 none
bx:     db 0
by:     db 0
fuse:   db 0                    ; frames to the next
shard:  dw 0                    ; column and row of the glass that breaks now
doom:   db 0                    ; frames of the last blast of all
rage:   db 0                    ; 1 for a stone that leaves nothing
prey:   db 0,0,1,3              ; a cue of its own: frames, column, row, width
dice:   db 1
busy:   db 0                    ; a stone has moved in this frame
cue:    dw 0
verse:  dw 0                    ; of last3
flood:  db 0                    ; the first row under the sea. These two together
lull:   db 0                    ; frames of the verse, or of the sea
said:   db 0                    ; how much of it she has said
lit:    db 0                    ; frames her lamp has burnt
unlit:  db 0                    ; dark, a frame ago
