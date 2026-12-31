; Words: the black screen, the code of 20 letters, the names, the hour.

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
        ld a,1
        jr nz,.zone
.room:  ld hl,names
        ld a,(where)
        call line
        ld c,$47
        ld a,2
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

; Say what is at DE for five seconds: 16 letters, and 1 if the next 16 come after them.
tell:   ld hl,16
        add hl,de
        ld a,(hl)
        inc hl
        ld (more),hl
        ld hl,soon
        dec a
        jr nz,.last
        ld (hl),3
        jr .say
.last:  ld a,(hl)               ; the room's name still comes
        cp 3
        jr nz,.say
        ld (hl),0
.say:   ex de,hl
        ld c,$46
        ld a,250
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
        dec a
        jr z,arrive.room
        dec a
        ld de,(more)
        jr nz,tell
; What to do in this room, if there is a key to know and it is not done yet.
hint:   ld (soon),a
        ld a,(flee)             ; no time for it on the way out after Falena
        dec a
        ld c,a
        jp z,tone
        ld hl,hints
.next:  ld a,(hl)
        inc a
        ld c,a
        jp z,tone
        ld a,(where)
        xor (hl)
        ld c,a
        inc hl
        ld a,(powers)
        cpl
        and (hl)
        or c
        inc hl
        jr nz,.skip
        ld a,(hl)
        push hl
        call marked
        pop hl
        jr z,.skip
        inc hl
        ld a,(hl)
        dec hl
        push hl
        call marked
        pop hl
        jr nz,.skip
        inc hl
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        jp tell
.skip:  ld de,4
        add hl,de
        jr .next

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
