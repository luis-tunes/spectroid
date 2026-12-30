; What runs while the game waits: it lives in a bank, behind the last tune.
; It may call anything but what changes the bank, and may jump to that.

; over: 1 the idol fell, 2 the hero fell.
ending: ld ix,hero
        ld a,(wait)
        or a
        jp z,.after
        dec a
        ld (wait),a
        ld a,(over)
        dec a
        jr z,.idol
        ld (ix+SPR),S_HURT
        ld a,(clock)
        and 4
        ret z
        ld (ix+SPR),255
        ret
.idol:  xor a
        ld (foe0),a
        ld (foe1),a
        ld (orb0),a
        ld (orb1),a
        ld (orb2),a
        ld (open),a
        ld (hurt),a
        ld (pad),a
        ld (press),a
        call player
        call halo
        ld ix,shot0
        call shot
        ld ix,shot1
        call shot
        ld ix,shot2
        call shot
        ld a,(wait)
        cp 60
        jp z,.dark
        ret c
        and 15
        ret nz
        ld ix,shot0             ; explosions wander over the face
        ld a,(wait)
        and 16
        jr z,$+6
        ld ix,shot1
        call random
        and 63
        add a,96
        ld b,a
        call random
        and 63
        add a,30
        ld c,a
        call blast
        ld hl,sfxbreak
        call sound
        ld a,(wait)
        rrca
        rrca
        rrca
        rrca
        and 7
        or $42
        ld c,a
        jp paint
.dark:  ld hl,eyeshut
        call eyes
        ld a,B_FOUND            ; the answer, then the surface again
        ld hl,T_FOUND
        call play
        ld a,180
        ld (fanfare),a
        ld hl,ABASE+2*32+10     ; the stone goes cold
        ld de,20
        ld c,12
.cold:  ld b,12
.x:     ld (hl),$01
        inc hl
        djnz .x
        add hl,de
        dec c
        jr nz,.cold
        call paint
        ld hl,tend
        ld de,22<<8|6
        ld b,20
        call print
        xor a
        ld (named),a
        ld hl,$5800+22*32+6
        ld b,20
.lit:   ld (hl),$47
        inc hl
        djnz .lit
        ret
.after: ld a,(over)
        dec a
        jr z,.key
        xor a                   ; try the room again
        ld (over),a
        ld a,(maxhp)
        ld (hp),a
        ld a,60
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
        ld (open),a
        ld (hurt),a
        ld a,1
        ld (air),a
        ld hl,0
        ld (hero+VY),hl
        jp enter
.key:   call input
        ld a,(press)
        or a
        ret z
        pop hl                  ; from the top
        jp newgame

; The map: a block for each room seen, in its zone's colour.
map:    ld hl,sfxitem
        call sound
        ld hl,$4000
        ld de,$4001
        ld bc,$0FFF
        ld (hl),0
        ldir
        ld hl,$5000             ; the last third down to the status rows
        ld b,8
.third: push bc
        push hl
        ld b,192
.w:     ld (hl),0
        inc l
        djnz .w
        pop hl
        inc h
        pop bc
        djnz .third
        ld hl,$5800
        ld de,$5801
        ld bc,703
        ld (hl),$47
        ldir
        ld hl,tmap
        ld de,1<<8|8
        ld b,16
        call print
.draw:  xor a
.room:  ld (count),a
        call marked
        jr z,.next
        ld a,(count)            ; zone colour
        call zoneof
        inc hl
        ld c,(hl)
        ld a,(count)
        ld e,a
        ld a,(where)
        cp e
        jr nz,.box
        ld a,(clock)
        and 16
        jr nz,.box
        ld c,$7F
.box:   ld d,0
        ld hl,spots
        add hl,de
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        push hl
        ld a,BOXH
.rows:  ld b,BOXW
.cells: ld (hl),c
        inc hl
        djnz .cells
        ld de,32-BOXW
        add hl,de
        dec a
        jr nz,.rows
        ld a,(count)
        ld hl,links
        ld e,a
        ld d,0
        add hl,de
        ld a,(hl)
        pop hl
        rra
        jr nc,.south
        push hl
        ld de,BOXH/2*32+BOXW
        add hl,de
        ld b,BOXGAP
.east:  ld (hl),$38
        inc hl
        djnz .east
        pop hl
.south: rra
        jr nc,.next
        ld de,BOXH*32+BOXW/2
        add hl,de
        ld (hl),$38
.next:  ld a,(count)
        inc a
        cp ROOMS
        jp nz,.room
        halt
        ld hl,clock
        inc (hl)
        call input
        ld a,(press)
        or a
        jp z,.draw
.close: call paintall
        ld ix,hero              ; colours of what stands there
        xor a
        ld (press),a
        ld (ticks),a
        ret

tend:   db " THE NADIR IS QUIET "
tmap:   db "      MAP       "
