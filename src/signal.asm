; What runs every frame but draws nothing and pages nothing. It lives in a bank
; that the screen does not slow down. Go there with swift.

each:   call shimmer
        call player
        call creatures
; The tune follows the danger. A zone begins with its bass alone; what is awake
; brings the drums and the melody; when it is not, the drums go. The melody does not
; come back once the boss of the zone is done. sound.asm changes on the half bar.
score:  ld a,(knock)
        dec a
        ld hl,sfxknock
        call z,sound
        ld a,(clock)
        and 7
        ret nz
        ld hl,layer
        bit 7,(hl)
        ret z
        ld ix,foe0
        ld de,OBJ
        ld b,4
.foe:   bit 6,(ix+INK)          ; bright is awake
        jr z,.no
        ld a,(ix+ALIVE)
        call trait
        or a
        jr nz,.up
.no:    add ix,de
        djnz .foe
        ld hl,layer
        set 0,(hl)
        ret
.up:    ld a,(layer)
        and 128|64
        ld c,a
        rrca
        rrca
        rrca
        rrca
        rrca
        and 2
        or c
        ld (layer),a
        ret

; Short, short, long, dark: every fourth bar light falls through the scenery,
; a row a frame, down to the ground. Only the screen changes: ABASE says what to
; go back to.
signal: call omen
        ld a,(bars)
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
        ld a,(sham)
        or a
        call nz,.wall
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

; The light goes through false rock as well: that is what gives it away. A = its side.
.wall:  push hl
        push de
        ld c,a
        ld a,l
        and $E0
        or c
        ld l,a
        ld e,a
        ld c,h
        inc h
        inc h
        inc h
        ASSERT CELL-ABASE = 3*256
        ld a,(hl)
        ld h,c
        dec a                   ; true rock over it and under
        jr z,.true
        call .half
        dec l
        dec e
        call .half
.true:  pop de
        pop hl
        ret
.half:  ld a,(de)
        bit 0,b
        jr nz,.back
        cp (hl)                 ; someone stands there
        ret nz
        ld a,7
        ld (de),a
        ret
.back:  cp 7
        ret nz
        ld a,(hl)
        ld (de),a
        ret

; The sign over the door of one who is still there. It says what they all say,
; short, short, long, and once she is near it does not look away.
omen:   ld hl,(sigil)
        ld a,h
        or a
        ret z
        ld a,(hero+X)
        rrca
        rrca
        rrca
        and 31
        xor l
        and 16                  ; the same half of the room
        ld c,$47
        jr z,.hue
        ld a,(beat)
        ld c,$42
        cp 9
        jr c,.hue
        cp 60
        jr nc,.rest
        cp 36
        jr nc,.hue
        sub 18
        cp 9
        jr c,.hue
.rest:  ld c,$02
.hue:   ld a,c
        ld (hl),a
        inc l
        ld (hl),a
        ld de,31
        add hl,de
        ld (hl),a
        inc l
        ld (hl),a
        ret

; Barriers flicker, and items shine once a bar.
shimmer:
        ld a,(clock)
        and 3
        ret nz
        ld a,(clock)
        rrca
        rrca
        and 3
        ld e,a
        ld d,0
        ld hl,.tints
        add hl,de
        ld c,(hl)
        ld a,(sham)             ; the glass behind false rock does not
        or a
        jr nz,.item
        ld hl,ABASE+13*32
        ld a,(CELL+13*32)       ; to the west
        cp BARRIER
        call z,.post
        ld hl,ABASE+13*32+30
        ld a,(CELL+13*32+30)    ; to the east
        cp BARRIER
        call z,.post
.item:  ld a,(beat)
        cp 12
        ld a,$46
        jr nc,$+4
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
