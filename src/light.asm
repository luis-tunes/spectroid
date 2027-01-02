; What Alva's lamp does. It lives at the end of a bank; light brings it in.
; A shot is 1 a flame, 2 an ember in the air, 3 one that lies burning, 4 one that
; gathers in the lamp, 5 fire on a wick, 9 what is left of any.

; The keys: SPACE a flame, held and let go an ember, F the lamp itself.
trigger:
        ld a,(press)
        ld c,a
        ld a,(dark)
        or a
        jr z,.lit
        ld a,c                  ; in the dark any key lights it first
        and $88
        ret z
        push bc
        call rekindle
        pop bc
        ld a,(dark)
        or a
        ret nz
        jr .flame
.lit:   bit 7,c
        jr z,.flame
        ld a,(powers)
        and 8
        jp nz,snuff
.flame: bit 3,c
        call nz,fire
        ld a,(powers)
        and 4
        ret z
        ld iy,shot2             ; one ember at a time, in place of a flame
        ld a,(pad)
        and 8
        jr z,throw
        ld hl,charge
        ld a,(iy+ALIVE)
        cp 4
        jr z,.more
        or a
        jr nz,throw.none
.more:  ld a,(hl)
        cp 40
        jr z,.full
        add a,2
        ld (hl),a
        cp 10                   ; so short is a flame and no more
        ret c
        ld e,S_GLOW0            ; it beats, small and large
        bit 3,a
        jr z,$+3
        inc e
        cp 40
        ld hl,sfxready
        call z,sound
        jr .hold
.full:  call flicker            ; it burns when it is ready
        ld e,a
.hold:  ld (iy+SPR),e
        ld (iy+ALIVE),4
        ld (iy+INK),$46
        call place
        ld a,11                 ; the arm stays out, with no kick
        ld (gun),a
        ret

; Let go: the ember flies, if it has gathered enough. If not there is none.
throw:  ld hl,charge
        ld a,(iy+ALIVE)
        cp 4
        jr nz,.none
        ld a,(hl)
        cp 40
        jr c,.lost
        ld (hl),0
        ld (iy+ALIVE),2
        ld (iy+TIME),150
        call place
        ld e,1
        call aims
        ld de,-$0180            ; and up, for it is thrown
        add hl,de
        ld (iy+VY),l
        ld (iy+VY+1),h
        ld hl,sfxrock
        jp sound
.lost:  ld (iy+ALIVE),0
.none:  ld (hl),0
        ret

; Put out the lamp. Nobody sees her, and she cannot shoot.
snuff:  ld a,50                 ; a second to rest
        ld (cool),a
        ld (dark),a
        ld a,$41
        ld (hero+INK),a
        call dim
        ld iy,shot2
        ld a,(iy+ALIVE)
        cp 4
        jr nz,$+6
        ld (iy+ALIVE),0
        xor a
        ld (charge),a
        ld a,(heart)            ; hers is the last light, and this the place
        or a
        jr z,.no
        ld a,3
        ld (over),a
        ld a,HUSH
        ld (wait),a
.no:    ld a,(flee)
        and 8
        ret nz
        ld hl,sfxsnuff
        jp sound

; The lamp burns, unless her body is in the shade: it would be rock. Zero flag clear
; if it stays out.
relume: ld a,(dark)
        or a
        ret z
        ld a,(hero+X)
        add a,8
        ld b,a
        call .side
        ret nz
        ld a,b
        add a,7
        ld b,a
        call .side
        ret nz
        ld (dark),a
        ld a,$47
        ld (hero+INK),a
        call dim
        xor a
        ret
.side:  ld a,(hero+Y)
        add a,3
        ld d,(TALL+4)/8
.at:    ld c,a
        call cellat
        cp SHADE
        jr z,.in
        ld a,c
        add a,8
        dec d
        jr nz,.at
        xor a
        ret
.in:    or a
        ret

; The shade and the dusk of the room, as the lamp has them now, on the screen too.
dim:    ld a,(shade)
        or a
        ret z
        call gloom
.show:  ld hl,ABASE
        ld de,$5800
        ld bc,704
        ldir
        ret
; What is there is bright yellow, what is not dull blue.
gloom:  ld hl,$0146             ; H dusk, L shade
        ld a,(dark)
        or a
        jr z,$+5
        ld hl,$4601
        push hl
        ld e,h
        ld a,DUSK
        call recolour.all
        pop hl
        ld e,l
        ld a,SHADE
        jr recolour.all
; Every cell of colour B is of colour C.
recolour:
        ld a,b
        ld e,c
        ld hl,ABASE
        ld d,0
        jr .find
.all:   ld hl,CELL
        ld d,high ABASE-high CELL
; Look for A in the 704 at HL, and D pages on there is E.
.find:  ld bc,704
.next:  cpir
        ret nz
        push af
        push hl
        dec hl
        ld a,h
        add a,d
        ld h,a
        ld (hl),e
        pop hl
        pop af
        jp pe,.next
        ret

; The false rock is only what A says.
hollow: ld e,a
        ld a,FALSE
        ld hl,CELL
        ld d,0
        jr recolour.find

; Light it. A lamp that has rested dazes who is near.
rekindle:
        call relume
        jr z,.lit
        ld a,3                  ; not in the shade: a click, and she shakes
        ld (squat),a
        ld hl,sfxtap
        jp sound
.lit:   ld a,(flee)             ; before the last light her lamp is a note: see asking
        and 8
        ret nz
        ld a,(cool)
        or a
        ld hl,sfxlight
        jp nz,sound
        call puff
        ld hl,sfxdash
        call sound
        ld hl,44<<8|40
        jr daze1
; Gleaming she dazes those she goes through.
gleam:  call relume
        ret nz
        ld hl,16<<8|22
; Daze every foe closer to her than H by L.
daze1:  call herod
        ld iy,foe0
        ld a,4
.next:  ld (count),a
        ld a,(iy+ALIVE)         ; nobody, or a boss, who minds no glare
        dec a
        cp BOSS-1
        jr nc,.no
        ld a,(iy+X)
        add a,12
        ld b,a
        ld a,(iy+Y)
        add a,8
        ld c,a
        call near
        jr nc,.no
        push hl
        call dazed
        ld (hl),60
        pop hl
.no:    ld bc,OBJ
        add iy,bc
        ld a,(count)
        dec a
        jr nz,.next
        ret

; HL = how long foe (count) is still dazed.
dazed:  ld a,(count)
        ld hl,daze-1
        add a,l
        ld l,a
        ret

; A flame, if one is free.
fire:   IF SHOT                 ; not before that has happened
        ld a,SHOT
        call marked
        jr z,.spark
        ENDIF
        ld iy,shot0
        ld de,OBJ
        ld b,3
.find:  ld a,(iy+ALIVE)
        or a
        jr z,.free
        add iy,de
        djnz .find
        ret
.free:  ld (iy+ALIVE),1
        ld (iy+TIME),60
        ld (iy+SPR),S_FLASH
        ld (iy+INK),$46
        call place
        ld e,0
        call aims
        ld hl,sfxfire
        jp sound

        IF SHOT
.spark: ld iy,shot0             ; a click, and a spark that goes nowhere
        ld a,(iy+ALIVE)
        or a
        ret nz
        ld (iy+ALIVE),9
        ld (iy+TIME),3
        ld (iy+SPR),S_SPARK
        ld (iy+INK),$47
        call place
        ld hl,sfxtap
        jp sound
        ENDIF

; Put shot IY where the lamp is; HL = its speeds.
place:  ld a,12
        ld (gun),a
        call aimed
        add a,a                 ; four bytes a direction
        add a,a
        ld c,a
        ld b,0
        ld hl,ways
        add hl,bc
        ld a,(hl)
        inc hl
        add a,(ix+Y)
        cp 160
        jr c,.high
        cp 224
        ld a,160
        jr c,.high
        xor a
.high:  ld (iy+Y),a
        ld a,(face)             ; carry: to the left, all mirrored
        rla
        ld a,(hl)
        jr nc,.right
        ld a,16
        sub (hl)
.right: inc hl
        add a,(ix+X)
        cp 247
        jr c,.in
        cp 250
        ld a,246
        jr c,.in
        xor a
.in:    ld (iy+X),a
        ret

; Speeds of IY from HL, half of them if E is 1. HL = the speed down.
aims:   ld a,(face)
        rla
        ld a,(hl)
        inc hl
        jr nc,$+4
        neg
        push hl
        call .speed
        ld (iy+VX),l
        ld (iy+VX+1),h
        pop hl
        ld a,(hl)
        call .speed
        ld (iy+VY),l
        ld (iy+VY+1),h
        ret
.speed: ld l,a                  ; sixteenths of a pixel
        rla
        sbc a,a
        ld h,a
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,e
        or a
        ret nz
        add hl,hl
        ret
; down, along, speed along, speed down
ways:   db TALL-15,18,80,0
        db -4,14,0,-80

; All that flies, a frame.
volley: ld a,(dash)
        or a
        call nz,gleam
        ld ix,shot0
        call fly
        ld ix,shot1
        call fly
        ld ix,shot2
fly:    ld a,(ix+ALIVE)
        or a
        ret z
        cp 9
        jp z,boom
        dec a
        jr z,.flame
        dec a
        jp z,ember
        dec a
        jp z,lie
        dec a
        jp nz,wick
        ld a,(dash)             ; gathering: a gleam loses it
        or a
        ret z
        xor a
        ld (charge),a
        jr .gone
.flame: dec (ix+TIME)
        jr z,.gone
        ld a,(ix+TIME)          ; two frames of glare, then a dart
        cp 57
        call z,.dart
        ld a,(ix+TIME)          ; yellow and white in turn
        rra
        and 1
        or $46
        ld (ix+INK),a
        call .move
        cp WICK
        jp z,kindle
        call stops
        jp nz,burst
        call target
        ret nc
        jp burst
; The dart that lies the way it flies.
.dart:  ld a,(ix+VY+1)
        or a
        ld e,S_DART0
        jr z,.lay
        inc e
.lay:   ld (ix+SPR),e
        ret
; Move, and see what is there: A and BC. Or leave the room, and the caller.
.move:  ld c,247                ; small, so it can reach the door
        call move.until
        jr c,.at
        pop hl
.gone:  ld (ix+ALIVE),0
        ret
.at:    ld a,(ix+X)
        add a,4
        ld b,a
        ld a,(ix+Y)
        add a,4
        ld c,a
        jp cellat

; Zero flag clear if a cell of A stops a shot.
stops:  cp PLANK
        ret z
        cp LOCK
        jr nc,.yes
        cp WALL+1
        jr c,.low
        cp a
        ret
.low:   or a
        ret
.yes:   and 15                  ; a cord that burns away stops nothing
        cp WICK
        ret

; An ember falls, slides down walls, and lies where it lands.
ember:  dec (ix+TIME)
        jp z,fly.gone
        call flicker
        ld (ix+SPR),a
        ld l,(ix+VY)
        ld h,(ix+VY+1)
        ld de,$0028
        add hl,de
        ld (ix+VY),l
        ld (ix+VY+1),h
        ld h,(ix+X)
        ld l,(ix+Y)
        ld (was),hl
        call fly.move
        cp WICK
        jp z,kindle
        cp RDOOR
        jr z,.crust
        cp PLANK
        jr z,.ledge
        call stops
        jr z,.free
        bit 7,(ix+VY+1)
        jr nz,.wall
.ground:
        ld a,c                  ; ground, if there is none over it
        sub 8
        jr c,.wall              ; nor does it lie above the room
        ld c,a
        call cellat
        call stops
        jr z,.lands
.wall:  ld hl,(was)
        ld (ix+X),h
        ld (ix+Y),l
        xor a
        ld (ix+VX),a
        ld (ix+VX+1),a
        bit 7,(ix+VY+1)
        jr z,.still
        ld (ix+VY),a
        ld (ix+VY+1),a
.still: call fly.at
        call stops              ; thrown from too close
        ret z
        jp burst
.lands: ld a,c
        and $F8
        ld (ix+Y),a
        ld (ix+ALIVE),3
        ld (ix+TIME),96
        ret
.ledge: bit 7,(ix+VY+1)         ; they stop it from above
        jr z,.ground
.free:  call target
        ret nc
        jp burst
.crust: push bc
        call gate
        pop bc
        jp burst

; A = one of the two pictures of a fire.
flicker:
        ld a,(clock)
        and 4
        ld a,S_EMBER0
        ret z
        ld a,S_EMBER1
        ret

; It burns where it lies until someone comes.
lie:    dec (ix+TIME)
        jp z,fly.gone
        call flicker
        ld (ix+SPR),a
        call fly.at
        call target
        ret nc
        jp burst

; Fire on a wick goes from cell to cell, and lights what waits at the end.
kindle: ld hl,sfxlight
        call sound
        ld (ix+ALIVE),5
        ld (ix+TIME),1
        ld a,b
        and $F8
        ld (ix+X),a
        ld (ix+VX),a            ; where it was lit
        ld a,c
        and $F8
        ld (ix+Y),a
        ld (ix+VY),a
        ret
wick:   dec (ix+TIME)
        ret nz
        ld (ix+TIME),3
        call flicker
        ld (ix+SPR),a
        call fly.at             ; HL = this cell, and it is spent
        ld (hl),128+WICK        ; melt takes it away
        ld a,1
        ld (going),a
        push hl
        call target
        pop hl
        jp c,burst
        ld a,WICK
        inc hl
        ld de,8
        cp (hl)
        jr z,.on
        dec hl
        dec hl
        ld de,-8
        cp (hl)
        jr z,.on
        ld de,33
        add hl,de
        ld de,8<<8
        cp (hl)
        jr z,.on
        ld de,-64
        add hl,de
        ld de,-8<<8
        cp (hl)
        jr z,.on
        ld a,(ix+VX)            ; the end: back to burn the other way, or done
        cp (ix+X)
        ld (ix+X),a
        ld a,(ix+VY)
        jr nz,.again
        cp (ix+Y)
        jp z,burst
.again: ld (ix+Y),a
        ret
.on:    ld a,(ix+X)
        add a,e
        ld (ix+X),a
        ld a,(ix+Y)
        add a,d
        ld (ix+Y),a
        ret
was:    dw 0

; Has the shot IX at BC hit anyone? Carry if so, and it hurts them.
target: ld a,(spot)
        cp low places
        jr z,.foes
        ld iy,places
        ld a,PLACES
.place: ld (count),a
        ld a,(iy+0)
        cp STRIKE
        jr nz,.miss
        ld a,(iy+1)
        add a,4
        ld d,a
        ld a,(iy+2)
        add a,4
        ld e,a
        ld hl,10<<8|12
        call near
        jr nc,.miss
        push bc
        call happen
        pop bc
        scf
        ret
.miss:  ld de,4
        add iy,de
        ld a,(count)
        dec a
        jr nz,.place
.foes:  ld iy,foe0
        ld a,4
.next:  ld (count),a
        ld a,(iy+ALIVE)
        or a
        jr z,.skip
        call harm
        jr nz,.felt
        ld a,(ix+ALIVE)         ; an ember goes through
        dec a
        jr nz,.skip
        ld a,(iy+SPR)
        inc a
        jr z,.skip
        ld a,(iy+ALIVE)
        call trait
        and 8
        jr z,.skip
.felt:
        ld a,(iy+ALIVE)
        cp BOSS
        ld hl,12<<8|17
        ld a,14
        jr nc,.boss
        ld a,(iy+ALIVE)
        call extent
        ld de,5<<8|4            ; the dart, and two dots for her
        add hl,de
.boss:  add a,(iy+Y)
        ld e,a
        ld a,(iy+X)
        add a,12
        ld d,a
        call near
        jr c,.hit
.skip:  ld de,OBJ
        add iy,de
        ld a,(count)
        dec a
        jr nz,.next
        or a
        ret
.hit:   ld a,(iy+ALIVE)
        call harm
        jr nz,.hurts
        pop hl                  ; it feels nothing: a grey star, and out of fly
        call burst
        ld (ix+INK),$07
        ld (ix+TIME),3
        ret
.hurts:
        ld e,a
        call dazed
        ld a,(hl)
        or a
        ld a,e
        jr z,$+3
        add a,a                 ; twice to the dazed
        ld e,a
        ld a,(iy+LIFE)
        sub e
        jr c,.kill
        jr z,.kill
        ld (iy+LIFE),a
        ld (iy+INK),$47
        ld a,4
        ld (struck),a
        ld hl,sfxhit
        call sound
        scf
        ret
.kill:  ld a,3
        ld (freeze),a
        ld a,(iy+ALIVE)
        ld (iy+ALIVE),0
        cp BOSS
        jr nc,.bare
        ld (iy+VX),a            ; what it was: see wanes
        xor a
        ld (iy+VX+1),a
        ld (iy+VY),a
        ld (iy+TIME),a
        ld (iy+LIFE),a
        ld (iy+ALIVE),DEAD
        ld (iy+INK),$47
        jr .blown
.bare:  ld (ix+ALIVE),2         ; worth a real explosion
.blown:
        ld b,d                  ; blow up where it was
        ld a,(iy+Y)
        add a,8
        ld c,a
        call dazed              ; the dazed leave a flame, others by chance:
        ld e,(hl)               ; as many in eight as she lacks
        ld (hl),0
        ld a,(maxhp)
        ld hl,hp
        sub (hl)
        jr z,.whole
        ld d,a
        ld a,e
        or a
        jr nz,.leave
        call random
        and 7
        cp d
        jr nc,.whole
.leave: ld (iy+VX+1),1
.whole: ld a,(iy+ALIVE)
        cp DEAD
        ld hl,sfxbreak
        call z,cry
        call sound
        scf
        ret
; A = what the shot IX takes from a foe of kind A, 0 if it goes through it.
harm:   cp BOSS
        ld e,$31
        jr nc,.of
        cp 6
        jr c,.none
        cp KINDS
        jr nc,.none
        ld hl,weak-6
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld e,(hl)
.of:    ld a,(ix+ALIVE)
        dec a
        ld a,e
        jr nz,.ember
        and 15
        ret
.ember: rrca
        rrca
        rrca
        rrca
        and 15
        ret
.none:  xor a
        ret
