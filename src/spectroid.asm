; SPECTROID. A descent for the ZX Spectrum 128K, 50 frames a second.
;
; Every room is one painted screen, unpacked on entry.
; BG    the clean room.   BUF  the room with sprites.
; Each frame: copy last frame's changes to the screen ahead of the beam,
; run the game, erase from BG, draw into BUF. Music runs on the interrupt.
;
; Here are the numbers everyone uses, the start, the main loop, and at the end
; what lives in each bank and the tape. tools/pack.py makes the .inc and .bin files.

        DEVICE ZXSPECTRUM128
BG      EQU $6000               ; 176 rows of 32
ABASE   EQU $7600               ; the room's colours
CELL    EQU $7900               ; what each cell is made of
THINGS  EQU CELL+704
TABLES  EQU $7C00
BUF     EQU $A000
FAR     EQU $EF00               ; code in a bank, what is rare: it may call anything but
                                ; what changes the bank, and may jump to that
B_FAR   EQU 7
SWIFT   EQU $E340               ; code in a fast bank, what runs every frame
HYMN    EQU $E4C0               ; and in a third
B_HYMN  EQU 3
B_FOES  EQU 4
B_MOVES EQU 3
EVENTS  EQU $E000               ; and in a fourth
B_EVENTS EQU 6
PACK    EQU $5B00               ; the state as 12 bytes, and a spare one before
TEXT    EQU PACK+16             ; and as 20 letters in fours of five
B_LIGHT EQU 4
GRAV    EQU $0040               ; rising
FALL    EQU $0060               ; heavier on the way down
LEAP    EQU -$0500
GLIDE   EQU $0100               ; the fall under the sail
LIFT    EQU -$0200              ; and the climb in hot air
HOVER   EQU $0040               ; up, at the top of it
KICK    EQU 32                  ; walking, in 32nds of a pixel a frame
FAST    EQU 64
RUN     EQU 8                   ; gained a frame on the ground
STEER   EQU 12                  ; and in the air
STOP    EQU 16                  ; lost with no key held
DRIFT   EQU 8
; TALL, her height and a statue's, is in world.py. Y is the top of it
SIDE    EQU 4                   ; the first row that meets a wall, and how far to the next
RIB     EQU 5
KNEES   EQU 14                  ; the row where the hero folds

EMPTY   EQU 0                   ; cells
ROCK    EQU 1
BARRIER EQU 4
SAVE    EQU 9                   ; places: a lamp to come back to
TOUCH   EQU 10                  ; one that a touch lights
STRIKE  EQU 11                  ; one that a shot lights
LIT     EQU 12                  ; one that is lit
PLACES  EQU 3
STATUE  EQU 13                  ; those that do not bite: stands
WEIGHT  EQU 18                  ; the counterweight
MOTH    EQU 14                  ; drifts
WALKER  EQU 15                  ; a statue that walks, and does
SPIDER  EQU 16                  ; comes down a thread
WHEEL   EQU 17                  ; rolls
SINGER  EQU 19                  ; the statue that sings
BELLOWS EQU 23                  ; blow the lamp out
GLARE   EQU 25                  ; eyes
EMBERS  EQU 27                  ; what a foe leaves
DEAD    EQU 30                  ; one that comes apart: wanes
BOSS    EQU 32                  ; and above: each has its own code. in falena.asm
CHOIR   EQU BOSS+1              ; in choir.asm
FIRST   EQU BOSS+2              ; in first.asm
PLANK   EQU 2
RDOOR   EQU 3
WALL    EQU 4
HOT     EQU 5                   ; air that lifts the sail
HATCH   EQU 9                   ; H
SHADE   EQU 12                  ; rock while her lamp burns, air while it is out
DUSK    EQU 7                   ; a ledge, but only in the dark
WICK    EQU 6                   ; any flame lights it
LOCK    EQU 8                   ; and above: rock until a mark opens it
SEAL    EQU 14                  ; the silk that shuts a room until its boss is done: see shut
LIFTED  EQU 15                  ; the counterweight: rock, but with a picture of its own
FALSE   EQU 13                  ; looks like rock, and is until she is out of Pendulum

SIGIL   EQU 55                  ; a thing: a boss is behind a door here, and it says so at the colours xy
SHAM    EQU 56                  ; a thing: the false rock is only y, and x is where, 1 west or 31 east
GLOW    EQU 57                  ; a thing: the cells of colour x are of colour y
GLOOM   EQU 60                  ; a thing: there is shade or dusk
HEART   EQU 58                  ; a thing: the light to put out in the end
SNUFF   EQU 59                  ; a thing: the snuff to take
SAIL    EQU 61                  ; a thing: the sail to take
BLOW    EQU 62                  ; a thing: no hot air yet, x is its colour when it comes
OPEN    EQU 63                  ; a thing: cells that go

; object
ALIVE   EQU 0                   ; kind, 0 none
SPR     EQU 1
X       EQU 3                   ; 8.8, this is the whole part
Y       EQU 5
VX      EQU 6
VY      EQU 8
TIME    EQU 10
INK     EQU 11                  ; 0 keeps the colours of the place
CUR     EQU 12                  ; col, row, height, width, ink, ink col, ink width, picture
OLD     EQU 20
LIFE    EQU 28
STILL   EQU 29                  ; needs no drawing
OBJ     EQU 30
NOBJ    EQU 14

        ORG TABLES                 ; what the rooms are made of
        INCLUDE "rooms.inc"
        ASSERT $ <= $8000

        ORG $8000
start:  jp load

begin:  di
        ld sp,$C000
        ld hl,$BE00             ; interrupt table
        ld de,$BE01
        ld bc,256
        ld (hl),$BD
        ldir
        ld a,$C3
        ld ($BDBD),a
        ld hl,isr
        ld ($BDBE),hl
        ld a,$BE
        ld i,a
        im 2
        call stick
hush:   ld a,B_WATCH
        ld hl,T_WATCH
        call play
        ei
title:  halt                    ; the loading picture waits for a key
        ld hl,clock
        inc (hl)
        call blink
        ld h,a                  ; and the lamp of the picture with it
        ld l,a
        ld ($5800+17*32+16),hl
        ld ($5800+18*32+16),hl
        ld a,(told)
        or a
        ld a,1
        ld (told),a
        ld de,22<<8|6
        ld hl,tstart
        ld b,20
        call z,print
        call input
        ld a,$FE                ; C: a code to go on from
        in a,($FE)
        and 8
        ld hl,recall
        jp z,afar
        ld a,(press)
        or a
        jp z,title
        ld hl,(23672)
        ld a,(clock)
        xor l
        or 1
        ld l,a
        ld (seed),hl

newgame:
        call forget
        IFNDEF FLEE
        ld a,(told)             ; a code has been here before
        dec a
        ld hl,prologue
        ld a,B_EVENTS
.story: IF STORY
        call z,afar.to
        ENDIF
        call forget
        ENDIF
        xor a
        ld (ticks),a
        ld a,5
        ld (hp),a
        ld (maxhp),a
        IFDEF LAB
        ld a,31
        ld (powers),a
        ENDIF
        IFDEF SECOND
        ld a,M_FALENA
        call mark
        ENDIF
        ld a,1
        ld (face),a
        ld (hero+ALIVE),a
        ld a,$47
        ld (hero+INK),a
        ld a,48
        ld (hero+X),a
        ld a,STARTY
        ld (hero+Y),a
        IFDEF FLEE              ; begins as Falena goes: see make flee
        ld a,FLIGHT
        ld (where),a
        ld a,200
        ld (hero+X),a
        ld a,144-TALL
        ld (hero+Y),a
        ld a,4
        ld (powers),a
        ld a,SHOT
        call mark
        ld a,M_CRUST
        call mark
        ld a,M_WICK
        call mark
        ld a,M_FALENA
        call mark
        ENDIF
        ld hl,opening
        call afar
        call enter

main:   ld hl,ticks             ; one game frame per interrupt, or late
.sync:  ld a,(hl)
        or a
        jr nz,.go
        halt
        jr .sync
.go:    ld a,(hl)
        ld (hl),0
        ld hl,jiffy             ; what the night has lasted
        add a,(hl)
        ld (hl),a
        call present
        call think
        call render
        ld hl,jiffy
        ld a,(hl)
        sub 50
        jr c,main
        ld (hl),a
        ld hl,second
        call afar
        jr main

forget: ld hl,vars
        ld de,vars+1
        ld bc,varsend-vars-1
        ld (hl),0
        ldir
        ret

; The picture of the title, to DE.
picture:
        ld a,B_PICTURE
        call setbank
        ld hl,PICTURE
        jp dzx0_standard

; Call HL, which may change the bank, for who lives with events.asm.
abroad:  call .to
        ld a,B_EVENTS
        jp setbank
.to:    jp (hl)

; Leave the game for the title, as it was when the tape stopped.
quit:   ld sp,$C000
        ld de,$4000
        call picture
        xor a
        ld (told),a
        jp hush

; Carry while the signal is lit: short, short, long, dark.
beacon: ld a,(beat)
        cp 36
        jr nc,.long
        cp 18
        jr c,$+4
        sub 18
        cp 9
        ret
.long:  cp 60
        ret

; The 20 letters of the last line of text follow it.
blink:  call beacon
        ld a,$47
        jr c,$+4
        ld a,$41
        ld hl,$5800+22*32+6
        ld b,20
.l:     ld (hl),a
        inc hl
        djnz .l
        ret

        INCLUDE "room.asm"
        INCLUDE "screen.asm"
        INCLUDE "game.asm"
        INCLUDE "wings.asm"
        INCLUDE "interrupt.asm"
        INCLUDE "dzx0.asm"

tstart: db "SPACE START   C CODE"

told:   db 0
seed:   dw 1
song:   dw 0
tune:   dw 0
tunebank: db 0
next:   dw 0                    ; what waits for the pulse
nextbank: db 0
playing: dw 0
left:   db 0
layer:  db 0                    ; 128 a tune of a zone. What is silent: 1 B, 2 C. 64 the boss is done
mute:   db 0                    ; the same, as it is heard
bank:   db 0
ticks:  db 0
beat:   db 0                    ; these two together
bars:   db 0
bar:    db 0
fall:   db 72
tide:   db 0                    ; the first row under the sea, 0 none
sfx:    dw 0
sfxnow: dw 0
kempston: db 0
regs:   ds 14                   ; registers in the order of ports
        ALIGN 16
ports:  db 0,1,8,11,12,13,2,3,9,6,7,4,5,10
; Fetch the banks with the ROM loader.
codeend:
        ASSERT codeend <= BUF

        ORG BUF                 ; runs once, before there is a room
load:   ld hl,$C000             ; a 48K machine has no second bank
        xor a
        call .bank
        ld (hl),$55
        ld a,1
        call .bank
        ld (hl),$AA
        xor a
        call .bank
        ld a,(hl)
        cp $55
        jr nz,.small
        ld hl,.list
.next:  ld a,(hl)
        inc hl
        cp 255
        jp z,begin
        push hl
        call .bank
        ld ix,$C000
        ld de,$4000
        ld a,$FF
        scf
        call $0556
        pop hl
        jr .next
.bank:  or $10
        ld bc,$7FFD
        out (c),a
        ld ($5B5C),a
        ret
.small: ld a,2
        call $1601
        ld hl,.text
        ld b,.textend-.text
.put:   ld a,(hl)
        rst 16
        inc hl
        djnz .put
        ret
.list:  db 0,4,1,3,7,6,255
.text:  db 22,11,6,16,7,17,2,"NEEDS A 128K SPECTRUM"
.textend:
        ORG BUF+5632
rev:                            ; every byte the other way round
v=0
        REPT 256
        db (v&1)<<7|(v&2)<<5|(v&4)<<3|(v&8)<<1|(v>>1)&8|(v>>3)&4|(v>>5)&2|v>>7
v=v+1
        ENDR
        INCLUDE "data.inc"

        INCLUDE "vars.asm"
        ASSERT high daze = high (daze+3)

allend:
        ASSERT allend <= $BDBD

        SLOT 3
        PAGE B_FAR
        ORG FAR
        INCLUDE "end.asm"
        INCLUDE "words.asm"
        INCLUDE "map.asm"
        INCLUDE "weight.asm"
        INCLUDE "map.inc"
farend:
        ASSERT farend <= $FFFF

        PAGE B_HYMN
        ORG HYMN
        INCLUDE "falena.asm"
        INCLUDE "choir.asm"
        INCLUDE "first.asm"
        INCLUDE "moves.asm"
hymnend:
        ASSERT hymnend <= $FFFF

        PAGE B_FOES
        ORG SWIFT
        INCLUDE "signal.asm"
        INCLUDE "hero.asm"
        INCLUDE "foes.asm"
        INCLUDE "light.asm"
swiftend:
        ASSERT swiftend <= $FFFF

        PAGE B_EVENTS
        ORG EVENTS
        INCLUDE "events.asm"
        INCLUDE "prologue.asm"
eventsend:
        ASSERT eventsend <= $FFFF

        ORG $5D00
basic:  db 0,10
        dw .end-.line
.line:  db $FD,$B0,'"31743":',$E7,$B0,'"0":',$DA,$B0,'"0":',$D9,$B0,'"0":',$FB,':',$EF,'""',$AA,':'
        db $F4,$B0,'"23739",',$B0,'"111":',$EF,'""',$AF,':',$F9,$C0,$B0,'"32768"',13
.end:
        EMPTYTAP "spectroid.tap"
        SAVETAP "spectroid.tap",BASIC,"SPECTROID",basic,basic.end-basic,10
        ORG $4000
        INCBIN "title.scr"
        SAVETAP "spectroid.tap",CODE,"SPECTROID",$4000,6912
        SAVETAP "spectroid.tap",CODE,"SPECTROID",TABLES,allend-TABLES
        SLOT 3
        MACRO BANK n,file
        PAGE n
        ORG $C000
        INCBIN file
        SAVETAP "spectroid.tap",HEADLESS,$C000,$4000
        ENDM
        BANK 0,"bank0.bin"
        BANK 4,"bank4.bin"
        BANK 1,"bank1.bin"
        BANK 3,"bank3.bin"
        PAGE 7
        ORG $C000
        INCBIN "bank7.bin"
        ORG PLAYER
        INCLUDE "sound.asm"
        ASSERT $ <= NOTES
        SAVETAP "spectroid.tap",HEADLESS,$C000,$4000
        BANK 6,"bank6.bin"
