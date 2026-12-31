# SPECTROID

A descent for the ZX Spectrum 128K, in Z80 assembly.
An original game: hero, rooms, pictures and music are its own.

![The title](assets/pictures/title.png)

![Nine moments of the game](assets/pictures/play.png)

You are Alva, a moth, small, hooded, with a lamp that shoots. Find the
ember, the sail, the gleam and the dark, and five vials of life. Then go down.

A lamp that burns heals her, and is where she comes back to. The clock runs: under ten
minutes is gold, under twenty silver, under thirty bronze.

## Play

The tape is in [Releases](https://github.com/luis-tunes/spectroid/releases/latest), and here.
Load `spectroid.tap` in an emulator, or on The Spectrum from a FAT32 USB
stick, with the model set to 128K.

    O P     move            M       jump
    Q       aim up          SPACE   shoot
    A       aim down        G       ember
    W       aim up ahead    S       gleam
    ENTER   map, pause      F       put out the lamp
    C       on the title, go on from a code
    T       on the map, quit to the title: it asks, Y goes and N stays

The arrows move and aim as well, and then the left hand has Z to jump and X to shoot.
On The Spectrum itself they are CAPS SHIFT with 5, 6, 7 and 8.

Hold Q or A while moving to aim at a slant, standing still to aim straight.
A aims straight down only in the air. W aims up at a slant always.
Hold G until five lights are lit, and let go: the ember flies in an arc, lies
burning where it lands, breaks crusts and lights wicks.
On The Spectrum a USB pad can press the keys. Pick the game on the stick, SPACE for its
settings, Map controls, and give each button a key:

    pad     O P Q A         left button     SPACE shoot
    bottom  M jump          top button      G ember
    right   S gleam         L               F lamp
    R       W up ahead      Back            ENTER map

Joystick, with nothing set: up jumps, fire shoots, down gleams, down and fire is the ember.
Hold fire a moment first, and up and down aim instead: each push is a shot.

The pause shows a code of 20 letters. Write it down, and type it on the title
another day to go on, though not for a medal: the clock is not in it. 0 takes a letter
back, ENTER gives up.

## What is where

    spectroid.tap   the game, ready to load
    src/            the game, all of it Z80
    assets/rooms/   the world: a text file a room, and world.py that joins them
    assets/art/     the hero, the creatures, the stone and the scenery, drawn by sums
    assets/music/   the tunes and the effects, written as notes
    assets/packed/  all of that as the Spectrum keeps it, for the assembler
    assets/pictures/  how it looks
    tools/          the packer, the memory map, the profile, the camera
    test/           a robot that plays the real tape, and what it proves
    NOTES.md        every decision, every format, the memory map

A room is a drawing in letters: `#` rock, `=` a ledge, `s` where she starts.
This is all there is to the first one, `assets/rooms/00-the-cliff.txt`:

    ##                            ##
    ##                            ##
    ##                            ##
    ##                            ##
    ##                            ##
    ##                            ##
    ##                            ##
    ##                            ##
    ##                            ##
    ##                            ##
    ##                            ##
    ##                            ##
    ##                            ##
    ##
    ##                 =====
    ##  s
    ##           ####        g
    ##           ####
    ################################
    ################################
    ################################
    ################################

![The rooms](assets/pictures/rooms.png)

![The hero, frame by frame](assets/pictures/sprites.png)

## Build

    make            the tape. Wants only sjasmplus

That is the whole build. The rest is for who changes something:

    make assets     draws, composes and packs assets into assets/packed
    make test       plays the whole game on a simulated 128K
    make check      proves the rooms are well made and the game can be finished
    make fuzz       a minute of random keys in every room, looking for faults
    make people     made-up players, and what the way costs them
    make race       what the hidden ways save
    make prof       where the time of a frame goes, room by room
    make mem        what fills each bank, and what is left
    make look       rooms.png, sprites.png, moves.gif; make look A=9 is one room
    make hear       the tunes as wav; make hear A=watch is one
    make film       spectroid.mp4, picture and sound

and one part of the game alone, built and then played by the robot:

    make lab        a room to try the hero in, with every power, for you to play
    make lens       the first meeting with Falena
    make moth       the second
    make bell       the Choir
    make nadir      the First
    make flee       the way out after Falena

All that is made goes to `build`. These want Python with
`pip install numpy scipy pillow skoolkit`, and
[zx0](https://github.com/einar-saukas/ZX0). The film also wants ffmpeg.

## Why Python

There is none in the game: every byte the Spectrum runs is assembler, and the
tape is made without it. Python is the pencil and the examiner. It draws the
scenery, which is sums over whole pictures, and it holds a simulated 128K by
the hand, exact to the clock, and plays the game to the end after every change.

The unpacker, `src/dzx0.asm`, is by Einar Saukas and Urusergi: `src/LICENSE.zx0`.

## Licence

Copyright (C) 2026 luis-tunes. The game, its rooms, pictures and music are under the
GNU General Public License, version 3: `LICENSE`. The unpacker keeps its own.
