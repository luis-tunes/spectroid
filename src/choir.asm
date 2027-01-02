; The singer of THE BELL. She is salt and old: she comes to the light with a train that
; drags, and what she sings is a blow. Nothing she feels does her harm but the bell, which
; hangs by a knot. It comes down over her three times: short, short, long, from inside.
; One clock, .time, and one number, doing, say what she is at; her picture is chosen by them.
doing   EQU stage               ; 0 she sees her, and then:
COMES   EQU 1
FILLS   EQU 2                   ; the throat, before a note
SINGS   EQU 3
SPENT   EQU 4                   ; out of breath
COVERS   EQU 5                   ; her face from a flame
LOOKS   EQU 6                   ; up: it is coming down
INSIDE  EQU 7
BURSTS  EQU 8                   ; out of it, and worse
QUIET   EQU 9
rings3  EQU gulp                ; how many times it has come down on her
hung    EQU furl                ; the bell: 0 hangs, 1 falls, 2 lies, 3 goes up
lies    EQU level               ; frames of that
rope    EQU gale                ; cells of it under the knot
breath  EQU strip               ; frames to her next note
tired   EQU strip+1             ; frames in which a flame does not stop her
notes   EQU strip+2             ; left in this breath
west    EQU strip+3             ; 1 if she faces left
steps   EQU strip+4
time    EQU strip+5
pic     EQU pose                ; the bell's picture
inroom  EQU flap               ; that it has in the room, 0 none: still, it is part of it
atrow   EQU beats              ; and where that is
note    EQU strip+6             ; an effect of two frames, made as it goes
BELLX   EQU 112                 ; it keeps to these three columns
BELLY   EQU 56
FLOORY  EQU 144
HERY    EQU FLOORY-28
ALONG   EQU FLOORY-16           ; a note along the floor
HIGHER  EQU 86                  ; and along the ledges
PACE0   EQU 84                  ; frames between two breaths, less 14 for each time

choir:  ld a,(lair)
        cp FIRST
        jp z,first
        ld ix,foe0
        ld hl,sight
        ld a,(hl)
        or a
        call nz,.comes
        call .hue
        call .bell
        call .show
        call .knot
        call .glides
        ld hl,tired
        ld a,(hl)
        or a
        jr z,$+3
        dec (hl)
        call .felt
        ld hl,time
        inc (hl)
        ld a,(doing)
        add a,a
        ld hl,.does
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,(time)
        jp (hl)
.does:  dw .sees,.walks,.fills,.sings,.spent,.hides,.looks,.inside,.bursts,.quiet

; A = what she does next, from its first frame.
.now:   ld (doing),a
        xor a
        ld (time),a
        ret

; The room was entered.
.comes: ld (hl),0
        ld hl,perch             ; to the end of strip
        ld de,perch+1
        ld bc,beats-perch
        ld (hl),0
        ldir
        ld a,32                 ; they are taller than she is
        ld (alone.tall),a
        ld (alone.tall2),a
        ld a,M_CHOIR
        call marked
        jr nz,.after
        ld (ix+ALIVE),CHOIR
        ld (ix+X),180
        ld (ix+Y),HERY
        ld a,1
        ld (west),a
        ld a,60
        ld (breath),a
        ld iy,foe1              ; the knot is where the light goes
        ld (iy+ALIVE),CHOIR
        ld (iy+SPR),255
        ld (iy+X),BELLX
        ld (iy+Y),38
        ld (iy+LIFE),200
        ld iy,foe2
        ld (iy+ALIVE),CHOIR
        ld (iy+X),BELLX
        ld (iy+Y),BELLY
        ld (iy+INK),$05
        ld a,S_TOLL0
        ld (pic),a
        ld (iy+LIFE),200
        ret
; It is over: the bell lies where it lay, and a step is all it is.
.after: xor a
        ld (lair),a
        ld (ix+ALIVE),a
        ld iy,foe2
        ld (iy+X),BELLX
        ld (iy+Y),FLOORY-32
        ld a,S_TOLL2
        ld (pic),a
        ld a,$01
        ld (iy+INK),a
        call .still2
        ld (iy+ALIVE),0
        ld a,$01
        call .tie
        call .step
        pop hl
        jp zone

; Cells of the bell on the floor, to stand on: C of them.
.step:  ld c,PLANK
.top:   ld hl,CELL+14*32+BELLX/8
        ld (hl),c
        inc l
        ld (hl),c
        inc l
        ld (hl),c
        ret
; The knot in A.
.tie:   ld hl,ABASE+6*32+15
        ld bc,1<<8|1
        jp .tint

; Her colour: worse each time. White for a moment when hit.
.hue:   ld a,(rings3)           ; the floor she walks has it too, for her train
        ld c,$45
        or a
        jr z,.hued
        ld c,$43
        dec a
        jr z,.hued
        ld c,$42
.hued:  ld a,(ABASE+17*32+2)
        cp c
        ld a,c
        ld hl,ABASE+14*32+2
        ld bc,4<<8|28
        call nz,.tint
        ld c,a
        ld a,(struck)
        or a
        ret nz
        ld (ix+INK),c
        ld a,(hung)
        dec a
        ret nz
        ld a,$47                ; a bell that falls
        ld (foe2+INK),a
        ret

; The knot. Whole, it is gold and white, as all that wants light; a flame undoes it.
.knot:  ld hl,foe1+LIFE
        ld a,(hl)
        ld (hl),200
        cp 200
        ld a,(hung)
        jr nc,.holds
        or a
        jr nz,.holds
        ld (struck),a
        inc a
        ld (hung),a
        xor a
        ld (lies),a
        ld a,$01
        call .tie
        ld hl,sfxbreak
        call sound
        ld a,(doing)
        cp LOOKS
        ret nc
        call .under             ; she hears it, and looks up
        cp 25
        ret nc
        ld a,LOOKS
        jp .now
.holds: or a
        ret nz
        ld a,(clock)
        and 7
        ret nz
        bit 3,(hl)              ; any bit that is always 1
        ld a,(clock)
        and 8
        ld a,$46
        jp z,.tie
        ld a,$47
        jp .tie
; A = how far she is from the bell, across.
.under: ld a,(foe2+X)
        sub (ix+X)
        ret nc
        neg
        ret

; The bell.
.bell:  ld iy,foe2
        ld (iy+LIFE),200        ; flames only ring it
        ld hl,lies
        inc (hl)
        ld a,(hung)
        dec a
        jp z,.falls
        dec a
        jp z,.lying
        dec a
        jp z,.rises
        ld a,(rings3)           ; the third time it swings, with the tune
        cp 2
        ret c
        ld a,(beat)
        ld b,S_SWING2_L
        cp 12
        jr c,.sways
        cp 84
        jr nc,.sways
        ld b,S_TOLL2
        cp 36
        jr c,.sways
        cp 60
        jr nc,.sways
        ld b,S_SWING2
.sways: ld a,b
        ld (pic),a
        ret

; Still, it is drawn into the room, and costs nothing. It is a sprite while it moves.
.show:  ld a,(hung)
        ld hl,inroom
        rra
        jr nc,.keeps
        ld a,(lies)             ; before it goes it is still there
        cp 3
        jr nc,.moves
.keeps:
        ld a,(pic)
        cp (hl)
        ret z
.still2:
        ld (inroom),a
        ld (iy+SPR),255
        ld l,a
        ld h,0
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,de
        ld de,sprites+2
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc de                  ; the dots, not the dark
        ld a,(iy+Y)
        ld (atrow),a
        ld c,(iy+INK)
        jr .whole
.moves: ld a,(pic)
        ld (iy+SPR),a
        ld a,(hl)
        or a
        ret z
        ld (hl),0
        ld de,0
        ld a,(atrow)
        ld c,$47
        cp 100
        jr c,.whole
        ld a,(ABASE+17*32+2)
        ld c,a
; 32 lines from DE, or none, in C.
.whole: push de
        ld a,(atrow)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld a,(iy+X)
        rrca
        rrca
        rrca
        push af
        add a,low ABASE
        ld e,a
        ld d,high ABASE
        add hl,de
        ld a,c
        ld bc,4<<8|3
        call .tint
        pop af
        ld (foe2+CUR),a
        ld c,a
        ld a,254                ; who stands before it
        ld (hero+CUR+7),a
        ld (foe0+CUR+7),a
        ld (foe2+CUR+7),a
        ld a,(atrow)            ; the room behind, and the rest is as if it had moved:
        ld h,a                  ; from where it is now, if it is a sprite
        ld l,a
        ld a,(foe2+CUR+2)
        or a
        jr z,.fresh
        ld a,(foe2+CUR+1)
        cp h
        jr nc,$+3
        ld h,a                  ; H the higher, L the lower
        cp l
        jr c,.fresh
        ld l,a
.fresh: ld a,h
        ld (foe2+CUR+1),a
        ld a,l
        sub h
        add a,32
        ld (foe2+CUR+2),a
        ld a,4
        ld (foe2+CUR+3),a
        ld a,(atrow)
        rrca
        rrca
        rrca
        ld l,a
        and $1F
        add a,high BG
        ld h,a
        ld a,l
        and $E0
        or c
        ld l,a
        pop de
        ld b,32
.scan:  ld c,3
.byte:  ld a,d
        or a
        jr z,.blank
        ld a,(de)
        inc de
        inc de
.blank: ld (hl),a
        inc l
        dec c
        jr nz,.byte
        ld a,l
        add a,29
        ld l,a
        jr nc,$+3
        inc h
        djnz .scan
        ret

.falls: ld a,(hl)
        cp 4                    ; it gives, and then it goes, the way it leaned
        ret c
        sub 3
        ld b,a
        ld a,(pic)
        ld c,0
        cp S_SWING2
        jr nz,$+4
        ld c,8
        cp S_SWING2_L
        jr nz,$+4
        ld c,-8
        ld a,(iy+X)
        add a,c
        ld (iy+X),a
        ld a,(rings3)
        add a,S_TOLL0
        ld (pic),a
        ld a,b
        cp 12
        jr c,$+4
        ld a,12
        add a,(iy+Y)
        ld (iy+Y),a
        cp FLOORY-32
        jr nc,.lands
        ld b,(iy+X)             ; not over her head
        ld a,(hero+X)
        sub b
        jr nc,$+4
        neg
        cp 16
        ret nc
        ld a,(iy+Y)
        add a,30
        ld hl,hero+Y
        cp (hl)
        ret c
        ld a,b
        add a,12
        ld b,a
        jp wound
.lands: ld (iy+Y),FLOORY-32
        ld (iy+INK),$05
        ld (hl),0
        ld a,2
        ld (hung),a
        ld (freeze),a
        ld hl,sfxbreak
        call sound
        ld a,(iy+X)             ; where it lies there is a step
        rrca
        rrca
        rrca
        add a,low (CELL+14*32)
        ld (.at),a
        ld c,PLANK
        call .top2
        ld a,(doing)
        cp LOOKS
        ret nz
        call .under
        cp 15                   ; is she in it?
        ld a,COVERS
        jp nc,.now
        ld (ix+SPR),255
        ld a,(iy+X)
        ld (ix+X),a
        ld a,INSIDE
        jp .now
.top2:  ld h,high (CELL+14*32)
.at     EQU $+1
        ld l,0
        ld (hl),c
        inc l
        ld (hl),c
        inc l
        ld (hl),c
        ret

; It fell for nothing: the rope comes down for it.
.lying: ld a,(doing)
        cp INSIDE
        jr z,.nope
        cp QUIET
        jr z,.nope
        ld a,(hl)
        cp 40
        ret c
        ld a,(rope)
        cp 7
        jr nc,.hauls
        call .line1
        ld hl,rope
        inc (hl)
        ret
.nope:  ld (hl),0
        ret
.hauls: ld a,3
        ld (hung),a
        ld c,EMPTY
        call .top2
        ld hl,sfxdoor
        jp sound
; Up, two lines a frame, or eight if she threw it.
.rises: ld c,2
        ld a,(doing)
        cp BURSTS
        jr nz,$+4
        ld c,8
        ld a,(iy+X)
        cp BELLX
        jr z,.plumb
        ld b,2
        jr c,$+4
        ld b,-2
        add a,b
        ld (iy+X),a
.plumb: ld a,(iy+Y)
        sub c
        ld (iy+Y),a
        ld hl,rope              ; as much rope as there is room for
        sub BELLY
        rrca
        rrca
        rrca
        cp (hl)
        jr nc,.taut
        dec (hl)
        ld a,(hl)
        call .line0
.taut:  ld a,(iy+Y)
        cp BELLY+1
        ret nc
        ld (iy+Y),BELLY
        xor a
        ld (hung),a
        ld hl,sfxland
        jp sound

; The cell of rope A under the knot, there or not.
.line0: ld hl,.nothing
        jr .strand
.line1: ld hl,.threads
.strand:
        add a,BELLY/8
        add a,a
        add a,a
        add a,a
        push hl
        push af
        ld a,15
        ld bc,1
        call .box
        pop af
        pop hl
        push hl
        push af
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        ld de,ABASE+15
        add hl,de
        ld bc,1<<8|1
        ld a,$01                ; as what it hangs from
        call .tint
        pop af
        pop hl
        ld b,8
.twist: push bc
        push af
        call .lay
        pop af
        pop bc
        inc a
        djnz .twist
        ld a,254                ; her, if she is before it
        ld (hero+CUR+7),a
        ret
.threads:
        db $18
.nothing:
        db 0

; A flame stops her, and a breath is lost; but not one after another.
.felt:  ld a,(ix+LIFE)
        ld (ix+LIFE),200
        cp 200
        ret nc
        ld a,(tired)
        or a
        ret nz
        ld a,(doing)
        dec a
        cp SPENT-1
        ret nc
        ld a,70
        ld (tired),a
        ld a,COVERS
        call .now
        call .her               ; back, away from it
        ld c,-4
        jr nc,$+4
        ld c,4
.by:    ld a,(ix+X)
        add a,c
        cp 18
        ret c
        cp 215
        ret nc
        ld (ix+X),a
        ret
; A dot the way she faces.
.onward:
        ld a,(west)
        add a,a
        neg
        inc a
        ld c,a
        jr .by
; Carry if the light is to her left. A = how far.
.her:   ld a,(dark)
        or a
        jr nz,.unseen
        ld a,(hero+X)
        ld (aimx),a
        ld a,(hero+Y)
        ld (aimy),a
.unseen:
        ld a,(aimx)
        sub (ix+X)
        ret nc
        neg
        scf
        ret

; A picture of hers, to the side she faces.
.pose:  add a,a
        ld hl,west
        add a,(hl)
        add a,S_SANG0
        ld (ix+SPR),a
        ret
; The same, and it hurts to touch: her box is as wide as she stands.
.solid: call .pose
.hurts: ld a,(ix+X)
        add a,12
        ld b,a
        ld a,(ix+Y)
        add a,15
        ld c,a
        call herod
        ld hl,11<<8|20
        call near
        ret nc
        jp wound

; She stands in the dark, sees who came, and turns.
.sees:  ld (ix+SPR),S_SANG9
        cp 50
        jr z,.wakes
        cp 70
        ret c
        ld a,COMES
        jp .now
.wakes: ld hl,sfxwake
        jp sound

; To the light, a lurch and a drag. With no light she stands and sings to where it was.
.walks: ld hl,breath
        ld a,(hl)
        or a
        jr z,.draws
        dec (hl)
        call .her
        sbc a,a
        and 1
        ld c,a
        ld hl,west
        cp (hl)
        jr z,.ahead
        ld hl,steps             ; it takes her a while to turn
        inc (hl)
        ld (ix+SPR),S_SANG9
        bit 3,(hl)
        jr z,.hurts
        ld (hl),0
        ld a,c
        ld (west),a
        jr .hurts
.ahead: call .her
        cp 6
        ld a,(dark)
        jr c,.rests
        or a
        jr nz,.rests
        ld hl,steps
        inc (hl)
        ld a,(hl)
        and 15
        ld c,a
        cp 13
        jr nc,.drags
        call .onward
        ld a,2
        jp .solid
.drags: cp 14
        ld a,3
        jp nz,.solid
        ld hl,sfxstep
        call sound
        ld a,3
        jp .solid
.rests: ld a,(clock)
        rlca
        rlca
        rlca
        and 1
        jp .solid
.draws: ld a,(rings3)
        inc a
        cp 3
        jr c,$+4
        ld a,2
        ld (notes),a
        ld a,FILLS
        jp .now

; The throat fills: half, whole, and it shakes.
.fills: dec a
        ld hl,sfxwarn1
        call z,sound
        ld a,(time)
        cp 8
        ld c,1
        jr c,.filled
        ld c,4
        cp 26
        jr c,.filled
        ld a,SINGS
        call .now
        jr .gives
.filled:
        ld a,c
        jp .solid

; The note leaves her mouth at once, and she holds it.
.sings: ld c,a
        push bc
        ld a,5
        call .solid
        pop bc
        ld a,c
        rra
        rra
        rra
        and 3
        ld c,1                  ; E, B, C
        jr z,.voice
        inc c
        dec a
        jr z,.voice
        ld c,4
.voice: call .sing
        ld a,(time)
        cp 30
        ret c
        ld hl,notes
        dec (hl)
        ld a,FILLS
        jr nz,$+4
        ld a,SPENT
        call .now
        ld a,(doing)            ; a second breath is a short one
        cp FILLS
        ret nz
        ld a,8
        ld (time),a
        ret
.gives: ld iy,orb0
        ld a,(iy+ALIVE)
        or a
        jr z,$+6
        ld iy,orb1
        call .her
        ld hl,$0200
        ld a,20
        jr nc,.right
        ld hl,-$0200
        ld a,-4
.right: add a,(ix+X)
        ld (iy+X),a
        ld (iy+Y),HERY+2
        ld (iy+VX),l
        ld (iy+VX+1),h
        ld (iy+VY),0
        ld (iy+VY+1),1          ; down to the floor, or to who is on a ledge: not the
        ld a,(rings3)           ; first time
        or a
        jr z,.goes
        ld a,(aimy)
        cp HIGHER+10
        jr nc,.goes
        ld (iy+VY+1),-2
.goes:  ld (iy+SPR),S_WAVE
        ld (iy+ALIVE),1
        ld hl,sfxspit
        jp sound
; A note that has come to its height keeps it.
.glides:
        ld iy,orb0
        call .glide
        ld iy,orb1
.glide: ld a,(iy+ALIVE)
        dec a
        ret nz
        ld a,(iy+VY+1)
        or a
        ret z
        rla
        ld a,(iy+Y)
        jr c,.climbs
        cp ALONG
        ret c
        ld (iy+Y),ALONG
        jr .level
.climbs:
        cp HIGHER+1
        ret nc
.level: ld (iy+VY+1),0
        ret

; Out of breath, her head hangs: this is when she may be passed.
.spent: cp 34
        jr nc,.again
        ld a,6
        jp .solid
.hides: cp 16
        jr nc,.again
        ld a,7
        jp .solid
.again: ld a,(rings3)
        ld b,a
        ld a,PACE0
        inc b
.less:  sub 14
        djnz .less
        ld (breath),a
        ld a,COMES
        jp .now
.looks: cp 30                   ; it missed her
        jr nc,.again
        ld a,8
        jp .pose

; In the bell: short, short, long, each time weaker. Then she throws it up, twice.
.inside:
        ld a,(time)
        ld c,1
        cp 8
        jr c,.still
        cp 16
        jr c,.knocks
        inc c
        cp 26
        jr c,.still
        cp 34
        jr c,.knocks
        ld c,4
        cp 44
        jr c,.still
        ld hl,rings3            ; the last time the long one does not come
        bit 1,(hl)
        jr nz,.never
        cp 64
        jr c,.knocks
        cp 72
        jr c,.still
        ld hl,rings3
        inc (hl)
        ld a,(hl)
        add a,S_TOLL0
        ld (pic),a
        ld a,3
        ld (hung),a
        ld c,EMPTY
        call .top2
        ld hl,sfxbreak
        call sound
        ld a,BURSTS
        jp .now
.never: cp 110
        ret c
        ld hl,foe2+INK
        ld (hl),$01
        xor a
        ld (inroom),a
        ld a,QUIET
        jp .now
.knocks:
        push bc
        ld hl,pic
        rra                     ; one way and the other
        rra
        and 1
        ld b,a
        ld a,(rings3)
        add a,a
        add a,b
        add a,S_SWING0
        ld (hl),a
        pop bc
        jp .sing
.still: ld a,(rings3)
        add a,S_TOLL0
        ld (pic),a
        ret

; Wide open, in another colour.
.bursts:
        ld (ix+SPR),S_SANG10
        cp 24
        jp c,.hurts
        cp 60
        jr nc,.calmer           ; and at her, whoever is there
        ld c,a
        push bc
        call .her
        sbc a,a
        and 1
        ld (west),a
        call .onward
        call .onward
        pop bc
        bit 2,c
        ld a,2
        jp z,.solid
        inc a
        jp .solid
.calmer:
        ld a,20
        ld (breath),a
        ld a,COMES
        jp .now

; The lamp may answer now.
.quiet: cp 50
        ret c
        xor a
        ld (lair),a
        ld (foe0+ALIVE),a
        ld (foe1+ALIVE),a
        ld (foe2+ALIVE),a
        ld a,M_CHOIR
        call fulfil
        ld a,SEAL
        call loosen
        jp answer

; Work on C columns from A on.
.box:   ld (.col),a
        ld (.wide),bc
        ret
; HL = line A of the box, from the top of a picture.
.line:  rrca
        rrca
        rrca
        ld h,a
        and $E0
.col    EQU $+1
        or 0
        ld l,a
        ld a,h
        and $1F
        ld h,a
        ret
; Lay the bytes at HL on line A of the room, the clean one and the screen.
.lay:   push af
        push hl
        call .line
        ld b,h
        ld c,l
        pop hl
        ld a,b
        add a,high BG
        ld d,a
        ld e,c
        call .put
        ld a,b
        add a,high BUF
        ld d,a
        ld e,c
        call .put
        pop af
        push hl
        call scraddr
        ld a,(.col)
        or l
        ld e,a
        ld d,h
        pop hl
.put:   push bc
        push hl
.wide   EQU $+1
        ld bc,0
        ldir
        pop hl
        pop bc
        ret

; Colour A for B rows of C cells from HL, in the room and on the screen. HL goes on.
.tint:  push de
        ld e,a
.row:   push bc
        push hl
        ld b,c
.in:    ld (hl),e
        ld a,h
        add a,$58-high ABASE
        ld d,h
        ld h,a
        ld (hl),e
        ld h,d
        inc hl
        djnz .in
        pop hl
        ld bc,32
        add hl,bc
        pop bc
        djnz .row
        ld a,e
        pop de
        ret

; What C sings, E B C from the lowest, in two frames.
.sing:  ld hl,(sfx)             ; something louder
        ld a,h
        or a
        jr z,.free
        ld de,-note
        add hl,de
        ld a,h
        or a
        ret nz
.free:  ld hl,.pitch
        ld a,c
        rra
        jr c,.tone
        inc hl
        inc hl
        rra
        jr c,.tone
        inc hl
        inc hl
.tone:  ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,note
        di
        ld b,2
.two2:  ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ld (hl),255
        inc hl
        djnz .two2
        ld (hl),b
        inc hl
        ld (hl),b
        ld hl,note
        ld (sfx),hl
        ld (sfxnow),hl
        ei
        ret
.pitch: dw 336|13<<12,224|13<<12,212|13<<12
