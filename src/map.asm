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
        ld de,8
        ld b,16
        call print
        ld hl,$5800+8
        ld c,$47
        call tone.on
        ld hl,tcode
        ld de,1<<8
        ld b,TCODE
        call print
        ld hl,$5800+32
        ld bc,TCODE<<8|$05
        call tone.l
        call encode             ; what to write down before the plug is pulled
        ld d,2
        ld c,$05
        call write
        ld hl,basics            ; the keys she always has
        ld de,20<<8|1
        ld b,BASICS
        call print
        ld hl,$5800+20*32+1
        ld bc,BASICS<<8|$45
        call tone.l
        ld hl,vials             ; what there is to find, and how much of it she has
        ld bc,VIALS<<8
        ld de,tvials
        call tally
        ld de,5<<8|20
        call .found
        ld hl,keepers
        ld bc,KEEPERS<<8
        ld de,tkeeps
        call tally
        ld de,7<<8|20
        call .found
        ld hl,there
        ld de,3<<8|20
        call .found
        call remain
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
        call wardens
        call goal               ; a star where she is awaited, dark while hers is lit
        ld (count),a
        call seat
        ld hl,BOXH/2*32+BOXW/2
        add hl,de
        call beacon
        ld c,$47
        jr nc,$+4
        ld c,0
        ld de,$3C00+"*"*8
        call stamp
        call input
        ld a,(press)
        or a
        jr nz,.close
        ld a,$FB                ; T: the title, but only if she says so twice
        in a,($FE)
        and 16
        ld hl,tsure
        call z,doubt
        ld a,$7F                ; N: no
        in a,($FE)
        and 8
        call z,remain
        ld a,(tsure+11)         ; Y: yes, if it was asked
        ld b,a
        ld a,$DF
        in a,($FE)
        cpl
        and b
        jp z,.draw
        call cls
        jp quit
.close: call paintall
        ld ix,hero              ; colours of what stands there
        xor a
        ld (press),a
        ld (ticks),a
        ret

; Print the 11 letters at HL on row D, for good.
.found: push de
        ld b,11
        call print
        pop de
        ld l,d                  ; row D
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h
        or $58
        ld h,a
        ld d,0
        add hl,de
        ld bc,11<<8|$45
        jp tone.l

; The last line of the map: the way out, or the question. (tsure+11) = the bit of Y
; if it is the question.
remain: ld hl,tleave
        xor a
        jr doubt.set
doubt:  ld a,16
.set:   ld (tsure+11),a
        ld de,19<<8
        jp map.found

; Count in the text DE how many of the B marks at HL are there. HL = the text.
tally:  ld c,"0"
        inc b
        jr .in
.l:     push bc
        push de
        push hl
        ld a,(hl)
        call marked
        pop hl
        pop de
        pop bc
        jr z,$+3
        inc c
        inc hl
.in:    djnz .l
        ld hl,8
        add hl,de
        ld (hl),c
        ex de,hl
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
skills: db 0,8,"MM WINGS",9,7,"S GLEAM",17,7,"G EMBER",25,7,"F SNUFF",0,8," M SAIL ",255 ; over the wings
there:  db "* GO HERE  "
tvials: db "VIALS   0/",VIALS+"0"
tkeeps: db "KEEPERS 0/",KEEPERS+"0"
tleave: db " T QUIT    "
tsure:  db " QUIT? Y/N ",0
tcode:  db "SAVE CODE: TYPE IT ON THE TITLE"
TCODE   EQU $-tcode
basics: db "OP MOVE QAW AIM M JUMP SPC FIRE"
BASICS  EQU $-basics

tend:   db "  IT IS MORNING "
; What tell says: 16 letters, and 1 if the next line comes after.
tfail:  db "YOUR LIGHT FAILS",0
tlamp:  db "LIT: RETURN HERE",0
tshoot: db "  SHOOT: SPACE  ",1
        db "AIM: Q UP A DOWN",1
        db "W: AIM UP AHEAD ",1
        db "OR ARROWS, Z, X ",0
twings: db " WINGS: M TWICE ",0
tember: db " EMBER: HOLD G  ",1
        db "LET GO: IT FLIES",0
tdash:  db "  GLEAM: KEY S  ",1
        db "PASSES THE GLASS",0
tsail:  db "  SAIL: HOLD M  ",1
        db "RISES IN HOT AIR",0
tsnuff: db " LAMP OUT: KEY F",1
        db "  F LIGHTS IT   ",1
        db " FALENA IS BACK ",0
tmouth: db "LIGHT ITS MOUTH ",0
twisp:  db " NEEDS EMBER: G ",0
tlure:  db "PUT OUT YOURS: F",0
tglass: db " CROSS GLASS: S ",0
tsips:  db "NOW SHOOT: SPACE",0
ttank:  db "   MORE LIFE    ",0
tlift:  db "HOLD Q: GO UP   ",0     ; by weight
        db "HOLD A: GO DOWN ",0
        db "HOLD Q UP A DOWN",0

