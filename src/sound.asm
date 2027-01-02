; The player. It lives in the bank of the tunes, behind the effects, and the
; interrupt calls it there. The format is in music.py, whose frames() does the
; same sums, so the two can be compared.

; A voice, at IX
WAIT    EQU 0                   ; frames until the next token
HOLD    EQU 1                   ; frames until the next byte of the instrument
PAT     EQU 2                   ; where it reads
INS     EQU 4                   ; where the instrument reads
KIND     EQU 6                   ; the instrument of the notes to come
BASE    EQU 8                   ; period of the note, 0 none
PER     EQU 10                  ; what is heard
LEN     EQU 12
ATT     EQU 13
MOVE    EQU 14
VOL     EQU 15
MIX     EQU 16                  ; 8 no noise, 1 no tone
VOICE   EQU 17

BOW     EQU 10                  ; how loud the others may be under a heavy effect

music:  push ix
        ld a,(left)
        or a
        jr nz,.frame
        ld hl,(song)            ; a bar: three voices, and how far the bass moves
.line:  ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,d
        or a
        jr nz,.bar
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jr .line
.bar:   ld (va+PAT),de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld (vb+PAT),de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld (vc+PAT),de
        ld a,(hl)
        inc hl
        ld (va+MOVE),a
        ld (song),hl
        xor a
        ld (va+WAIT),a
        ld (vb+WAIT),a
        ld (vc+WAIT),a
        ld (va+ATT),a
        ld (vb+ATT),a
        ld (vc+ATT),a
        ld a,96
.frame: dec a
        ld (left),a
        cp 95
        jr z,.turn
        cp 47
        jr nz,.keep
.turn:  ld a,(layer)
        ld (mute),a
.keep:  ld a,255
        ld (regs+5),a
        ld ix,va
        call voice
        ld (regs),hl
        ld (regs+2),a
        ld ix,vb
        call voice
        ld (regs+6),hl
        ld (regs+8),a
        ld ix,vc
        call voice
        ld (regs+11),hl
        ld (regs+13),a
        ld hl,(buzz)
        ld (regs+3),hl
        ld a,(noise)
        ld (regs+9),a
        ld a,(vc+MIX)
        add a,a
        ld hl,vb+MIX
        or (hl)
        add a,a
        ld hl,va+MIX
        or (hl)
        ld (regs+10),a
        pop ix
        ld a,(mute)
        ld c,0
        rra
        jr nc,.loud
        ld hl,regs+8
        ld (hl),c
.loud:  rra
        ret nc
        ld hl,regs+13
        ld (hl),c
        ret

; One frame of a voice: its period to HL, its volume to A.
voice:  ld a,(ix+WAIT)
        or a
        jp nz,.on
        ld l,(ix+PAT)
        ld h,(ix+PAT+1)
.token: ld a,(hl)
        inc hl
        cp 96
        jr c,.note
        cp 112
        jr c,.len
        cp 128
        jr c,.att
        cp 160
        jr c,.ins
        cp 192
        jr nc,.go
        sub 160                 ; an instrument alone
        call .which
        ld (ix+INS),e
        ld (ix+INS+1),d
        ld de,0
        jr .base
.len:   sub 95
        add a,a
        ld c,a
        add a,a
        add a,c
        ld (ix+LEN),a
        jr .token
.att:   sub 112
        ld (ix+ATT),a
        jr .token
.ins:   sub 128
        call .which
        ld (ix+KIND),e
        ld (ix+KIND+1),d
        jr .token
.which: ex de,hl
        ld hl,TABLE
        call .word
        ex de,hl
        ret
.word:  add a,a                 ; word A of the table at HL
        ld c,a
        ld b,0
        add hl,bc
        ld c,(hl)
        inc hl
        ld h,(hl)
        ld l,c
        ret
.note:  add a,(ix+MOVE)
        ex de,hl
        ld hl,NOTES
        call .word
        ex de,hl
        ld (ix+PER),e
        ld (ix+PER+1),d
        ld a,(ix+KIND)
        ld (ix+INS),a
        ld a,(ix+KIND+1)
        ld (ix+INS+1),a
.base:  ld (ix+BASE),e
        ld (ix+BASE+1),d
        ld (ix+HOLD),0
.go:    ld (ix+PAT),l
        ld (ix+PAT+1),h
        ld a,(ix+LEN)
.on:    dec a
        ld (ix+WAIT),a
        ld a,(ix+HOLD)
        or a
        jr z,.new
        dec (ix+HOLD)
        jp .end
.new:   ld l,(ix+INS)
        ld h,(ix+INS+1)
.byte:  ld a,(hl)
        inc hl
        cp 128
        jr c,.sound
        cp 192
        jr c,.rest
        cp 255
        jr z,.buzz
        cpl                     ; 192 less A: back
        add a,193
        ld e,a
        ld d,255
        add hl,de
        jr .byte
.rest:  sub 129
        ld (ix+HOLD),a
        jp .keep
.buzz:  push hl                 ; the envelope as the wave, the tone an octave over it
        ld l,(ix+BASE)
        ld h,(ix+BASE+1)
        ld de,8
        add hl,de
        ld a,l
        and $F0
        ld l,a
        srl h
        rra
        ld (ix+PER),a
        ld (ix+PER+1),h
        ld l,a
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld (buzz),hl
        pop hl
        ld a,8
        ld (regs+5),a
        ld (ix+MIX),a
        add a,a
        ld (ix+VOL),a
        jr .keep
.sound: ld b,a
        and 15
        sub (ix+ATT)
        jr nc,$+3
        xor a
        ld (ix+VOL),a
        ld c,8
        bit 4,b
        jr z,.quiet
        ld a,(hl)
        inc hl
        ld (noise),a
        ld c,0
.quiet: bit 5,b
        jr z,$+3
        inc c
        ld (ix+MIX),c
        bit 6,b
        jr z,.keep
        ld c,(hl)
        inc hl
        push hl
        ld e,(ix+BASE)
        ld d,(ix+BASE+1)
        ld l,e
        ld h,d
        ld a,d
        or e
        jr nz,.bend
        ld l,c                  ; no note: the period itself
        add hl,hl
        add hl,hl
        add hl,hl
        jr .bent
.bend:  ld a,c
        and 7
        jr z,.bent
        ld b,a
.half:  srl d
        rr e
        djnz .half
        bit 3,c
        jr nz,.up
        add hl,de
        jr .bent
.up:    or a
        sbc hl,de
.bent:  ld (ix+PER),l
        ld (ix+PER+1),h
        pop hl
.keep:  ld (ix+INS),l
        ld (ix+INS+1),h
.end:   ld l,(ix+PER)
        ld h,(ix+PER+1)
        ld a,(ix+VOL)
        cp 16
        ret nz
        ld a,(ix+WAIT)          ; a buzz dips before the next note
        or a
        ld a,16
        ret nz
        ld a,9
        ld (ix+VOL),a
        ret

; Effects borrow channel B. A frame is period low, volume and period high in
; one byte, noise (255 none). 0 volume ends. From sfxhit up, and
; under a sung note, the bass and the melody bow, or nobody would hear them.
effect: ld hl,(sfx)
        ld a,h
        or a
        ret z
        ld de,(sfxnow)
        ld a,d                  ; a sung note, made in memory, not in this bank
        cp $C0
        jr c,.over
        ld hl,sfxhit-1
        or a
        sbc hl,de
        jr nc,.light
.over:  ld hl,regs+2
        call .bow
        ld hl,regs+13
        call .bow
.light: ld hl,(sfx)
        ld a,(hl)
        ld (regs+6),a
        inc hl
        ld a,(hl)
        and 15
        ld (regs+7),a
        ld a,(hl)
        inc hl
        rrca
        rrca
        rrca
        rrca
        and 15
        ld (regs+8),a
        jr z,.end
        ld a,(regs+10)
        and %11101101
        ld c,a
        ld a,(hl)
        inc hl
        cp 255
        jr z,.tone
        ld (regs+9),a
        ld a,c
        jr .mix
.tone:  ld a,c
        or %00010000
.mix:   ld (regs+10),a
        ld (sfx),hl
        ret
.end:   ld h,a
        ld (sfx),a
        ld (sfx+1),a
        ret
.bow:   ld a,(hl)               ; 16 is the buzz: its tone takes over
        cp BOW+1
        ret c
        ld (hl),BOW
        ret

va:     ds VOICE
vb:     ds VOICE
vc:     ds VOICE
buzz:   dw 0
noise:  db 0
