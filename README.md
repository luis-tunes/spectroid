SPECTROID

A descent for the ZX Spectrum 128K, in Z80 assembly.
An original game: hero, rooms, pictures and music are its own.

You are Alva, a moth, small, hooded, with a lamp that shoots. Find the
ember, the sail, the gleam and the dark, and five vials of life. Then go down.

KEYS

    O P     move            W       aim up
    Q       jump            D       aim down
    SPACE   shoot           S       gleam
    A       ember           F       put out the lamp
    ENTER   map, pause
    C       on the title, go on from a code

Hold W or D while moving to aim at a slant, standing still to aim straight.
D aims straight down only in the air.
Hold A until five lights are lit, and let go: the ember flies in an arc, lies
burning where it lands, breaks crusts and lights wicks.
Joystick: up jumps, fire shoots, down gleams, down and fire is the ember.
Hold fire a moment first, and up and down aim instead: each push is a shot.

The pause shows a code of 20 letters. Write it down, and type it on the title
another day to go on. 0 takes a letter back, ENTER gives up.

PLAY

Load spectroid.tap in an emulator, or on The Spectrum from a FAT32 USB
stick, with the model set to 128K.

BUILD

    make        spectroid.tap
    make test   plays the whole game on a simulated 128K
    make fuzz   a minute of random keys, looking for faults
    make prof   where the time of a frame goes, room by room
    make check  proves the rooms are well made and the game can be finished
    make mem    what fills each bank, and what is left
    make look   rooms.png, sprites.png, moves.gif
    make film   spectroid.mp4, picture and sound
    make lab    lab.tap, a room to try the hero in, with every power
    make lens   lens.tap, the first meeting with Falena, played by itself
    make moth   moth.tap, her second meeting, the same way
    make bell   bell.tap, the Choir, the same way
    make nadir  nadir.tap, the First, the same way
    make flee   flee.tap, the way out after Falena, the same way

Needs sjasmplus, zx0 (https://github.com/einar-saukas/ZX0) and
pip install numpy scipy pillow skoolkit. The film also needs ffmpeg.

FILES

    spectroid.asm   the game
    far.asm         the map, the ending and Falena, in a bank
    swift.asm       what runs every frame: the hero, mostly, in a fast bank
    light.asm       what the lamp does: the weapons, in another
    moves.asm       lamps, doors and hot air, in another
    events.asm      what happens to the rooms: lamps that go, stones that fall
    dzx0.asm        unpacker, by Einar Saukas and Urusergi
    world.py        rooms, as text
    graph.py        the world to come, and proof that it can be finished
    scenes.py       sculptures behind the rooms
    skies.py        what hangs behind the sculptures
    chalk.py        what the keepers drew on the walls, seen in the dark
    paint.py        paints the rooms in two colours a cell
    actors.py       sprites
    rock.py         six stones, and how the Spectrum lays them
    music.py ay.py  tunes and effects, and how to hear them
    sound.asm       the player of both
    data.py         packs it all into banks
    game.py walk.py prof.py film.py   the simulated machine, the test, the
                    profile, the film
    fuzz.py         random keys in every room
    feel.py         how the hero moves, measured
    lab.py          the room of make lab
    lens.py falena.py   the rooms of make lens, and the test that plays them
    moth.py falena2.py  the same for her second meeting
    bell.py choir.py    the same for the Choir
    first.py            the First, drawn
    nadir.py thefirst.py  its room alone, and a robot that plays it
    flee.py         the test of the way out after Falena
    check.py        shape, doors, things and colours of the rooms
    way.py          walks every room with the real physics, looking for traps
    mem.py          the memory map
    look.py         the pictures; "look.py 9" is one room with a grid
