; Fifty times a second: the clock, the tune and the effect.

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
