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

; The new room comes to the screen, from where she comes in. By a side it opens over black,
; eight columns a frame; by the floor or the roof it takes the place of the old one row by row,
; so a shaft of two rooms is one. Whoever fights waits behind a slow one, in silence.
unveil: ld hl,render            ; she is in it from the start
        call abroad
        ld a,(lair)
        or a
        jr nz,.boss
        ld a,(backy)
        ld bc,0<<8|1            ; the row, and the step
        cp 30-TALL
        jr z,.rows
        ld bc,21<<8|255
        cp 174-TALL
        jr z,.rows
        ld a,%01010101          ; the halves with a frame to wait for
        ld b,1
        jr .sides
.boss:  ld hl,T_HUSH
        ld a,B_HUSH
        call play
        call black
        ld a,255
        ld b,3
.sides: ld (.when),a
        ld a,b
        ld (.long),a
        call dots
        ld a,(hero+X)
        rrca
        rrca
        rrca
        and 31
        ld c,a
        ld b,0                  ; how far from her
.step:  push bc
.when   EQU $+1
        ld a,0
        rrca
        ld (.when),a
.long   EQU $+1
        ld b,0
        jr nc,.go
.wait:  halt
        djnz .wait
.go:    pop bc
        ld d,4
.pair:  ld a,c
        add a,b
        call .column
        ld a,c
        sub b
        call .column
        inc b
        dec d
        jr nz,.pair
        call .her
        bit 5,b
        jr z,.step
        ret
.rows:  ld e,22
.six:   halt
        ld d,6
.row:   push de
        push bc
        call .lay
        pop bc
        pop de
        ld a,b
        add a,c
        ld b,a
        dec e
        jr z,.her
        dec d
        jr nz,.row
        call .her
        jr .six
.her:   ld a,(hero+CUR+2)       ; hurt, she blinks: no one to colour
        or a
        ret z
        push bc
        push de
        ld ix,hero
        call colour
        pop de
        pop bc
        ret
; The colours of column A, if there is one.
.column:
        cp 32
        ret nc
        push bc
        push de
        ld l,a
        ld h,high ABASE
        ld bc,32
        ld e,22
.cell:  ld a,(hl)
        ld d,h
        ld (.to),a
        ld a,h
        sub high ABASE-$58
        ld h,a
.to     EQU $+1
        ld (hl),0
        ld h,d
        add hl,bc
        dec e
        jr nz,.cell
        pop de
        pop bc
        ret
; Row B, dots and colours.
.lay:   ld a,b
        add a,high BUF
        ld h,a
        ld l,0
        ld a,b
        add a,a
        add a,a
        add a,a
        push bc
        push hl
        call scraddr
        ex de,hl
        pop hl
        ld b,8
.line:  push bc
        push de
        call copy32
        pop de
        inc d
        pop bc
        djnz .line
        pop bc
        ld a,b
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
        ld e,a
        ld a,h
        sub high ABASE-$58
        ld d,a
        jp copy32

; A room is on the screen: does it begin here, go on, or end?
flight: xor a
        ld (tide),a
        ld ix,stones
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
        ld a,h                  ; the rows below are not of the room
        cp high (ABASE+704)
        jr nz,.cell
        ld a,l
        cp low (ABASE+704)
        jr nz,.cell
        ret
.out:   ld hl,flee
        res 1,(hl)
        ld a,M_DIM
        jp mark
; frames, colour, note
last3:  db 40,$01,0, 12,$46,126, 12,$01,0, 12,$46,159, 12,$01,0, 48,$46,189, 14,$06,0, 60,$01,0, 0

; She has answered. The sea comes in, and nothing hurts.
ascend: ld a,(ride)             ; carried in: her signs come when she is there
        ld (kind),a
        ld hl,flee
        ld c,(hl)
        ld (hl),4
        ld hl,10<<8|22
        ld (flood),hl
        push bc
        call sea
        pop bc
        ld a,(where)
        cp GREAT
        jp z,wane
        cp DEEP
        jr nz,.no
        ld a,FIRSTUP
        ld (pit),a
.no:    push bc
        ld a,(ride)
        or a
        call z,point
        pop bc
        bit 3,c                 ; she has just answered: that is heard first
        ret nz
        ld a,(where)
        cp DEEP
        jr c,.dry
        ld hl,T_SEA
        ld de,(playing)
        or a
        sbc hl,de
        add hl,de
        jp nz,utter.play
        ret
.dry:   ld a,c
        or a
        ret nz
        jp zone
rising: ld a,(ride)             ; then it is with her: see drown
        or a
        ret nz
        ld hl,kind
        cp (hl)
        ld (hl),a
        call nz,point
        call arrows
        ld a,(brim)
        or a
        ret z
        ld b,a
        ld a,(flood)
        cp b
        jp z,waves
        ld hl,lull              ; it comes in, a row at a time, the once
        dec (hl)
        ret nz
        ld (hl),10
        ld hl,flood
        dec (hl)
        ld a,(hl)
        jr wet

; How high the sea stands in this room: C is what flee was. Where she answers she sees it
; come; everywhere else it is there already. It stops under WEIGHT HOUSE.
sea:    xor a
        ld (brim),a
        ld a,(ride)             ; then it is under her: see drown
        or a
        ret nz
        ld a,(where)
        cp TOP1
        ret c
        ld a,18
        jr z,.high
        ld a,(where)
        cp DEEP
        ld a,15
        jr nc,.high
        ld a,5
.high:  ld (brim),a
        bit 3,c
        ret nz
        ld (flood),a
; Under the sea from row A down.
wet:    ld (tide),a
        ld b,a
        ld c,0
        ld a,high ABASE
        call cellof
.cell:  ld (hl),$0D
        push hl
        ld a,h
        sub high ABASE-$58
        ld h,a
        ld (hl),$0D
        pop hl
        inc hl
        ld a,h
        cp high (ABASE+704)
        jr nz,.cell
        ld a,l
        cp low (ABASE+704)
        jr nz,.cell
        ld a,(brim)
        cp b
        ret nz
; A line of foam along the top, where there is nothing, and not on her.
        ld c,0
.each:  ld a,(hero+X)
        rrca
        rrca
        rrca
        and 31
        ld e,a
        ld a,c
        sub e
        inc a
        cp 6
        jr c,.no
        ld a,high CELL
        call cellof
        ld a,(hl)
        or a
        jr nz,.no
        ld a,b
        add a,high BG
        ld h,a
        ld l,c
        ld de,32
        xor a
        push bc
        ld b,8
.line:  or (hl)
        add hl,de
        djnz .line
        pop bc
        or a
        ld hl,.pic
        call z,picto
.no:    inc c
        ld a,c
        cp 32
        jr nz,.each
        ret
.pic:   db 0,$20,$48,$06,0,0,0,0

; Its top is never still.
waves:  ld a,(clock)
        and 7
        ret nz
        ld hl,lull              ; a lamp lit in the sea has blue behind it: a row a time
        dec (hl)
        ld a,(hl)
        and 7
        ld hl,brim
        add a,(hl)
        cp 22
        jr nc,.top
        ld b,a
        ld c,0
.row:   ld a,high ABASE
        call cellof
        ld a,(hl)
        and $38
        jr nz,.wet
        ld a,(hl)
        and 7
        or 8
        ld e,a
        call tint
.wet:   inc c
        bit 5,c
        jr z,.row
.top:   ld a,(brim)
        ld b,a
        ld c,0
.each:  ld a,high CELL
        call cellof
        ld a,(hl)
        or a
        jr nz,.no
        ld a,(clock)
        rrca
        rrca
        rrca
        add a,c
        and 3
        ld e,$0D
        jr nz,$+4
        ld e,$4D
        call tint
.no:    inc c
        ld a,c
        cp 32
        jr nz,.each
        ret

; The last light asks, and what it says stays written over it: short, short, long. Under
; that is what she says, with her lamp. While she speaks it listens. No music: the
; three notes are all there is to hear.
ask:    ld a,8
        ld (flee),a
        ld hl,ask3
        ld (verse),hl
        ld hl,flood+1
        ld (hl),30
        xor a
        ld (bell),a
        ld (said),a
        ld (spoken),a
        ld (oops),a
        ld (fails),a
        dec a
        ld (lit),a
        ld a,(dark)
        ld (unlit),a
        ld hl,lantern
        ld bc,HERS<<8|13
        call picto
        call asking.lamp
        ld b,QUEST
        call slots.none
        ld b,HERS
        call slots.none
        ld hl,T_HUSH
        jr utter.play
QUEST   EQU ASKY-4              ; the rows
HERS    EQU ASKY-2
WHAT    EQU $3DF8               ; ?

; The words on row B in colour E.
slots:  ld a,b
        cp QUEST
        jr nz,.write
        ld a,(fails)
        cp 2
        ret c
.write: ld hl,.at
.next:  ld c,(hl)
        inc c
        dec c
        ret z
        inc hl
        call tint
        jr .next
.none:  ld e,$01
        ld a,(fails)
        cp 2
        jr c,slots
        ld e,$09
        jr slots
.at:    db 15,17,19,20,21,22,0

; The cell B, C in colour E for good.
tint:   push hl
        push de
        ld a,high ABASE
        call cellof
        ld d,(hl)               ; as it was
        ld (hl),e
        ld a,h
        sub high ABASE-$58
        ld h,a
        ld a,(hl)
        cp d
        jr z,.ours
        cp 5                    ; blue, with the signal on it
        jr nz,$+3               ; someone stands there
.ours:  ld (hl),e
        pop de
        pop hl
        ret

; Words of the talk: each holds until the next.
utter:  ld hl,.all
        add a,a
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
utter.play:
        ld a,B_HUSH
        jp play
utter.all:
        dw T_ASK1,T_ASK2,T_ASK3,T_SAY1,T_SAY2,T_SAY3
        ASSERT B_HUSH=B_ASK1 && B_ASK1=B_ASK3 && B_ASK3=B_SAY1 && B_SAY1=B_SAY3
        ASSERT B_SAY3=B_WRONG && B_WRONG=B_RIGHT && B_RIGHT=B_SEA

asking: ld hl,oops
        ld a,(hl)
        or a
        jr z,.right
        dec (hl)
        ld b,HERS
        call z,slots.none
.right: ld a,(lit)              ; she speaks: it listens
        inc a
        jr z,.its
        ld a,(dark)
        or a
        jr nz,.its
        ld a,150
        ld (lull),a
.its:   ld hl,lull
        dec (hl)
        jr nz,.hers
        ld hl,(verse)
        ld a,(hl)
        or a
        jr nz,$+5
        ld hl,ask3
        ld a,(hl)
        ld (lull),a
        inc hl
        ld e,(hl)
        inc hl
        ld a,(hl)
        inc hl
        ld (verse),hl
        ld (spoken),a
        cp 15
        call z,.anew
        ld bc,(ASKY-1)<<8|(ASKX-1)
.cell:  call tint
        inc c
        ld a,c
        cp ASKX+2
        jr nz,.cell
        ld c,ASKX-1
        inc b
        ld a,b
        cp ASKY+2
        jr nz,.cell
        ld a,(fails)            ; its words are written only for who needs it
        cp 2
        jr c,.sing
        ld bc,QUEST<<8|13
        call tint
        ld a,(spoken)
        ld c,a
        or a
        ld e,$76
        call nz,tint
.sing:
        ld a,(spoken)           ; and its note, or none
        or a
        ld hl,T_HUSH
        jr z,.quiet
        sub 15
        rra
        jr c,.hers              ; the long one goes on
        cp 3
        jr nc,.hers
        call utter
        jr .hers
.quiet: call utter.play
.hers:  ld a,(dark)
        ld hl,unlit
        cp (hl)
        ld (hl),a
        jr z,.same
        call .lamp
        ld a,150                ; what it said stays, for her to read
        ld (lull),a
        ld hl,ask3
        ld (verse),hl
        xor a
        ld (spoken),a
        ld b,QUEST
        ld e,$76
        call slots
        ld hl,T_HUSH
        ld a,(dark)
        or a
        jr nz,.out
        ld (lit),a
        ld a,(said)
        add a,3
        call utter
        ld a,(said)
        or a
        ret nz
        ld (oops),a
        ld b,HERS
        jp slots.none
.out:   call utter.play
        ld a,(lit)              ; it was short, or it says nothing
        ld hl,said
        inc a
        jr nz,.word
        ld (hl),a
        ret
.word:  ld a,(hl)
        cp 2
        jr z,.wrong
        inc (hl)
        ret
.same:  or a
        ret nz
        ld hl,lit
        ld a,(hl)
        inc a
        ret z
        ld (hl),a
        ld c,a
        ld a,(said)
        cp 2
        jr z,.long
        add a,a
        add a,15
        ld b,a
        ld a,c
        cp 50                   ; too long
        jr z,.wrong
        dec a
        ret nz
        ld c,b
.mark:  ld b,HERS
        ld e,$7F
        jp tint
.long:  ld a,c
        cp 70
        jr z,.heard
        ld b,18
.more:  inc b                   ; a cell every 17 frames, four of them
        sub 17
        jr z,.mark4
        jr nc,.more
        ret
.mark4: ld c,b
        ld a,c
        cp 23
        ret nc
        jr .mark
; That is not it. Low, and red, and she may begin again.
.wrong: ld hl,fails
        inc (hl)
        xor a
        ld (said),a
        dec a
        ld (lit),a
        ld a,40
        ld (oops),a
        ld hl,T_WRONG
        call utter.play
        ld b,HERS
        ld e,$52
        jp slots
.heard: ld b,HERS               ; long. She lets go
        ld e,$76
        call slots
        ld a,M_RISE
        call mark
        call ascend
        ld a,3
        ld (squat),a
        ld bc,(ASKX*8|1)<<8|ASKY*8
        call blaze
        ld hl,tsea
        call notice
        ld c,$4F
        call notice.tint
        ld a,2                  ; and then where to go
        ld (soon),a
        ld a,150
        ld (named),a
        ld hl,T_RIGHT
        jp utter.play
; It begins again, and so may she.
.anew:  push de
        ld b,QUEST
        call slots.none
        xor a
        ld (said),a
        ld b,HERS
        call slots.none
        ld a,(fails)
        cp 2
        jr c,.told
        ld hl,WHAT
        ld bc,QUEST<<8|13
        call picto
        ld a,(named)
        ld hl,soon
        or (hl)
        jr nz,.told
        ld (hl),2               ; the key again: see caption
        inc a
        ld (named),a
.told:  pop de
        ret
; Her lantern on the wall burns when hers does.
.lamp:  ld a,(dark)
        or a
        ld e,$47
        jr z,$+4
        ld e,$41
        ld bc,HERS<<8|13
        jp tint
; frames, colour of the light, column of the word
ask3:   db 12,$46,15, 14,$41,0, 12,$46,17, 14,$41,0
        db 12,$46,19, 12,$46,20, 12,$46,21, 12,$46,22, 150,$41,0, 0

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
        ld (shard+1),a
        ld (named),a            ; the last row is for this
        dec a
        ld (tolled),a
        ld a,30
        ld (fuse),a
        call sign
        ld a,(hl)
        ld (kind),a
        or a
        jr z,$+4                ; the lens breaks first
        ld a,17
        ld (gone1),a
        call point
        jp alarm
; The arrows of this room, if it has any.
point:  call sign
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld a,b
        or a
        ret z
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
        call picto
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
        jp arrows.now
; The picture at HL on cell B, C, heavier.
picto:  ld a,b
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
        jp settle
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
EAST    EQU $3DF0
UPWARD  EQU $3EF0
; room, how it goes, the first arrow, from there to the next, its picture
rooms4: db FLIGHT,SHATTER,5,16,-1,0
        dw WEST
        db WICKS,FIRE,4,16,-1,0
        dw WEST
        db ROPES,ROPE,8,14,0,1
        dw DOWN
        db DROPS,CRUMBLE,22,14,0,1
        dw DOWN
        ; and the way back up, once the last light is answered
        db ASKS,0,4,13,-1,0
        dw WEST
        db NADIR,0,4,13,-1,0
        dw WEST
        db DEEP,0,15,10,0,-1
        dw UPWARD
        db TOP1,0,19,6,0,-1
        dw UPWARD
        db TOP2,0,26,15,1,0
        dw EAST
        db TOP3,0,24,6,0,-1
        dw UPWARD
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
        call tint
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

; Something is found: see FEASTS in NOTES.md. Silence, and all is dark but her and what rises out of
; her hands; the great chord, and its name; the key, and what it does, twice; and the light
; goes back over the room from where she stands. Nothing moves meanwhile.
party:  ld a,(mend)
        or a
        jp nz,heal
        call hidden
        ld a,(clock)
        rra
        jr c,.ring
        ld hl,paces
        ld a,(hl)
        inc (hl)
        or a
        jr z,.dark
        cp 12
        jr z,.chord
        cp 36
        jr z,.burst
        cp 47
        jr z,.name
        cp 108
        jp z,.clear
        cp 119
        jp z,.light
        cp 132
        jp z,.over
        cp 50
        jp nc,.key
        cp 13
        jr c,.ring
        rra                     ; it rises
        jr c,.ring
        ld hl,lifted
        ld a,(hl)
        cp 18
        jp nc,.ring
        add a,2
        ld (hl),a
.hold:  call held
.ring:  ld a,(bangs)
        or a
        jp nz,bang.on
        ret
.chord: call answer
        ld a,S_AIMU
        ld (hero+SPR),a
        jp .ring
.clear: xor a                   ; the words go, and the light comes
        ld (veil),a
        ld a,(textrow)
        ld l,a
        add a,a
        add a,a
        add a,a
        ld c,a
        ld b,6*8
.back:  push bc
        ld a,c
        call lineof
        pop bc
        inc c
        djnz .back
        ld a,l
        call ring.row
        ld a,h
        add a,$58-high ABASE
        ld h,a
        ld b,6*32
.wipe:  ld (hl),0
        inc hl
        djnz .wipe
        call standing
.burst: ld a,1
        ld (bangs),a
        jp .ring
.dark:  call begins
        ld a,(item+ALIVE)       ; what she has more than one of is short
        cp 5
        jr nz,.hold
        ld a,12
        ld (paces),a
        jr .hold
.name:  call gift
        ld de,5
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        call large
        jp .ring
.light: call paintall
        jp .ring
.key:   cp 104
        jp nc,.ring
        sub 50
        call gift
        ld e,a
        inc hl
        ld a,(hl)               ; no key: no need to wait for one
        or a
        ld a,e
        jr nz,.does
        ld hl,paces
        ld a,(hl)
        cp 80
        jp nc,.ring
        ld (hl),80
        jp .ring
.does:  ld b,0                  ; six of these for each of four, twice
.six:   sub 6
        jr c,.part
        inc b
        jr .six
.part:  cp -6
        jp nz,.ring
        ld a,b
        cp 8
        jp nc,.ring
        and 3
        ld b,a
        call gesture
        jp .ring
.over:  ld ix,item              ; it is hers
        ld a,(ix+ALIVE)
        or a
        ld a,(ix+LIFE)
        call nz,marked
        jr z,$+6
        ld (ix+ALIVE),0
        ld a,1                  ; and the tune of the zone
        ld (fanfare),a
        jp heal.end

; Line A of BUF to the screen. Keeps HL.
lineof: push hl
        ld l,a
        ld h,0
        REPT 5
        add hl,hl
        ENDR
        ld de,BUF
        add hl,de
        ld a,c
        push hl
        call scraddr
        ex de,hl
        pop hl
        call copy32
        pop hl
        ret

; HL = what is said of the thing she holds: see gifts. Keeps A.
gift:   push af
        push bc
        ld a,(item+ALIVE)
        ld b,a
        ld hl,gifts-GIFT
        ld de,GIFT
.find:  add hl,de
        ld a,(hl)
        inc a
        jr z,.got               ; no item: the shot
        dec a
        cp b
        jr nz,.find
.got:   pop bc
        pop af
        ret

; All is dark, and she alone in it.
begins: call status
        ld a,S_IDLE
        ld (hero+SPR),a
        ld hl,T_HUSH
        ld a,B_HUSH
        call play
.heal:  xor a
        ld (lifted),a
        ld (bangs),a
        inc a
        ld (veil),a
        call here1
        ld a,(hero+X)
        ld (basex),a
        ld a,(hero+Y)
        ld (basey),a
        ld hl,shot0+ALIVE       ; what flew is gone, and nobody is seen
        ld de,OBJ
        ld b,3
.shot:  ld (hl),0
        add hl,de
        djnz .shot
        ld hl,foe0+INK
        ld b,7
.foe:   ld (hl),0
        add hl,de
        djnz .foe
        ld hl,$5800
        ld de,$5801
        ld bc,703
        ld (hl),0
        ldir
        ret

; She is where she was, and as she was.
standing:
        ld bc,0
        ld e,S_IDLE
; C right and B down of there, as picture E.
stance:   ld a,(basex)
        add a,c
        ld (hero+X),a
        ld a,(basey)
        add a,b
        ld (hero+Y),a
        ld a,e
        ld (hero+SPR),a
; The thing is over her head, as far as it has risen.
held:   ld a,(hero+X)
        add a,12                ; it is drawn on whole cells only
        and $F8
        ld (item+X),a
        ld a,(hero+Y)
        add a,6                 ; it ends on a whole row
        ld hl,lifted
        sub (hl)
        jr nc,$+3
        xor a
        ld (item+Y),a
        ld a,$46
        ld (item+INK),a
        ret

; Where a sprite was the room has its colours back: not yet.
hidden:  ld a,(veil)
        or a
        ret z
        ld a,(by)
        sub 6
        jr nc,$+3
        xor a
        ld b,11
.row:   cp 22
        ret nc
        push af
        push bc
        call ring.row
        ld a,(bx)
        sub 4
        jr nc,$+3
        xor a
        or l
        ld l,a
        ld b,9
.cell:  ld c,(hl)
        ld a,c
        cp $47
        jr z,.next
        push hl
        ld a,h
        sub high ABASE-$58
        ld h,a
        ld a,(hl)
        cp c
        jr nz,$+4
        ld (hl),0
        pop hl
.next:  inc l
        ld a,l
        and 31
        jr z,.edge
        djnz .cell
.edge:  pop bc
        pop af
        inc a
        djnz .row
        ret

; Part B of the gesture of the thing: what she does, and which of its keys are down.
gesture:
        call gift
        inc hl
        ld c,(hl)               ; the keys
        inc hl
        push hl
        inc hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,b
        add a,a
        add a,a
        ld e,a
        ld d,0
        add hl,de
        ld a,c
        ld e,(hl)               ; picture, right, down, keys down
        inc hl
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld d,(hl)
        push af
        push de
        call stance
        pop de
        pop af
        ld hl,hero+INK
        ld (hl),$47
        bit 7,d
        jr z,$+4
        ld (hl),$41
        pop hl
        ld b,(hl)               ; the column of the first
        ld c,a
        ld a,d
        and 1
        ld a,c
        call .cap
        ld a,(hl)
        add a,4
        ld b,a
        bit 7,c                 ; the other, if there is one
        ret z
        ld a,d
        and 2
        ld a,"M"+128
; The key A in column B, held down if the zero flag is clear. SPACE is long.
.cap:   push bc
        push de
        push hl
        ld e,b
        ld c,$78
        jr z,$+4
        ld c,$70
        and 127
        ld b,3
        ld hl,.text
        ld (.text+1),a
        cp "_"
        jr nz,$+7
        ld b,7
        ld hl,.space
        ld a,(textrow)
        add a,3
        ld d,a
        push de
        push bc
        call .void
        inc d
        call leaf.put
        pop bc
        pop de
        inc d
        inc d
        call .void
        pop hl
        pop de
        pop bc
        ret
.void:  push hl
        push de
        push bc
        ld hl,.blank
        call leaf.put
        pop bc
        pop de
        pop hl
        ret
.text:  db "   "
.space: db " SPACE "
.blank: db "       "

; Letters of two by two cells: the rows are off those she is in. HL = column, how many, letters.
large:  ld a,(basey)
        cp 124-TALL
        ld a,1
        jr nc,$+4
        ld a,16
        ld (textrow),a
        ld d,a
        ld e,(hl)
        inc hl
        ld b,(hl)
        inc hl
.at:    push bc
        ld a,(hl)
        inc hl
        push hl
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld bc,$3C00
        add hl,bc
        push de
        call .half
        pop de
        push de
        inc d
        call .half
        pop de
        inc e
        inc e
        pop hl
        pop bc
        djnz .at
        ret
; Four lines of the letter HL, in the two cells of row D, column E.
.half:  ld a,d
        and $18
        or $40
        ld b,a
        ld a,d
        rrca
        rrca
        rrca
        ld c,a
        and $E0
        or e
        ld e,a
        ld a,c
        and 3
        or $58
        ld d,a
        ld a,$47
        ld (de),a
        inc e
        ld (de),a
        dec e
        ld d,b
        ld b,4
.line:  push bc
        ld a,(hl)
        inc hl
        ld c,a
        srl a
        or c                    ; heavier
        push hl
        ld c,a
        ld b,8
.wide:  rl c                    ; every bit twice
        push af
        adc hl,hl
        pop af
        adc hl,hl
        djnz .wide
        ld a,h
        ld (de),a
        inc d
        ld (de),a
        inc e
        ld a,l
        ld (de),a
        dec d
        ld (de),a
        dec e
        inc d
        inc d
        pop hl
        pop bc
        djnz .line
        ret

; What can be found: its kind, its key, where that is drawn, what she does, its name.
; 128 on a key: it is held, and M pressed.
GIFT    EQU 7
gifts:  db 3,"_",12
        dw .ember,.nember
        db 4,"A"+128,12
        dw .gleam,.ngleam
        db SAIL,"M",14
        dw .sail,.nsail
        db SNUFF,"F",14
        dw .snuff,.nsnuff
        db 5,0,0
        dw 0,.nvial
        db 255,"_",12
        dw .shot,.nshot
.nember: db 11,5,"EMBER"
.ngleam: db 11,5,"GLEAM"
.nsail: db 12,4,"SAIL"
.nsnuff: db 11,5,"SNUFF"
.nvial: db 7,9,"MORE LIFE"
.nshot: db 11,5,"FLAME"
.nkept: db 6,10,"LIGHT KEPT"
; picture, right, down, 1 or 2 for the key that is down, 128 for a lamp that is out
.ember: db S_IDLE,0,0,1, S_IDLE2,0,0,1, S_SHOT,0,0,0, S_IDLE,0,0,0
.gleam: db S_IDLE,0,0,1, S_DASH,8,0,3, S_DASH,16,0,3, S_IDLE,0,0,0
.sail:  db S_JUMP,0,-12,1, S_SAIL,0,-22,1, S_SAIL,0,-12,1, S_IDLE,0,0,0
.snuff: db S_IDLE,0,0,129, S_IDLE,0,0,128, S_IDLE,0,0,1, S_IDLE,0,0,0
.shot:  db S_SHOT,0,0,1, S_IDLE,0,0,0, S_SHOT,0,0,1, S_IDLE,0,0,0

; The rings are around her.
here1:  ld a,(hero+X)
        add a,12
        rrca
        rrca
        rrca
        and 31
        ld (bx),a
        ld a,(hero+Y)
        add a,TALL/2
        rrca
        rrca
        rrca
        and 31
        ld (by),a
        ret

; A lamp to come back to, in the same way but shorter: its flame grows, and gives her life again,
; a flame at a time.
heal:   call hidden
        ld a,(clock)
        rra
        jp c,party.ring
        ld hl,paces
        ld a,(hl)
        inc (hl)
        or a
        jr z,.dark
        ld de,.small
        cp 4
        jr z,.grow
        cp 8
        jr z,.burns
        cp 20
        jr z,.kept
        cp 50
        jr z,.done
        cp 12
        jr c,.ring
        ld hl,lifted            ; every third pace
        inc (hl)
        ld a,(hl)
        cp 3
        jr c,.ring
        ld (hl),0
        ld hl,(hp)              ; and maxhp
        ld a,l
        cp h
        jr nc,.full
        inc a
        ld (hp),a
        call status
        ld hl,sfxfill
        call sound
.ring:  jp party.ring
.full:  ld hl,mend
        bit 1,(hl)
        jr nz,.ring
        ld (hl),2
        ld hl,sfxitem
        call sound
        jr .ring
.dark:  call begins.heal
        ld de,.spark
.grow:  call .stamp
        jr .ring
.burns: ld hl,(hearth)          ; as large as the one of her life
        ld bc,$5800-ABASE-64
        add hl,bc
        ld de,flare
        call .half
        ld bc,32
        add hl,bc
        call .half
        jp party.burst
.kept:  ld hl,gifts.nkept
        call large
        jr .ring
.done:  ld a,(maxhp)
        ld (hp),a
        call paintall
.end:   xor a
        ld (paces),a
        ld (bangs),a
        ld (veil),a
        ld (mend),a
        ld (fest),a
        out ($FE),a
        ret
; The flame DE on the lamp: only on the screen.
.half:  push hl
        ld (hl),$46
        inc l
        ld (hl),$46
        dec l
        call .pixels
        call lives.half
        pop hl
        ret
.stamp: ld hl,(hearth)
        ld bc,$5800-ABASE-32
        add hl,bc
        ld (hl),$46
        call .pixels
        ld b,8
.line:  ld a,(de)
        ld (hl),a
        inc de
        inc h
        djnz .line
        ret
; From the colour of a cell to its pixels.
.pixels:
        ld a,h
        and 3
        add a,a
        add a,a
        add a,a
        or $40
        ld h,a
        ret
.spark: db 0,0,0,0,0,$10,$18,0
.small: db 0,0,$08,$18,$18,$3C,$18,0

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
        or a                    ; the dark of party
        jr z,.ours
        and $38                 ; light from before
        jr z,.no
.ours:  ld a,(veil)             ; it leaves the dark behind it
        or a
        jr z,$+4
        ld b,0
        ld a,c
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

; The rock loses its colour, row by row, in each room its own way, and the floor is left.
; In THE LENS the glass goes first.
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
        push af
        call .row
        ld c,$41
        call .paint
        pop af
        inc a
        cp 34                   ; the next one burns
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
.row:   sub 17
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
; The cell at HL in ABASE in colour C, if it is rock.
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
        ld a,(de)
        dec a                   ; ROCK
        ret nz
        ld a,d
        sub high CELL-$58
        ld d,a
        ld a,(de)
        cp (hl)
        ld (hl),c
        jr z,.burn
        cp 5                    ; blue, with the signal on it
        ret nz                  ; someone stands there
.burn:  ld a,c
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
        jp z,.over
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

tsea:   db "THE SEA COMES IN"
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
        add a,TALL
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
        cp TALL+4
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
brim:   db 0                    ; the row where the sea stands, 0 none
paces:  db 0                    ; of party and heal
veil:   db 0                    ; 1 while the room is hidden
lifted: db 0                    ; how far over her head the thing is; of heal, paces to the next flame
basex:  db 0                    ; where she stood
basey:  db 0
textrow: db 0                   ; of the large letters
fails:  db 0                    ; twice wrong, and it is written what is asked
spoken: db 0                    ; the word it says, 0 none
oops:   db 0                    ; frames her mistake is still seen
lit:    db 0                    ; frames her lamp has burnt
unlit:  db 0                    ; dark, a frame ago
