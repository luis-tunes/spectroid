; Falena eats light. The lens is the clock: a bar takes some of it, a
; shot that feeds her more, and what it loses she wears.
; She is lit in the rhythm of the signal and strikes in the dark: wings up, dust; wings
; folded, a dive to the other side.
GLASS   EQU ABASE+2*32+10
LARGE   EQU ABASE+4*32+12
DIVE    EQU 64                  ; frames
SINK    EQU $0500
; her poses
SPREAD  EQU 0
SHUT    EQU 1                   ; half shut
RAISED  EQU 2                   ; there is dust to come
FOLDED  EQU 3                   ; she is about to dive
WEARY   EQU 4
HURT    EQU 5
FLYING  EQU 6                   ; and three more to the left
falena: ld ix,foe0
        ld hl,sight
        ld a,(hl)
        or a
        jr z,.on
        ld (hl),0
        ld hl,.new
        ld de,perch
        ld bc,9
        ldir
        ld (ix+TIME),b
        ld (ix+SPR),255         ; she is no sprite: see .picture
        ld a,b
        ld (fcol),a
        dec a
        ld (pose),a
        ld a,40
        ld (deep),a
        ld a,M_FALENA           ; the second time?
        call marked
        ld (again),a
        ld a,16                 ; the first, it holds sixteen bars
        jr z,$+5
        call .return
        ld (bosshp),a
        call .seat
.on:    ld a,(dark)             ; she knows where she last saw the lamp
        or a
        jr nz,.unseen
        ld a,(hero+X)
        ld (aimx),a
        ld a,(hero+Y)
        ld (aimy),a
.unseen:
        ld (ix+ALIVE),0         ; nobody yet
        ld a,(bars)
        ld hl,did
        cp (hl)
        ld (hl),a
        call nz,.bar
        ld a,(again)
        or a
        jr z,.first
        call .seek
        jr .full
.first: ld hl,gulp              ; hit: fed, once a pulse
        ld a,(hl)
        or a
        jr z,.hungry
        dec (hl)
        jr .full
.hungry:
        ld a,(ix+LIFE)
        cp 200
        jr nc,.full
        ld (hl),48
        ld hl,bosshp
        ld a,(hl)
        sub 2
        jr nc,$+3
        xor a
        ld (hl),a
.full:  ld (ix+LIFE),200
        ld a,(beat)             ; C = 1, 2, 3 lit, 4 between, 0 dark
        ld c,0
        cp 60
        jr nc,.when
        ld c,3
        cp 36
        jr nc,.when
        dec c
        sub 18
        jr nc,$+5
        dec c
        add a,18
        cp 9
        jr c,.when
        ld c,4
.when:  ld a,(did)              ; first something passes before the lens
        inc a
        cp 2
        jr nc,.here
        ld a,(again)            ; or there is no light to pass before
        or a
        ld a,(bosshp)
        jp nz,.rings
        ld a,c
        dec a
        cp 3
        sbc a,a
        cpl
        and 24
        jr .rings
.here:  push bc
        call .picture
        pop bc
        ld a,(stage)
        dec a
        jp p,.leaving
        ld (ix+ALIVE),BOSS
        push bc
        call .fly
        call .blow
        pop bc
        ld a,(ix+TIME)
        or c
        jr nz,.lens
        ld hl,act
        ld a,(hl)
        ld (hl),c               ; dark: now
        or a
        call nz,.strike
.lens:  ld a,(fcol)             ; not while she is before it
        sub 7
        cp 15
        jr nc,.clear
        ld a,(frow)
        cp 14
        ret c
.clear: call .worn
.rings: add a,3
        rrca
        rrca
        and 7
        ld hl,level
        cp (hl)
        ret z
        ld (hl),a
        ld c,a
        ld de,$0601
        ld b,12
        ld hl,GLASS
        jp rings
.leaving:
        jr z,.lens
        cp 2                    ; at the end her wings say it once more
        jr z,$+4
        ld c,0
        ld hl,seen
        ld a,c
        cp (hl)
        ret z
        ld (hl),a
        call .colour
        ld e,$41
        add a,a                 ; 2, 4, all
        jr nz,.wide
        ld d,$01
        ld e,d
.wide:  ld c,a
        ld b,8
        ld hl,LARGE
        jp rings

.new:   db 22,64,0,0,255,255,255,0,0
.acts:  db 2,0,1,0, 5,2,0,5, 5,3,0,5
.acts2: db 2,2,2,2, 2,1,5,2, 3,2,5,3   ; a dive takes two bars

; A bar begins.
.bar:   ld hl,stage
        ld b,(hl)
        inc b
        djnz .leave
        cp 1
        ret c
        jr z,.open
        ld hl,bosshp
        ld b,(ix+TIME)
        ld c,a
        ld a,(again)
        or a
        jr nz,.hunts
        ld a,(hl)
        or a
        jr z,.ate
        dec (hl)
        ld a,b                  ; still in the air
        or a
        ret nz
        call .worn
        cpl
        add a,24
        rrca
        and $0C
        ld b,a
        ld a,c
        and 3
        or b
        ld hl,.acts
.does:  ld c,a
        ld b,0
        add hl,bc
        ld a,(hl)
        ld (act),a
        or a
        ret z
        ld hl,sfxwarn3
        jp sound
.hunts: ld a,b
        or a
        ret nz
        ld a,(hl)               ; 0, 8, 16: what the lens has back
        cp 24
        jr z,.given
        rrca
        ld b,a
        ld a,c
        and 3
        or b
        ld hl,.acts2
        jr .does
.open:  ld hl,sfxwake
        call sound
        jr .again
.ate:   or b                    ; it is all hers
        ret nz
.given: ld hl,stage
.leave: inc (hl)
        ld a,(hl)
        cp 4
        jr z,.gone
        cp 3
        ld hl,sfxwake
        call z,sound
.again: xor a
        ld (furl),a
        ld (act),a
        dec a
        ld (seen),a
        ret
.gone:  pop hl
        ld a,(again)
        or a
        ld a,M_FALENA
        jr z,.done
        ld hl,answer            ; and the lamp answers her
        push hl
        ld a,M_FALENA2
.done:
        call mark
        jp enter                ; the room as she left it

; D = her colour: what she has eaten.
.colour:
        push af
        call .worn
        ld d,$43
        cp 17
        jr nc,.hue
        ld d,$45
        cp 9
        jr nc,.hue
        ld d,$46
.hue:   pop af
        ret
; A = the light in the lens, of 24.
.worn:  ld a,(again)
        or a
        ld a,(bosshp)
        ret nz
        push bc
        ld b,a
        srl a
        add a,b
        pop bc
        ret

; Do A.
.strike:
        ld c,a
        ld a,(burn+1)           ; a lamp, and nobody nearer
        or a
        jr z,.dives
        ld a,(dark)
        or a
        jr z,.dives
        set 1,c
.dives: bit 1,c
        jr z,.dust
        ld (ix+TIME),DIVE
        ld a,(again)
        or a
        jp nz,.hunt
        ld hl,SINK
        ld (foe0+VY),hl
        ld a,(perch)
        cp 2
        ld hl,160*256/DIVE
        jr z,$+5
        ld hl,-160*256/DIVE
        ld (foe0+VX),hl
.off:   xor a
        ld (furl),a
        ld hl,sfxdash
        call sound
.dust:  bit 0,c
        ret z
        ld de,0
        bit 2,c
        jr z,.fall
        ld a,40
        ld (gale),a
        ld a,(perch)
        ld de,$0080
        cp 2
        jr z,.fall
        ld de,-$0080
.fall:  ld iy,orb0
        ld b,2                  ; over her, and where she is going
        ld a,(aimx)
        add a,8
        ld c,a                  ; no corner is out of its reach, and the wind takes it 30 dots
        ld hl,228<<8
        ld a,d
        or e
        jr z,.reed
        ld h,198
        bit 7,d
        jr z,.reed
        ld hl,228<<8|46
.reed:  ld a,c
        cp l
        jr nc,$+3
        ld c,l
        cp h
        jr c,.mote
        ld c,h
.mote:  ld a,c
        cp 231                  ; past the wall
        jr nc,.past
        ld (iy+ALIVE),1
        ld (iy+SPR),S_ORB0
        ld (iy+X),c
        ld (iy+Y),18
        ld (iy+VX),e
        ld (iy+VX+1),d
        ld (iy+VY),$C0
        ld (iy+VY+1),1
.past:  push de
        ld a,(face)
        rla
        ld a,40
        jr nc,$+4
        ld a,-40
        add a,c
        ld c,a
        ld de,OBJ
        add iy,de
        pop de
        djnz .mote
        ld hl,sfxspit
        jp sound

; Through the air and up again on the other side.
.fly:
        ld a,(ix+TIME)
        or a
        jr z,.sit
        cp DIVE/2
        call z,.low
        call move
        ld hl,(foe0+VY)
        ld a,(deep)
        neg
        ld e,a
        ld d,-1
        add hl,de
        ld (foe0+VY),hl
        dec (ix+TIME)
        jp nz,bite
        ld a,(perch)
        xor 2^22
        ld (perch),a
.sit:   ld hl,bite
        push hl
.seat:  ld a,(perch)
        add a,a
        add a,a
        add a,a
        add a,20
        ld (ix+X),a
        ld (ix+Y),40
        ret

; Where she turns: at a lamp she stays and drinks, and shows her belly.
.low:   ld a,(again)
        or a
        ret z
        ld a,(sip)
        or a
        jr z,.away
        cp 2
        jr z,.sips
        ld a,2
        ld (sip),a
        ld a,(bosshp)           ; less time each time
        add a,a
        neg
        add a,160
        ld (burnt),a
.sips:  pop hl
        jp bite
.away:  ld a,(perch)
        add a,a
        add a,a
        add a,a
        cpl
        add a,232-20+1
; A is where to be in half a dive.
.reach: sub (ix+X)
        ld l,a
        sbc a,a
        ld h,a
        add hl,hl
        add hl,hl
        add hl,hl
        ld (foe0+VX),hl
        ret

; The second meeting. She dives at the last light she saw. In the dark that is a
; lamp, if one burns.
.hunt:  ld b,40
        ld a,(burn+1)
        or a
        jr z,.her
        ld a,(dark)
        or a
        jr z,.her
        ld a,1
        ld (sip),a
        ld hl,(burn)
        ld a,(hl)
        sub 12
        inc hl
        inc hl
        ld b,(hl)
        jr .goes
.her:   ld a,(aimy)
        cp 128-TALL
        ld a,(aimx)
        jr nc,.goes
        ld b,21
.goes:  push af
        ld a,b
        ld (deep),a
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld (foe0+VY),hl
        pop af
        call .reach
        jp .off

; The lens is dark, and three lamps wait for an ember.
.return:
        ld hl,burn
        ld b,4
        xor a
.none0: ld (hl),a
        inc hl
        djnz .none0
        ld a,2
        ld (perch),a            ; far from the door
        ld de,.lamps
        ld b,3
.wick:  push bc
        push de
        ld a,$06
        call .glow
        pop hl
        ld de,5
        add hl,de
        ex de,hl
        pop bc
        djnz .wick
        xor a                   ; what the lens has
        ret

; The lamps, and what she does with one. Lit, it burns until she comes.
.seek:  ld a,(burn+1)
        or a
        jr z,.dull
        ld hl,foe1+LIFE
        ld (hl),200
        ld a,(clock)            ; the fire on it
        and 4
        ld a,S_EMBER0
        jr z,$+4
        ld a,S_EMBER1
        ld (foe1+SPR),a
        ld a,(sip)
        cp 2
        jr nz,.dull
        xor a                   ; she is over it now
        ld (foe1+ALIVE),a
        ld a,(ix+LIFE)          ; hit while she drinks: she gives it back
        cp 200
        jr nc,.burns
        ld hl,bosshp
        ld a,(hl)
        add a,8
        ld (hl),a
        ld hl,sfxbreak
        ld a,$01
        jr .out
.burns: ld hl,burnt
        dec (hl)
        jr nz,.dull
        ld hl,sfxsnuff
        ld a,$06
.out:   push af
        call sound
        ld a,(fcol)             ; off it, for its colour is under her
        or a
        call nz,.off1
        pop af
        ld de,(burn)
        call .glow
        xor a
        ld (burn+1),a
        ld (sip),a
        ld (foe1+ALIVE),a
.dull:  ld hl,glint             ; what a flame lit goes out
        ld a,(hl)
        or a
        jr z,.shots
        dec (hl)
        ld de,(wisp)
        ld a,$06
        call z,.glow
.shots: call .invite
        ld iy,shot0
        call .shot
        ld iy,shot1
        call .shot
        ld iy,shot2
.shot:  ld a,(iy+ALIVE)         ; a flame, or an ember, in the air or lying
        dec a
        cp 3
        ret nc
        ld a,(iy+X)
        add a,4
        ld b,a
        ld a,(iy+Y)
        add a,4
        ld c,a
        ld hl,.lamps
.each:  ld d,(hl)
        inc d
        ret z
        dec d
        push hl
        inc hl
        ld e,(hl)
        inc hl
        inc hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,(hl)               ; does it wait?
        sub $06
        jr nz,.no
        ld hl,16<<8|18
        call near
        jr .not
.no:    or a
.not:   pop hl
        jr c,.struck
        ld de,5
        add hl,de
        jr .each
.struck:
        ex de,hl
        ld a,(iy+ALIVE)
        ld (iy+TIME),1
        dec a                   ; a flame does not hold, nor does a second fire
        jr z,.wisp
        ld a,(burn+1)
        or a
        jr nz,.wisp
        ld (burn),de
        ld hl,foe1
        ld (hl),BOSS            ; none of the creatures: only a fire to see
        ld a,(de)
        sub 4
        ld (foe1+X),a
        inc de
        ld a,(de)
        dec de
        sub 8
        ld (foe1+Y),a
        ld a,$46
        ld (foe1+INK),a
        ld hl,sfxburn
        call sound
        ld a,$46
        jr .glow
.wisp:  ld a,(glint)
        or a
        ret nz
        ld a,24
        ld (glint),a
        ld (wisp),de
        ld hl,sfxlight
        call sound
        ld a,$47
; The lamps that wait beckon, on the screen alone, until one burns.
.invite:
        ld a,(clock)
        ld b,a
        and 7
        ret nz
        ld c,$06
        ld a,(burn+1)
        or a
        jr nz,.calm
        bit 4,b
        jr z,.calm
        ld c,$46
.calm:  ld hl,.lamps
.waits: ld a,(hl)
        inc a
        ret z
        inc hl
        inc hl
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,(de)
        cp $06
        jr nz,.waits
        push hl
        ld a,d
        add a,$58-high ABASE
        ld d,a
        ld l,e
        ld a,c
        call .six
        pop hl
        jr .waits
; Colour A for the lamp at DE, here and on the screen.
.glow:  inc de
        inc de
        inc de
        ex de,hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld l,e
        call .six
        ld a,d
        add a,$58-high ABASE
        ld d,a
        ld a,c
.six:   ld c,a
        ld h,d
        ld b,3
.three: ld (hl),c
        set 5,l
        ld (hl),c
        res 5,l
        inc l
        djnz .three
        ld l,e
        ret
; its middle, how steep the dive, its cells
.lamps: db 5*8+4,13*8,21
        dw ABASE+12*32+4
        db 26*8+4,13*8,21
        dw ABASE+12*32+25
        db 15*8+4,17*8,36
        dw ABASE+16*32+14
        db 255

; The wind of her wings.
.blow:  ld hl,gale
        ld a,(hl)
        or a
        ret z
        dec (hl)
        rra
        ret c
        ld a,(dash)
        or a
        ret nz
        ld a,(perch)
        ld d,2
        cp d
        jr z,$+4
        ld d,-2
        ld ix,hero
        call step
        ld ix,foe0
        ret

; Her picture, on whole cells: so nothing cuts a box round her. What she does is a pose:
; it is drawn again when that, her colour or her place is another.
.picture:
        ld a,(stage)
        cp 2
        jp z,.large
        ret nc
        ld hl,beats             ; one frame in the room, the next in BUF, and
        ld a,(hl)               ; then on the screen: all at once is too much
        or a
        jr nz,.shows
        ld a,(stage)
        or a
        jr z,.wears
        ld a,(fcol)             ; off, for good
        or a
        ret z
; Out of the room, to be shown in the next two frames.
.off1:  call wings.lift
        ld hl,(wings.oldc)
        ld (wings.newc),hl
        xor a
        ld (fcol),a
        ld a,2
        ld (beats),a
        ret
.shows: dec (hl)
        ld hl,BUF-BG
        dec a
        jp nz,wings.show
        jp wings.show2

; A = her pose, D the colour of her wings, E of her body.
.wears: call .pose
        ld b,a
        ld a,(ix+X)
        add a,12
        rrca
        rrca
        rrca
        and 31
        sub 4                   ; at the left wall it is less than none
        jr nc,$+3
        xor a
        add a,2
        cp 26
        jr c,$+4
        ld a,26
        ld l,a
        ld a,(ix+Y)
        add a,14
        rrca
        rrca
        rrca
        and 31
        sub 4
        jr nc,$+3
        xor a
        add a,2
        cp 14
        jr c,$+4
        ld a,14
        ld h,a
        push hl                 ; the same as it is?
        ld a,(pose)
        cp b
        jr nz,.draws
        ld a,(fcol)
        cp l
        jr nz,.draws
        ld a,(frow)
        cp h
        jr nz,.draws
        ld hl,(wings.tint)
        or a
        sbc hl,de
        jr nz,.draws
        pop hl
        ret
.draws: ld (wings.tint),de
        ld a,b
        ld (pose),a
        ld a,2
        ld (beats),a
        ld a,(fcol)
        or a
        push af
        call nz,wings.lift
        pop af
        pop hl
        ld (fcol),hl
        ld (wings.newc),hl
        call z,wings.stays      ; from nowhere
        call wings.block        ; what was there
        push hl
        ld de,HIDDEN
        ld a,32
        call wings.keep
        pop hl
        call wings.inks
        ld a,4
        call wings.keep
        ld a,(pose)
        add a,a
        ld l,a
        ld h,0
        ld de,MOTHS
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        jp wings.moth

.pose:  ld de,$4747
        ld a,(struck)
        or a
        ld a,HURT
        ret nz
        call .colour
        ld e,d
        ld a,(sip)
        cp 2
        ld hl,clock
        jr z,.sipping
        ld a,(ix+TIME)
        or a
        jr nz,.flies
        ld a,(act)
        or a
        jr z,.rests
        dec c                   ; she is lit, or not
        ld b,a
        ld a,c
        cp 3
        jr c,$+5
        ld de,$4141
        bit 1,b
        ld a,RAISED
        ret z
        inc a
        ret
.rests: ld d,$41
        ld a,(beat)
        cp 60
        ld a,WEARY
        ret nc
        bit 5,(hl)
        ld a,SPREAD
        ret z
        inc a
        ret
.sipping:                       ; gold and white: she drinks, and takes light
        ld a,(hl)
        rrca
        rrca
        rrca
        and 1
        ld b,a
        add a,$46
        ld d,a
        ld e,a
        ld a,b
        ret
.flies: ld hl,flap              ; up twice in four
        inc (hl)
        ld a,(hl)
        and 3
        cp 3
        jr nz,$+4
        ld a,1
        add a,FLYING
        bit 7,(ix+VX+1)
        ret z
        add a,3
        ret

; The last time she is twice as large, a row a frame.
.large: ld hl,furl
        ld a,(hl)
        cp 32
        ret nc
        inc (hl)
        push af
        call renew
        pop af
        call wings.twice
        ld a,12
        ld bc,8
        call wings.where
        ld a,(furl)
        add a,15
        add a,a
        push af
        call wings.lay
        pop af
        inc a
        jp wings.lay

; Colour B by B cells from HL: D nearer the middle than C cells, E beyond.
; Both halves of a row at once, in the room and on the screen.
rings:  ld a,b
        srl a
        ld (.mid),a
        dec a
        ld (.half),a
        add a,a
        inc a
        ld (.width),a
        ld iyh,b
.row:   push hl
        push hl
        exx
        pop hl
        ld a,l
.width  EQU $+1
        add a,0
        ld c,a
        ld e,a
        ld b,h
        ld a,h
        add a,$58-high ABASE
        ld h,a
        ld d,a
        exx
        ld a,iyh
        dec a
.mid    EQU $+1
        sub 0
        jr nc,$+3
        cpl
        ld (.down),a
.half   EQU $+2
        ld iyl,0
.cell:  ld a,iyl
.down   EQU $+1
        ld b,0
        cp b                    ; the larger and half the smaller
        jr nc,.round
        ld a,b
        ld b,iyl
.round: srl b
        add a,b
        cp c
        ld a,d
        jr c,$+3
        ld a,e
        ld (hl),a
        inc l
        exx
        ld (hl),a
        inc l
        ld (bc),a
        dec c
        ld (de),a
        dec e
        exx
        dec iyl
        jp p,.cell
        pop hl
        ld a,l
        add a,32
        ld l,a
        jr nc,$+3
        inc h
        dec iyh
        jr nz,.row
        ret
