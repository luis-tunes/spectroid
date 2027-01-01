; How it begins: see THE STORY IN WORDS in NOTES.md. Four scenes that go by the tune, and cannot
; be hurried. It is in the bank of events.asm, and has the objects, BG and BUF to itself.

GROUND  EQU 15                  ; the row they stand on
EDGE    EQU 22                  ; the column where it ends, in the last scene

prologue:
        call black
        ld hl,$4000             ; nothing on the last two rows either
        ld de,$4001
        ld bc,$1AFF
        ld (hl),0
        ldir
        ld a,B_OPENING
        ld hl,T_OPENING
        call play
        ld hl,times
        ld (coming),hl
        ld hl,0
        ld (now),hl
        ld (scene),hl
        xor a
        ld (toldof),a
        ld (ticks),a
.frame: ld hl,ticks
.sync:  ld a,(hl)
        or a
        jr nz,.go
        halt
        jr .sync
.go:    ld (hl),0
        ld hl,(now)
        ld e,a
        ld d,0
        add hl,de
        ld (now),hl
        ld hl,clock
        inc (hl)
        call present
        call typing
        ld a,(bangs)
        or a
        call nz,bang.on
        ld hl,.acted
        push hl
        ld hl,(scene)            ; what goes on in this scene
        ld a,h
        or a
        ret z
        jp (hl)
.acted: ld hl,(coming)          ; and what comes
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ld hl,(now)
        or a
        sbc hl,de
        pop hl
        jr c,.draw
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,d
        or a
        ret z                   ; the end
        ld c,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld (coming),hl
        ld hl,.draw
        push hl
        push de
        ld h,b
        ld l,c
        ret                     ; to it, with what it wants in HL
.draw:  ld hl,render
        call abroad
        jr .frame

; A letter every five frames. HL = row, column, how many, letters.
tells:  ld d,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld a,(hl)
        inc hl
        ld (toldof),a
        ld (letter),hl
        ld (spotof),de
        ret
typing: ld hl,toldof
        ld a,(hl)
        or a
        ret z
        ld a,(now)              ; a late frame does no harm
        ld b,a
        ld a,(typed)
        sub b
        neg
        cp 5
        ret c
        ld a,b
        ld (typed),a
        dec (hl)
        ld hl,(letter)
        ld a,(hl)
        cp " "
        push hl
        ld hl,sfxkey
        call nz,sound
        pop hl
        ld de,(spotof)
        ld bc,1<<8|$45
        call leaf.put
        ld (letter),hl
        ld hl,spotof
        inc (hl)
        ret

; The tower that goes down from the ground, and its lamp at the bottom.
tower:  ld h,$48                ; but for the name of the game
        call painting
        ld hl,$4800             ; the ground
        ld b,32
.line:  ld (hl),$FF
        set 1,h
        ld (hl),$55
        res 1,h
        inc l
        djnz .line
        ld hl,ABASE+8*32
        ld de,$5800+8*32
        ld bc,14*32
        ldir
        ld hl,$5800+8*32
        ld b,32
.ink:   ld (hl),$45
        inc hl
        djnz .ink
        ld hl,lamp
        ld (scene),hl
        ret
; The picture of the title by way of BG: from the third H on the screen, its colours in ABASE.
painting:
        push hl
        ld de,BG
        ld hl,picture
        call abroad
        pop de
        ld e,0
        ld h,d
        ld l,e
        set 5,h                 ; from $4000 to $6000
        ld a,$58
        sub d
        ld b,a
        ld c,e
        ldir
        ld hl,BG+$1800
        ld de,ABASE
        ld bc,704
        ldir
        ret

; Its light says short, short, long.
lamp:   call beacon
        jr c,lamps
        ld c,$01
        jr lamps.in
lamps:  ld c,0                  ; 0 as it was painted
.in:    ld hl,ABASE+14*32+12
        ld b,8
.row:   push bc
        ld b,10
.cell:  ld a,(hl)
        cp $47
        jr z,.put
        ld a,c
        or a
        jr nz,.put
        ld a,(hl)
.put:   ld de,$5800-ABASE
        push hl
        add hl,de
        ld (hl),a
        pop hl
        inc hl
        djnz .cell
        ld de,22
        add hl,de
        pop bc
        djnz .row
        ret

; It goes dark, and the tower with it.
dies:   ld hl,0
        ld (scene),hl
        ld hl,sfxsnuff
        call sound
        ld hl,$5800+9*32
        ld b,0                  ; 256, and the rest
        call .dim
        ld b,13*32-256
.dim:   ld a,(hl)
        or a
        jr z,$+4
        ld (hl),$01
        inc hl
        djnz .dim
        ret

; Nothing but black, and no one. HL = cells of ground.
blank0: push hl
        xor a
        ld (toldof),a
        ld hl,0
        ld (scene),hl
        call black
        ld hl,BG
        ld de,BG+1
        ld bc,5631
        ld (hl),0
        ldir
        ld hl,BG
        ld de,BUF
        ld bc,5632
        ldir
        ld hl,$4000
        ld de,$4001
        ld bc,6143
        ld (hl),0
        ldir
        ld hl,ABASE
        ld de,ABASE+1
        ld bc,703
        ld (hl),0
        ldir
        ld hl,hero
        ld b,NOBJ
        ld de,OBJ
.none:  ld (hl),0
        add hl,de
        djnz .none
        pop hl
        ld a,l
        or a
        ret z
ledge: ld b,l
        ld c,0
.cell:  ld h,high BG+GROUND
        call .lines
        ld h,high BUF+GROUND
        call .lines
        ld hl,$4000+(GROUND&24)*256+(GROUND&7)*32
        ld a,l
        add a,c
        ld l,a
        ld (hl),$FF
        inc h
        inc h
        ld (hl),$55
        ld hl,ABASE+GROUND*32
        ld a,l
        add a,c
        ld l,a
        ld (hl),$45
        ld hl,$5800+GROUND*32
        ld a,l
        add a,c
        ld l,a
        ld (hl),$45
        inc c
        djnz .cell
        ret
.lines: ld l,c
        ld (hl),$FF
        set 6,l
        ld (hl),$55
        ret

; Three keepers, each with its light.
guards:
        ld hl,32
        call blank0
        ld ix,foe0
        ld a,80                 ; it is drawn on whole cells only
.next:  ld (ix+ALIVE),1
        ld (ix+SPR),S_SALT
        ld (ix+INK),$46
        ld (ix+X),a
        ld (ix+Y),GROUND*8-TALL
        ld de,OBJ
        add ix,de
        add a,40
        cp 196
        jr c,.next
        ret
; The one at HL is salt.
salted: ld de,INK
        add hl,de
        ld (hl),$05
        ld hl,sfxrock
        jp sound

; A light in the dark, and who carries it.
alva:   ld hl,EDGE
        call ledge
        ld hl,hero
        ld (hl),1
        ld a,112
        ld (hero+X),a
        ld a,GROUND*8-TALL
        ld (hero+Y),a
        ld a,$47
        ld (hero+INK),a
        xor a
        ld (hero+SPR),a
        call here1
flash:  ld a,1
        ld (bangs),a
        ld hl,sfxlight
        jp sound

; She walks to where the ground ends, and goes down.
goes:   call black.line
        ld hl,walks
        ld (scene),hl
        ret
black.line:
        ld hl,$5800+18*32
        ld b,32
.l:     ld (hl),0
        inc hl
        djnz .l
        ret
walks:  ld a,(hero+X)
        cp EDGE*8-6
        jr nc,.falls
        ld hl,clock
        bit 0,(hl)
        ret z
        add a,2
        ld (hero+X),a
        rrca                    ; a step every eight pixels
        rrca
        rrca
        and 31
.six:   sub 6
        jr nc,.six
        add a,6
        add a,a
        add a,S_RUN0
        ld (hero+SPR),a
        ret
.falls: ld a,S_FALL
        ld (hero+SPR),a
        ld hl,hero+VY
        inc (hl)
        ld a,(hl)
        rra
        rra
        and 7
        inc a
        ld hl,hero+Y
        add a,(hl)
        ld (hl),a
        cp 148
        ret c
        xor a
        ld (hero+ALIVE),a
        ld h,a
        ld l,a
        ld (scene),hl
        ret

; The name of the game, over the tower.
title2: ld hl,0
        call blank0
        ld h,$40
        call painting
        ld hl,ABASE
        ld de,$5800
        ld bc,704
        ldir
        ld a,17
        ld (bx),a
        inc a
        ld (by),a
        ld hl,lamp
        ld (scene),hl
        jp flash

; When, what, and with what. T_OPENING turns at 0, 768, 1152 and 1536, and strikes at 1248 and 1920.
times:   dw 2,tower,0, 30,tells,.one, 215,tells,.two, 410,tells,.three, 540,dies,0
        dw 768,guards,0, 800,tells,.four, 870,salted,foe1, 960,salted,foe0, 1050,salted,foe2
        dw 1152,blank0,0, 1248,alva,0, 1300,tells,.five
        dw 1536,black.line,0, 1550,tells,.six, 1750,goes,0
        dw 1920,title2,0, 2304,0
.one:   db 1,5,22,"VESPER, THE LIGHTHOUSE"
.two:   db 3,4,24,"DUG DOWN INTO THE CLIFF,"
.three: db 5,7,18,"WENT DARK TONIGHT."
.four:  db 18,3,25,"ITS KEEPERS ARE SALT NOW."
.five:  db 18,2,27,"YOU ARE ALVA, THE LAST ONE."
.six:   db 18,5,21,"BRING BACK THE LIGHT."

coming: dw 0
now:    dw 0                    ; frames since it began
scene:   dw 0
toldof: db 0                    ; letters to come
typed:  db 0                    ; when the last one did
letter: dw 0
spotof: dw 0
