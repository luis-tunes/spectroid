; What moves without being anyone: it lives at the end of a bank, and may call
; anything but what changes the bank. Each is entered once a frame.

; The hero's picture, from what the hero does.
pose:   ld b,$47
        ld a,(dark)             ; her lamp is out
        or a
        jr z,$+4
        ld b,$41
        ld a,(safe)             ; hurt puts the light out for a while
        or a
        jr z,.ink
        ld b,$07
        cp 48
        jr c,.ink
        ld b,$42
.ink:   ld (ix+INK),b
        cp 48
        ld a,S_HURT
        jp nc,.show
        ld a,(gun)              ; a shot is felt
        cp 12
        jr nz,.still
        ld hl,squat
        ld a,(hl)
        cp 2
        jr nc,.still
        ld (hl),2
.still: ld a,(aim)              ; the lamp up or down, unless running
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
        jp z,.show
        dec c
        ld a,S_AIMU
        jp z,.show
        ld a,S_AIMD
        jp .show
.ahead: ld a,(air)
        or a
        jr z,.floor
        ld a,(gun)
        or a
        ld a,S_SHOT
        jp nz,.show
        ld a,(powers)           ; the sail, open for as long as jump is held
        and 16
        jr z,.bare
        ld a,(pad)
        and 4
        jr z,.bare
        ld a,(ix+X)
        add a,12
        ld b,a
        ld a,(ix+Y)
        add a,27
        ld c,a
        call cellat
        cp HOT
        jr z,.sail
        bit 7,(ix+VY+1)
        jr nz,.bare
.sail:  ld a,(clock)            ; her legs swing below it
        and 16
        jr z,$+7
        ld a,1
        ld (squat),a
        ld a,S_SAIL
        jp .show
.bare:  ld a,(ix+VY+1)
        rla
        ld a,S_JUMP
        jp c,.show
        ld a,S_FALL
        jp .show
.floor: ld a,(stride)
        or a
        jr z,.idle
        srl a
        srl a
        add a,a
        add a,S_RUN0
        jr .show
.idle:  ld a,(gun)
        or a
        ld a,S_SHOT
        jr nz,.show
        ld a,(fanfare)          ; something was found, or lit: hold up the lamp
        cp 90
        ld a,S_AIMU
        jr nc,.show
        ld a,(bars)             ; the eyes know the signal: short, short, long
        rra
        ld a,S_IDLE
        jr nc,.show
        ld a,(beat)
        cp 36
        jr nc,.long
        cp 18
        jr c,$+4
        sub 18
        cp 7
        jr .eyes
.long:  cp 54
.eyes:  ld a,S_IDLE2
        jr c,.show
        ld a,S_IDLE
.show:  ld c,a
        ld a,(face)
        rla
        jr nc,$+3
        inc c
        ld (ix+SPR),c
        ret
