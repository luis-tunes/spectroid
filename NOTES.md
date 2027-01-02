NOTES

An original game with the feel of the great 2D exploration games: lonely,
dark, find a power, go back, open the way. It is not a remake and copies no
other game's name, hero, rooms, pictures or music.

DECIDED

- The game is called spectroid. The last room is still called NADIR.
- Runs in 128K mode, on The Spectrum and in emulators.
- The licence is GPL 3, for code, rooms, pictures and music. dzx0.asm stays BSD, and
  its notice goes with every tape. A release is a tag, vX.Y.Z, with the tape of main.
- Beauty and music come first, then feel, then size.
- Shooting only, no sword.
- The hero is Alva, a moth: round hood, two feelers, two eyes in the dark, a short cape
  wide at the hem, and a lantern hung from its handle, never a gun on an arm.
- Eight keys, those of most Spectrum games: O P move, Q aim up, M jump, SPACE flame, F lamp,
  A down on the counterweight, ENTER map. Held, SPACE is the ember and M the sail; A and M
  together are the gleam. She aims ahead or up, no other way. See KEYS.
- One still, painted screen a room. No scrolling.
- No two rooms share a backdrop or a sky.
- Scenery is dim, and dimmer where the hero can stand. Rock and ledges are
  bright. Alva is white in a pocket of dark, so nothing behind is lit.
- She is 12 by 20, in a picture 16 wide, and lights two columns, not three: at 24 the black
  block about her showed more than she did. What is left out of the two, four dots at her
  back or two in front, takes the scenery's ink, with a dark edge. Her box, her
  walk and what she touches are as before. The dive and the sail stay wide.
- Each zone has its own tune, and each boss. See MUSIC.
- One signal runs through the game: short, short, long, dark, on frames 0, 18
  and 36 of a bar. Every fourth bar it falls through the scenery as light,
  from the top down. It never touches the rock or the hero.
- Each zone's tune opens by asking in that rhythm: fifth, ninth, tenth. Only the
  end of the game answers, in the major.
- Falena's tune is Alva's theme backwards. Bar 0 is the lens, bar 1 she comes, then
  eight bars go round: beats on steps 0, 3 and 6, silence, her blow on step 10.
- Taking an item plays a short tune of its own, then the zone's starts again.
- A zone's tune comes in on the next pulse, every 48 frames, so no change is a
  cut. A boss and a found item do cut in.
- Tunes are kept as notes, not as registers: sixteen take less than two did.
- Walking tops at one sprite step a frame, so it is smooth. Full speed takes
  five frames, a stop or a turn on the ground next to none.
- A jump is 48 pixels high and takes 38 frames, 18 at a tap. It falls faster
  than it rises. Alva is light but does not float.
- A jump asked five frames before landing or after an edge still counts. Near
  the ground it waits for it rather than spend the wings.
- A corner clipped by three pixels does not stop a jump.
- Of two ways held, the last wins.
- The sail opens while the jump is held in the air: she falls a pixel a frame,
  and with her feet in hot air climbs two. A held jump then crosses 140 pixels
  of flat ground, not 74. Let go and she falls. It is no second jump.
  At the top of the hot air she hovers. A jump asked just above the ground
  keeps the sail shut, so that it is not lost.
  Her cape is the sail: it opens as a moth's wings, and her legs swing below.
- A lamp to come back to mends her each time she comes into its room, once a visit,
  lit or not. It must never be better to fall than to walk back hurt.
- One screen for the map and the pause: windows of a tower by night. The room
  the hero is in follows the signal. A yellow thread is a door nobody tried, a
  flame a lamp to come back to. Below, the powers held and their keys.
- In the room only life shows, as one large flame and a number, 7/9. A row of flames was
  too long, and past ten ran into the eyes beside it. Under a half the flame burns low;
  the last one beats red with the signal.
- A new zone is named before its room. A lamp says LIT: RETURN HERE.
- The pause shows a code of 20 letters that brings the game back another day, at
  the last lamp. Nothing is written to tape. A wrong letter turns it red.
- When the hero falls the dark closes in, a ring at a time, until only Alva and her lamp are
  left. No menu: the lamp calls back at once. See HER GESTURES.
- The title is one picture, the one the tape loads: the T of the name goes on
  down as a lighthouse, and the light at the bottom asks with the signal.
- At the end every room seen lights up, then they go out one by one, the deepest
  first. Only the lamps one comes back to stay lit, until the day comes from
  below and Vesper is black against it: IT IS MORNING. It is one of the few
  times the paper is not black. The last light, put out, leads there.
- On a stick of one button the order counts. Fire held for eight frames, then
  up or down, aims, and each push shoots. The stick first is as ever: up jumps,
  down dashes, down and fire is the ember.
- Being hurt throws the hero off for ten frames. A hit foe turns white, a kill
  holds the world for three frames.
- Weight costs no pictures: squat is how many rows the hero loses at the knees,
  one less each frame. A landing takes as many as the speed, a jump 3, a shot 2,
  the counterweight 3 when it stops.
- Hurt, she is red for the ten frames she is thrown, then blinks, two frames there and two
  not, for the forty in which nothing hurts her. See CONTACT.
- Standing still she blinks her eyes in the signal, every other bar. When
  something is found or lit she holds up the lantern.
- Dust is for quiet rooms: with two foes or an orb about there is none.
- A lamp takes the signal to light, frames 0, 18 and 36: one cell, five, nine.
  The great one then lights its own picture a row a frame, up and down from it.
  What a lamp opens waits for the nine, then goes from the top, a row each four
  frames.
- Hot air is seen to rise: every eighth row is dim, and that climbs two pixels a
  frame, as fast as the sail. Colours alone, on the screen only.
- With the new jump TANK 1 can be had without wings. Left in as a shortcut.
- "make check" must pass before new rooms go in: doors meet, colours obey,
  and from any place one can get to, with any set of powers, there is a way on.
- Plain files, no frameworks, small commits.
- src is the game, assets what it shows and plays, tools what makes them ready, test what
  proves it. All that is made goes to build. No file lies loose but the tape, this, the
  README and the Makefile.
- A source is named for what it does, not for the bank it runs from: the end of
  spectroid.asm says that.
- assets/packed is kept in the repository, so the tape is made by the assembler alone, in
  a second. After any change to assets, make assets; make test does it by itself.
- Python never runs on the Spectrum and is not needed to make the tape. It draws, for the
  pictures are sums over whole arrays and that is what numpy is for, and it tests, for
  skoolkit is a whole 128K, contended memory and all, that a program can hold by the
  hand. C would want both written again, some thousands of lines, for the same bytes; awk
  and make have neither. Looked at on 2026-12-31. If one day it is to go, the packer is
  the first: it only reads, sorts and calls zx0.
- One statement a line, in Python as in assembler.

THE BODY

Less is more: all that moves was made smaller and thinner, so that the room is black and what
matters is seen at once.

- Her height is TALL, in world.py, 20 where it was 28, and every place that needs it asks for
  it: the machine through rooms.inc, the tests through robot.py. Y is the top of her head, so
  what depends on the floor is written from her feet: on most floors Y is 144-TALL.
- Her feet, her width of 8 to the rock, her step, her jump of 48 by 74, her glide and her keys
  did not change, so neither did the rooms. make check finds the same doors open with the same
  powers as before: no passage of three cells lets her in too early.
- Rock meets her at 4, 9, 14 and 19 rows from the top: no gap is wider than a cell, and the
  last is her lowest row.
- Everything small is drawn a dot at a time in actors.py, a row a word; only what turns or is
  round is posed large and reduced. A picture of hers is 520 bytes, was 728; the banks got
  10 KB back.
- A creature stands on the floor of its picture, and extent in game.asm says half its size.
  Touch is where the two boxes meet, hers 8 by 20, with nothing added. Her dart has two dots
  more, in her favour; an orb is 4 by 4. Bosses keep their own measures.
- What is found is 8 by 8 on a cell of its own, so its colour stays in it.
- A note of the Choir runs at the height of her middle, or it would pass over her.

HER GESTURES

Her picture is told, in show, from what she is that frame, and changes nothing she does: no
step, jump or key waits for it. So feel in walk.py measures the same with them and without.

- A turn on the ground shows her from the front for three frames, lamp before her. In the
  air she looks the other way at once, and a shot has its own pose at once too.
- Twelve frames at full speed are a run. Let go after one and she leans back for the four
  frames it takes her to stop. After a few steps she only stops.
- Falling 66 pixels, 3 frames as fast as she can, she lands on a knee for eight frames. Any
  key has her up, held or new. A jump on the flat is 48, and she only bends.
- There is no gathering before a jump: it would be a wait.
- While the ember gathers a light beats at the lamp, small and large, four frames each.
- Fallen, she comes down if she was in the air, then her lamp leaves her hand and rolls 16
  pixels, turning over, while she sinks and lies down. Its flame fails and is the last to go.
- Back at the lamp she lies there dark, her light comes back from it, and she gets up: 46
  frames, and any key has her standing. Nothing hurts her as long as it lasts.
- Her feelers go with her eyes when she stands: nothing was added there.

CONTACT

One could stand inside a statue that had just bitten, and nothing happened. Now there is one
rule for whoever hurts, and contact in walk.py holds each of them to it.

- A blow is one flame. She is thrown some 24 pixels away for ten frames, over it if there is
  rock behind her. Whoever did it goes back a cell if it has room, and stands for 25 frames,
  bright. Neither the spider on its thread nor the flea in the air goes back.
- When she stops blinking and they still touch, it hurts again. Nobody sleeps on a blow.
- A statue asleep wakes when touched, and warns as ever before it bites. The blind moth at
  rest feels a touch as well.
- What hurts is in a bright colour, so the spider at rest is too. A painted statue is as dark
  as the scenery, $01, and one asleep a little lighter, $05.
- A flame that hits who does not feel it, the moth, the urchin, the bellows or the echo,
  ends there in a grey star with a dry click. An ember goes through them, so none guards
  a crust or a wick. The painted statues are scenery and the oil drop is too small.
- Whoever comes in within 32 pixels of danger has 25 frames before it can hurt.
- No key is silent: SPACE before the great lamp is a spark and a click, and lighting the lamp
  inside the shade a click and a shiver.
- traits in foes.asm says all this of each kind.

KEYS

There were twelve, and he who played said it was too many. A power is now something more
that a key does, not a key more.

- SPACE shoots as it goes down. Held for 20 frames the lantern is ready, and letting go
  throws an ember; let go before, nothing more happens. Four frames pass before
  anything is seen, so a tap is a flame and no more.
- The lamp points ahead or up. The slants and down are gone, with five pictures of her:
  3640 bytes. Pointing up she stops, for then the key says one thing; in the air
  she goes on. From the ground nothing is out of reach that was not: way.py says so.
- The gleam is M with A held, on the ground and in the air, and never on the
  counterweight, where A is its own. Without the gleam it is a plain jump. A pressed
  while M is held is nothing, so the sail never gleams.
- O P Q A and SPACE are what a Spectrum player's fingers look for.
- On a keyboard of bare wires three keys at the corners of a square press the fourth.
  ghosts in walk.py proves that no handful presses another key that means something.
  Run it before a key is moved.
- The arrows move and aim too, for who looks for them first. They are CAPS SHIFT with 5 6 7 8,
  and while it is held the row of 6 to 0 is not a Sinclair stick. Z jumps and X shoots,
  beside CAPS SHIFT: C would have pressed 8 with X and up on bare wires, and so walked.
- A pad on The Spectrum gives one key a button. README.md says which. As a joystick, with
  nothing set: up jumps, down gleams, fire is SPACE, and while it is held up aims. On the
  counterweight up and down are its own.
- A key is shown in two places: with a power when it is found, and on the counterweight
  while she stands on it. No room says what to do but the last: see THE STORY IN WORDS.
- The pause says what the 20 letters are for, and the keys. At its top right, where Vesper
  has no room, it counts the vials and the keepers found, of five each. The marks are
  listed by pack.py, in map.inc, so a code brings the count back too.
- A keeper on the map is a small hooded figure in the first pane of its room, grey, and
  yellow once lit. Only rooms that have been seen show theirs.
- A star on the map, white while the beacon of her own room is dark, says where she is
  awaited. It shows the place, never the way. story in world.py has the order, passed
  what SNUFF makes needless, and the journey in walk.py fails if it is not the order
  things are done in.
- T on the map quits to the title, and only after a question: Y goes, N or any key of the
  game stays. The title's picture is packed once more in a bank for that, 1277 bytes.
- In SALT TREE the night comes in by the hole in the roof, so the way on is seen.

THE WORLD

Agreed on 2026-12-30. graph.py holds it as data and proves that the end can be
reached from anywhere, falls included. Run it after any change to a door.

- Every name and message in the game is in English, 16 letters at most. Alva
  and Falena are names of their own and stay.
- Vesper is a lighthouse dug down into a cliff. Its lamp burns the oil of a
  living thing at the bottom, the Sleeper. The last act is to put it out.
- 34 rooms, 14 of them landmarks, and a secret one. Zones: THE WATCH, PENDULUM, SALT, THE PRESS,
  PITCH, NADIR. graph.py has the name of each room.
- Powers in order: FLAME the shot, EMBER lights wicks, SAIL glides and rises
  in hot air, GLEAM goes through glass, SNUFF puts out one's own light. No
  ammunition. Also five VIALs of life and five salt KEEPERs to find.
- Falena is met twice: first to flee from, later to understand. The Choir may
  be met at any time after the sail. The First is last.
- The signal is short, short, long, dark. Every tune is made from it.
- Milestones: the Watch, Pendulum and the escape, Salt,
  the Press, Pitch, Nadir, polish.

ROOMS

With the wall behind black, most rooms were empty boxes: 16 cells of rock in 448, and five
were crossed both ways by holding one key. Now the rock is the picture, and it is played.

- 60 to 140 cells of rock inside, in one to three large masses, and never the same block
  twice. Three heights of floor, no ledge under three cells, no way under three.
- One idea a room, that can be said in a sentence and is not said again: the arch of THE
  GATE, the neck of HOURGLASS, the two pans of COUNTERWEIGHT, the trunk of SALT TREE.
- From the way in one sees where it goes, or what there is to win, reached or not.
- Holding one key never crosses a room: plain in walk.py. Four are left quiet on purpose,
  THE STAIR, TWO HANDS, THE SUNDIAL and THE HEART.
- SCREW PRESS and THE TURBINE are one shaft: the same axle stands in both, with a way up on
  each side of it, east by steps and west on hot air. THE FALL and SALT CHIMNEY, and NO
  FLOOR and MANY EYES, keep their walls on the same columns.
- The stone over the shafts of SCREW PRESS goes with the mark furnace, for with steps hot
  air alone does not hold her back.
- NO FLOOR has none from its west wall to the hot air. Who falls lands in MANY EYES, unhurt.
- She jumps 48 lines and 74 dots. A stand at row 10 or higher under a hole in the ceiling lets
  a plain jump out, so where hot air is the gate there is none: way.py finds it.
- Nothing stands where she comes in: whoever waits at a door is hurt by no one for two
  seconds, one and a half in MANY EYES. Nothing to jump over under a spider.
- An ember lands 80 dots away. What it must break is that far from a place to stand.
- On the way out after Falena what falls never shuts a room: the stones of COUNTERWEIGHT did.

CAUSES

- What she hits is tied, in plain sight, to what moves. One rule for the whole game: fire
  runs along a yellow cord, and what the cord holds falls, or what it touches burns.
- KEEPER'S HOUSE: the cord holds the trapdoor under it. It burns from the top, and the
  door drops. WICKWORKS: the cord is tied to the silk over the way out. THE FURNACE: it
  leads to the burner, and a pipe goes from there to the air that begins to rise.
- Any fire lights a cord, flame or ember, anywhere along it. What burnt stays gone.
- The other door is silk, white and crossed, the same that shuts a room in a fight. It is
  of whoever lives behind it, and goes when they do. No stone opens by itself.
- A new thing that opens another follows one of these, or is not made. Keep what shows it
  in cells or in paint.py, never in the scenery.

PENDULUM

- The counterweight brings her down to WEIGHT LANDING. EMBER lies in HOURGLASS and
  opens the crust of GREAT COG, the way she came. WICKWORKS has the second cord:
  it hangs on the wall where she lights it, goes under the floor and comes up at the silk,
  so she goes over the rock to follow it. The moth there flies to the lamp that waits.
- THE LENS: she comes in inside the silk and can only go on. Its mark, falena,
  opens the silk of both ways between WICKWORKS and THE ROPE.
- Down is always open, up is hot air and wants the sail. The hatch under WEIGHT
  LANDING opens from below, so the short way back is won, not given.
- The hatch is drawn as planks between two bars.
- The lamps of WEIGHT LANDING and WICKWORKS stand on the way, the second at the very
  door of THE LENS: whoever falls to Falena is back with her in seconds.
- The second spider of GREAT COG hangs over the way to HOURGLASS. Run and it misses,
  stop and it comes. The first hangs under the axle. The wheel of WICKWORKS starts far from
  where she lands, so it is seen before it is met.

SALT

- She falls into THE FALL and cannot climb back: that wants the sail, and the sail is
  up in TWO HANDS, past a crust in THE GALLERY. So the way out teaches it.
- THE FALL and THE GALLERY have a siphon: a hanging wall, hot air behind it and a
  pillar. Without the sail nobody passes, so nobody meets the Choir without it.
- THE BELL is entered from above, and what falls in does not climb out. The east
  door is silk and opens when the Choir answers. Its hot air comes with the
  fight and is not in world.py.
- THE SKULL lies behind glass: a tank for who comes back with the gleam.
- The lamp of THE FALL is on the shelf one crosses to THE GALLERY.
- SALT CHIMNEY goes up to THE FALL, a round trip, and east to THE PRESS.
- One creature a room: the singer in THE GALLERY, the crab in SALT TREE, the
  urchin in SALT CHIMNEY. SALT TREE has two, on its low branches. The statue of SALT TREE wakes in the light.
- Glass shines on each side by its own cell, for THE BELL has it on one side only.

THE PRESS

- Cold when she comes: no hot air anywhere, so nothing goes up. THE FURNACE has the
  third cord, with a burner at its end, and its mark, furnace, brings the air to
  the whole zone and to THE GATE, where a tank has been out of reach from the start.
- The gleam lies in GLASSWORKS, whose glass is the way back to THE FALL. It opens the
  flue of THE FURNACE too, and the keeper of PIPEWORKS.
- THE RIBS leads up to THE LENS and OIL CISTERN to MANY EYES. The first is silk until
  falena2, the second is shade, rock while the lamp burns.
- Drop and bellows in PIPEWORKS, the bellows before the glass of the keeper and off the way,
  stove in SCREW PRESS and GLASSWORKS, drops in THE TURBINE and THE FURNACE. THE RIBS
  has a drop alone: over two columns of hot air a stove or bellows makes too many frames late.
- OIL CISTERN has the eyes and the drop: dry on the rock above, short through the basin.
- No lamp that keeps her place stands where anything reaches her: she wakes there. The
  lamp of the zone is in PIPEWORKS, away from the stove.

PITCH

- Its first door is the glass of HOURGLASS, seen since the beginning: who has the gleam
  walks in. No music, only the heart of the Sleeper.
- Down is open as far as THE NEST, where SNUFF is, and the only way out of there is made
  of the flames SNUFF puts out: over the wall and in, but not back. There is no danger
  and nothing else to do, so she learns it there, and knows it in MANY EYES, OIL CISTERN
  and NO FLOOR, west of which it hides THE LENS.
- When she takes SNUFF the game says FALENA IS BACK, and WEIGHT LANDING says that
  FALENA HOLDS IT, the lift down. THE LENS says how she is fought. Before, nothing did.
- That wall is the east door of THE LENS, so with the new power in hand the first one
  she meets is Falena.
- Falena stays away from THE LENS after the first meeting until who comes has EMBER and SNUFF.
  Without it nobody could win, and the room would be a trap.
- falena2 takes the floor of THE LENS away: a short way down to THE PRESS.
- The lamp to come back to is on the far side of NO FLOOR, where the eyes of PITCH DARK
  do not reach. Creatures: eyes in PITCH DARK, eyes and blind moth in MANY EYES.

NADIR

- The counterweight of WEIGHT LANDING, the way she came in, goes to THE BOTTOM once
  choir and falena2 are won.
- Its shaft passes the whole world by, so the room below is not next door: shaft in
  world.py.
- Three rooms, no creature: a lamp, the First, the last light. In THE HEART nothing
  can hurt her and there is one thing to do.

FORMATS

What everyone builds on. Change one only together with the engine, the test
and this text, in the same commit.

- Coordinates: pixels, origin top left. A room is 256 by 176, or 32 by 22
  cells of 8. X moves in steps of 2. Speeds are 8.8 fixed point a frame.
- Rooms: assets/rooms, a text a room, 22 rows of 32, letters as in world.py. # rock, =
  ledge, R crust, B glass, ~ cord, lower case marks a thing. near gives each room its
  neighbours: north, south, west, east, or None. An opening must meet the one next door. at
  is its place on the map, on a grid of any size: the windows shrink to fit.
- Zones: world.py, a line for each theme: stone, tune, colour on the map,
  whether its lamps spit. A line may end in a mark and another theme: until the
  mark is there the zone is like that one. The engine knows no room by number.
  regions has the name of each line, 16 letters at most. On the map keep yellow
  and white for what they mean.
- Room in memory: 32 columns of 176 bytes of pixels, then 704 colours,
  704 cells, and things as kind, x, y, ended by 255. Two zx0 streams.
- Rock: rock.py, 16 by 8 cells of stone for each zone, 1032 bytes,
  packed, and unpacked in BUF when she comes in. The last 8 are the hem: how the last four
  lines of rock end where it is open below, two cells wide, another in each zone: arches,
  teeth, bricks. It only takes stone away: what hangs looks like it hurts. Past its side the
  stone goes on 4 cells lower, so no floor repeats. The room's own pixels have none: the
  machine lays it on entry over cells 1 and 8, starting elsewhere in each room, trims the
  edges and draws only the cells that touch the air, bit 6 of their colour. The rest is black.
  A door counts as air for the rock beside it, so there is an edge when it opens; under false
  rock that is gone the machine lays the floor by itself. lay in rock.py does the same.
- What she walks on, floor or ledge, is the same in every zone: a line, a gap, dots. Three
  lines in all.
- Colours: rock, ledges and hot air bright, scenery not, paper black. Hot air is
  drawn as two thin threads that rise, in bright blue.
- Sprites: actors.py, a name and two bitmaps, picture and mask, 24 wide or 8.
  20 rows for the hero and the statues, 16 for foes and blasts, 9 for shots, 8 for items.
  In memory each row is keep-mask, pixels, a byte at a time, one column
  wider than drawn, four shifts of 2 pixels. Items have one shift. A shift
  whose outer column is empty is kept, and drawn, without it.
  NAME becomes S_NAME, and S_NAME_L looks left. Left is right drawn backwards,
  through a table, a little slower. The names in TWICE in pack.py keep both
  sides: the ones on screen when a frame is short.
- A sprite's entry is five bytes: bank, height, address, and flags. Bits 0 to 3
  a full four columns at that shift, 4 a small one,
  5 the hero 16 wide, columns 4 to 19 of 24, 6 with 5 looks left, 7 drawn backwards.
- Two pictures that one object may wear, one after the other, must not have numbers 64
  apart: renew takes them for the same. pack.py stops if they do.
- Hero: pace is speed, 64 is two pixels a frame, part what is left of a step.
  Set pace to push. While stun counts down the keys do nothing. The numbers are
  at the top of spectroid.asm and again in robot.py, which must move alike.
- Objects: 30 bytes, 14 of them, offsets at the top of spectroid.asm.
- Tunes: music.py, TUNES has a name, its bars and the bar to loop to. A bar is
  96 frames, 16 steps of 6. NAME becomes T_NAME and B_NAME, its bank.
- A tune is a line of seven bytes a bar: where its three voices are, and how far
  the bass is moved. A voice is notes, lengths and instruments, a byte each; an
  instrument is a byte a frame. The codes are in music.py, at INS and at packing.
  A bar written twice, or a bass moved up or down, is kept once.
- Effects: period, volume, noise for each frame, on channel B. In music.py from
  light to heavy: a light one never cuts a heavy one. All of them open each
  bank that has a tune, so they take no room from the code.
- Marks: 64 bits, what has happened for good. The first are the rooms seen,
  then one an item and one for each name in world.py. powers holds the items.
- Things: a byte of 64 + mark before a thing means only if the mark is there,
  128 + mark only if it is not. At most 63 bytes a room. Kind 63 clears all
  cells of the kind in its x. opens and when in world.py write these.
- Cells: 0 empty, 1 rock, 2 ledge, 3 crust, 4 glass, 6 cord, 8 L, 9 H, 10 X, 11 Z.
  From 8 up they are rock until a mark opens them. 5 is hot air, 7 z,
  12 N.
- Shade, N, is rock while the lamp burns and air while it is out. Dusk, z, is a ledge only
  while it is out. What is there is bright yellow and what is not dull blue. A thing of kind
  60 says the room has some. The lamp does not light while she stands in shade, by no key.
  Bit 7 is a cell on its way out, still rock, and bit 6 one that has turned to light. Its
  mark is there already.
- Events: there is no script. A lamp sets a mark, and what depends on the mark
  follows: cells open, things come or go, the zone's tune changes, the hero may
  shoot. gives in world.py names the mark: m by a touch, with a tune that
  answers, y by a shot. A lit lamp colours the nine cells round it, and m
  all the scenery: its place has bit 0 of x set. k is a lamp
  to come back to. At most three of these a room. In memory they are kinds 9 k,
  10 m, 11 y and 12 lit.
- Map: pack.py writes map.inc, the end of the far code: regions, 16 letters each,
  and plan, 3 bytes a room: its colour cell on the map, then bits 0 to 3 for the
  doors north, south, west and east and 16 for a lamp to come back to.
- marks in world.py is the order of the marks in the codes people have written down. Only
  add at the end: another order gives back another game.
- Code: marks, powers, maxhp, camp and a sum that starts at ROOMS, 12 bytes, five
  bits a letter, no I, O, 0 or 1. Changing what a mark means, or how many rooms
  there are, makes old codes useless. What must outlive the plug goes in there.
- Words: tell in words.asm says the 16 letters at DE on the row under the room for five
  seconds. After them comes a byte, 1 if the next line is to be said after this one.
  hints in world.py: a room, the powers it takes, a mark that must be there, one that
  must not, and what to say once the room has been named, | between lines.
  skills there has a column, a length and the letters of each power.
- Row 23: cls draws it once, sparks from column 24, and status only gives them colour.
  Life is columns 1 to 8 of rows 22 and 23: lives draws it when hp or maxhp change.
- Counterweight: a lift, and it looks like one: bright green, which nothing else is, a board
  and a round weight in a frame, chains from top to bottom that run with it, and arrows
  only for the ways it goes, each by turns with its key. paint.py draws it, points and
  links in weight.asm move it. Its cells are LIFTED, not ROCK, or the stone would cover it.
  p in world.py, 6 by 2 cells at column 13, row 16, over a hole,
  in two rooms one above the other. ride in world.py finds which way it goes.
  Standing on it, A held for ten frames rides down and Q up, not while she
  walks or shoots, 2 pixels a frame, through to the other
  room. It never moves alone and always waits at row 16. In memory it is kind 18
  with 1 for up and 2 for down in x, and in y the room it goes to if that is not next
  door, plus 128 if it is down: shaft in world.py. holds names the marks it needs to go
  down. The rest of the room stands still meanwhile.
  What it hides is kept in the printer's buffer, 5B28 to 5BFF.
- Hot air may wait for a mark: blows in world.py. Until then it is black and lifts
  nothing. In memory it is kind 62, after the lack of that mark, with the colour
  to come in x.
- Hatch: H opens, and sets its mark, when a head hits it from below. Use L, X or Z
  for what only another mark opens.
- The end: q is the last light, that asks. Kind 58, in THE LANTERN once she has answered,
  says that hers is now the one to put out. When she does, over is 3: the room loses its
  light row by row, and over becomes 1.
- Bosses: kinds from 32 up, F is Falena, C the Choir, I the First. things puts the kind in
  lair and the boss in foe0; boss sends it to falena.asm, choir.asm or first.asm and
  creatures leaves it alone. A shot that hits lowers LIFE, no more.

MEMORY

    4000 screen      6000 clean room    7600 colours    7900 cells, things
    7C00 tables of rooms; their neighbours are with the code
    8000 code        A000 room with sprites              B600 tables, variables
    5B00 the code, on the title and in the pause
    BD00 interrupt   C000 paged bank, stack below it

- Banks 0 4 sprites, then some in 6. 7 the effects, sound.asm and all the tunes.
  Rooms fill what is left of all, 1 and 3 first.
- 2 and 5 are always there: code and screen.
- Slow banks, shared with the screen, are the odd ones. On a +2A or +3 they are
  4 to 7, so half the sprites would be slower there. Not tried yet.
- signal.asm and hero.asm run from bank 4, E340 up: the hero and what else runs every frame
  but neither draws nor pages, for that bank is fast. Go there with swift.
- foes.asm comes right after them: the creatures, once a frame.
- light.asm comes right after that: what the lamp does. light goes there and back.
- moves.asm runs from bank 3, right after first.asm: lamps, doors and hot air.
  Go there with moves, from any bank: it puts back the one it came from.
- The far code runs from the end of bank 7, EF00 up: end.asm, words.asm, map.asm
  and weight.asm. Go there with afar. It may call anything but
  what changes the bank. New bosses should live in a bank the same way.
- sound.asm, the player, runs from bank 7 behind the effects, in the interrupt only.
  Its variables are there too. It takes 6651 T at worst on a 128. Bank 7 is slow on a
  +2A and +3 too, in another rhythm: not tried yet.
- The bosses run from the end of bank 3, E4C0 up, in the same way: falena.asm, choir.asm, first.asm.
  What Falena hides is in their bank too, and wings.asm puts it back when it has looked at her wings.
- events.asm runs from the end of bank 6, E000 up, and prologue.asm after it, their variables too. Go there with
  afar.to. What the stones hide is in the printer's buffer, 5B28 to 5BF7.
- A frame is 70908 T-states. Page through setbank only: the interrupt pages
  the tune's bank and puts back what is in (bank).

THE WATCH

- Salt statues are moths like Alva, with nobody in the hood. Still on a plinth,
  then two steps. 12 by 20, in cyan. The small moth is 16 by 11, two frames.
- A statue that only stands, e or g, is painted into the room on entry by plinth, and
  its place is free for another. In THE GATE it was redrawn whenever someone was
  near, 18000 T-states a frame: with random keys 38 frames in 100 came late, now 8.
- They are in WATCH in actors.py. The plinth needs one shift and one side, the
  moth is its own mirror. e and g stand still and are harmless. The letter is
  the upper of two cells above the floor for all of them.
- The lantern of THE LANTERN is lit by colours alone.
- Less is more, asked after 1.2.0. The black is the picture, and what is not black matters.
  See THE WALL BEHIND.
- Zones are told apart by how the ceiling ends and by the line of the floor, not by filling:
  stone and floor are blue and cyan in the Watch, magenta twice in Pendulum, cyan twice in
  Salt, blue and magenta in the Press, green twice in Pitch, magenta and cyan in Nadir.
  Red is no longer the stone of the Press: red is what hurts or what EMBER breaks.
- The First is in first.py and the singer in singer.py, both of the soft shapes of clay.py:
  limbs and ovals put one over another, each cutting a dark line round itself.
- N is rock of light, flames bright yellow, the same flame as life. They burn while hers
  does, and when hers is out they are out: dull blue, and air. A disc said nothing of
  that, and the first player never guessed. z is floor of dark, a new moon, dull blue
  while her lamp burns and bright when it does not. Only their colours change.
- THE BELL has a rope and a knot behind it; the bell on it is the boss's.
- The Watch has its six rooms. No shot before the great lamp is lit; the small
  lamp then takes a shot and opens the floor of KEEPER'S HOUSE. A moth that comes
  with the great lamp circles the small one, to show where to shoot.
- Winning the shot wakes nobody. A statue sleeps until Alva's own light is on it,
  one at a time, and that is so from the first room on.
- k and y are painted unlit, in dim yellow, for yellow answers to light. y hangs
  from the rock by a thread.
- SHOT is an EQU, so the code asks IF and not IFDEF, which only sees DEFINE.

CREATURES

Light moves them, each in its own way, so the lantern is a tool before it is a
weapon. Dim means asleep and harmless, bright means awake. foes.asm.

- f, the walking statue, stands with its back to you. The lantern, held level at
  it within 96 pixels, or a shot, wakes it: a creak, a turn, half a second, then
  it walks to the light. Turn your back and it stops after a second or so. Only
  awake does it bite, but to touch it wakes it too. Four shots.
- a, the clockwork spider, hangs from the ceiling, dim. Over a light it comes
  down a thread, a tooth of 8 lines at each tick, as far as the lantern or the
  first floor. A lantern held up to it drives it back. Two shots. It wants black
  behind it: over scenery its red spreads and the thread is lost.
- o, the loose wheel, rolls a tooth at each tick, falls off ledges and turns at
  walls and doors. Nothing breaks it. A shot sends it away from you.
- n, the small moth, does no harm. While a lamp waits to be lit it goes round
  that, 32 by 16 pixels, so it shows where a light is missing, without a word.
  Else it hangs under the ceiling at its letter and stirs when Alva comes near.
  It used to follow her and her shots, over her head, and no shot could touch it:
  the first to play it called it a pink bat, and annoying. It is always dim now.
- 1, the singer, is the walking statue turned inside out: silent while the
  lantern is held level at her, within 96 pixels. Without it her mouth opens on
  the first tick of the bar and an orb leaves on the third. Two of them on two
  sides cannot both be hushed. Shut, she looks like the harmless one.
- 2, the salt urchin, floats up in the light, and for a second and a half after,
  then sinks to where it was. So one lights it and passes under. A flame goes
  through it, an ember breaks it. Leave three or four rows over it, and never let it shut a way.
- 3, the crab, flees the light at half of Alva's speed and follows her, within 88
  pixels, when the light is elsewhere.
- 4, the oil drop, gathers for a tick and falls on the next, once a bar, twice
  with a lamp within 40 pixels. It falls in the left half of its cell's sprite.
- 5, the bellows, fill for four ticks, bright on the last, and blow for four, 64
  pixels each way. One walks against them at half speed; in the air one is
  thrown back. They blow the lamp out. Only an ember
  breaks them. No jump that must be made goes near them.
- 6, the stove, walks, turns to a burning lamp on the seventh tick, opens, and
  throws a coal on the first of the next bar. With the lamp out it stands cold.
  Embers do nothing to it.
  So bellows beside it take away the light and the danger at once.
- 7, the eyes, come straight to a burning lamp, through rock. A shot shuts them
  for two seconds and nothing kills them. Without a lamp they are not there.
- 8, the blind moth, goes to where a shot, a jump or a landing was heard. It does
  not hear steps, so one walks past it.
- Three signs in each: at rest it is dim, then for 12 to 24 frames it shows what it will
  do, in a pose of its own, and then does it. The statue turns and there are eyes in its
  hood; the spider opens its legs; the crab lifts its claws; the stove opens on a coal;
  the bellows fill by halves; the flea folds; the blind moth trembles; the eyes are slits.
- A flame that hurts makes it flinch: it stops for four frames, what walks is pushed back a
  few pixels, and the singer shuts her mouth until the next bar. Not the wheel: it keeps
  to its teeth.
- It comes apart as what it is: wanes. Kind DEAD, 30, harmless, and no shot stops at it.
  Salt stands a moment and wastes away from the head down; the spider lets go of its
  thread, which stays; the urchin and the flea drop, the blind moth drops turning over.
  draw leaves out the LIFE upper rows, so no picture is needed. fates says who does what, cry
  what is heard. What it leaves, the flame that mends, comes when it is gone.
- It sounds as what it is too: sfxcrumble for salt, sfxclang for clockwork and iron, sfxflesh
  for the blind ones. cry in foes.asm picks.
- A flame that ends one is only a star, so that the end is seen. An ember still bursts.
- What stays bright and what stays dark: the lamp out saves one from all but the
  crab and the moth that hears.
- 0, the flea, waits on the floor, dim. A burning lamp within 80 pixels makes it
  glow for a tick, then it leaps 45 pixels high at where Alva stood, lands and is
  spent for 48 frames. Run under it, or hit it when it is spent. Two shots. In the
  dark it sleeps.
- 9, the echo, is Alva in red, doing again what she did 32 steps before. It stands
  when she stands, so it never comes to who waits: it bars the way back. It needs
  a burning lamp: put it out and the echo is gone and begins anew. Flames pass
  through it, an ember ends it, the gleam holds it. After a touch it is gone too.
  One a room, for the steps are kept in one place. Its letter can be anywhere.
- After the Choir, mark choir, all are wilder: the singer sings and the stove throws
  twice a bar, the drop falls twice for anyone, the eyes and the blind moth are
  half as fast again, the crab follows from 136 pixels. One variable, wild.
- A flea and an echo in one room, with shots, make one frame in eight late: not both.
- A tick is 12 frames, an eighth of a bar, so all clockwork keeps the tune.
- The wheel, the crab, the stove and the blind moth are one picture each: its four
  shifts are four steps, so they move their legs because they move. The
  spider moves up and down only, so it needs one shift. 768 bytes for both.
- With three or more in a room and shots flying, one frame in nine is late. Two
  is a good number. Two singers or two stoves together cost one frame in four: one a
  room.

THE ROOM OF A BOSS

- It shuts behind her: silk, cell 14, over every way out in shut, room.asm. When it is over
  loosen takes it away. Who left by accident found the fight begun again.
- But nobody is kept who cannot win: asks says which powers each needs. Falena waits, the
  second time, until who comes has EMBER and SNUFF; the others let her go.
- Falling to a boss ends at the last lamp, as ever.
- The sign, S in world.py: a moth with rings in its wings, cut in the stone by the door. It
  says short, short, long in red, turns white and looks when she is in the same half of
  the room, and is a quiet yellow once that boss is done. Four rooms: signs in world.py.

COMING IN

- A room shows itself from where she comes in, and she is seen first: unveil in events.asm.
  By a side it opens over black, eight columns a frame for four frames.
- By the floor or the roof there is no black. The old room stays while the new one is unpacked,
  and is replaced row by row, so a shaft of two rooms, or the counterweight's, is one place.
- The room of a boss opens six times as slow, in silence, and only then the tune begins.
- 16 to 24 frames in all, most of them to unpack. comes in walk.py holds it under 25.
- Cold air has no lines at all: with black ink alone, a shot that went by showed them. They
  are unpacked again when it warms, nine frames once in a game.
- An item is a steady yellow and shines once a bar. It used to flicker all the time.

FALENA

The first meeting, in THE LENS. She cannot be beaten, only outlasted.

- One number, bosshp, is the light left in the lens: 16 bars of it, shown as six rings. Each
  bar takes one, each shot that feeds her two, at most one shot a pulse. What the
  lens loses she wears: magenta, cyan, yellow, and she strikes more often. It was 24, and
  who waits had nothing new to see after 16.
- Before a bar with a strike she takes the pose of it, with a shiver of wings to hear, and
  is lit short, short, long; she strikes in the dark. Wings up over her head it is dust,
  folded tight it is a dive.
- Dust falls over the hero and one step ahead. In the second and third part it comes with wind.
  The wind takes it thirty dots, so by a wall it starts that much before it: one corner was safe.
  A dive passes over whoever stands near a wall; in the middle one must jump.
- She is 32 by 32, and was 64 on the wall and 48 in the air: one size now, falena in actors.py.
  At rest her wings open and close, after a strike they hang, hit she cowers, and in the air
  she leans to where she goes: twelve pictures.
- She is no sprite: a mask cut a black box round her. She is a picture on whole cells, 4 by 4,
  drawn by wings.asm, which is in the fixed code because her bank is slow: into the room, then
  BUF, then the screen, a frame each, and only when her pose, colour or place is another. What
  she hides is kept in HIDDEN. Frames that come late went from one in 26 to one in 200.
- At the end she drinks the last ring, opens twice as large where the lens was,
  and is gone. It sets the mark falena, which opens the silk on the door.
- She needs the cells where she sits, columns 4 to 7 and 24 to 27 in rows 4 to 9, black, the
  lens in 10 to 21, and no ledge in columns 8 to 23 above row 18.
- make lens builds build/lens/spectroid.tap, that room alone, and plays it three ways.
- Her tune is cut in as the room opens, so its bars are the bars of the fight. Nothing
  may change it before she is gone.

The second meeting, in the same room. She is not beaten either: she gives it back.

- The lamps that wait beckon until one burns. She is gold and white while she drinks.
- She covers what is behind her body, and the lens stays behind her edges: a byte
  a row in each picture says which cells are more lens than moth. The lens takes her light
  only while she is not before it.
- The mark falena makes it the second time. The lens is dark, she is yellow with its
  light, and the lens and her colour go the other way: bosshp climbs from 0 by 8.
- She dives at the last light she saw, not at Alva: aimx, aimy. With the lamp out
  one walks away and she falls on an empty place. Dust goes there too.
- h in world.py is a lamp that only she minds. Three of them, at places .lamps in
  falena.asm knows. An ember lights one, and it burns until she comes. A flame lights it
  for half a second, and the game says what it needs: no shot at a lamp goes unanswered.
- In the dark she goes to the lamp that burns, sits on it and drinks. Any light that
  hits her then sends a third back to the lens, and that lamp is spent. If nobody
  does, it goes out and can be lit again. She has less patience each time: 160, 144
  and 128 frames. While she sees Alva's lamp she never goes to another.
- What a lamp is lives in its colour: $06 waits, $47 flares, $46 burns, $01 is spent.
- Then she opens her wings where the lens was, magenta again, and is gone. The mark
  falena2 brings all the light back, opens the stone, and the lamp answers.
- F must wait for !falena2 where both meetings are in the game, and nobody may come
  back between them without EMBER and SNUFF.
- make moth builds build/moth/spectroid.tap, that room alone from the east, and plays it three ways.

THE CHOIR

One singer of salt and a bell, in THE BELL. choir.asm, at the end of bank 3; singer.py
draws both. There were three that stood still, and nobody saw what to do with them: now
there is one, small, who walks, and one thing in the room that takes part.

- She has a body: a crown, a throat that fills like a frog's, arms, a gown that drags. Each
  state of hers is a pose of its own and lasts long enough to be read: walks, fills, sings,
  spent, covers her face, looks up, inside, bursts out. doing is the state.
- The throat is the warning, with a breath to hear, and the small spent figure is the rest. A note leaves her mouth,
  goes along the floor, and is jumped. The ledges are safe until the first fall: then the
  second note of a breath goes along them.
- Flames stop her, once in 70 frames, and take nothing. Only the bell does her harm.
- The knot over the bell is gold and white, as all that wants light. A flame undoes it and
  the bell falls: on her, if she is under it, or on Alva, or on nobody. Then it lies there
  40 frames, a step, and a rope comes down and hauls it up. Nothing is ever lost for good.
- She never goes under the bell by chance: she goes to where Alva is, and that is the fight.
- Three falls. After the first she is magenta and sings twice; after the second red, and the
  bell swings with the tune, so that it falls to one side. Her colour and the cracks of the
  bell are all the count there is. The floor she walks on takes her colour too, for her train
  is wider than the three columns of her ink.
- Inside the bell she knocks: short, short, long, the signal of the lamp. Then she throws it
  off and runs at Alva. The third time the long one does not come.
- Mark choir. Come back and the cracked bell is on the floor, so the thing C has no when.
- The bell is a sprite only while it moves. Still, it is drawn in the room and costs nothing:
  .show. Her poses are 18 dots wide, for then they take three columns in all four shifts.
- Both are 32 high: screen.asm keeps the tallest a sprite can be there in alone.tall.
- While the bell falls one frame in three comes late, by less than a fifth of one.
- make bell builds build/bell/spectroid.tap, that room alone, and plays it five ways.

THE WAY UP

What was approved: the last light asks, she answers, the sea lifts her through every zone,
and in THE LANTERN she puts out the only light left. No danger, no clock.

- The first person to get there took the last light for an item, and could not hear it for
  the music. So in THE HEART there is no music: the notes of the two are all there is.
- One answer used to be enough, and one in eight was right by luck. Now it asks three times,
  long; short, long; short, short, long; and one in sixty-four is. Over the light stand three
  arches, one a question: dull until it listens, white while she speaks, red if it is wrong,
  yellow for good if it is right. They say how far she is, and that she was heard.
- Her lamp goes out as she comes in, and burns as long as the key is held: the lamp or the
  flame, for in the dark either lights it. Up to 18 frames is short, 36 to 90 long. What is
  between, a word too many, a second without the next, or a word before it listens, half a
  second after its last, is wrong, and it asks that one again. What is won stays won. A tap
  of one frame is a word: a quick finger is not a mistake.
- It waits three seconds for her and asks again. Silence is not wrong.
- After three mistakes the question is written over the arches too, a cell for a short and
  four for a long, as it says it. Speaking too soon does not count for that.
- Then the Sleeper lights up, the mark rise is set and flee is 4. The sea comes in once, to
  her waist: row 15 of the three rooms at the bottom. After that every room is found full:
  to row 5 under WEIGHT HOUSE, to its floor there, and dry above. Whoever is in it has blue
  paper: tide, in screen.asm. Nothing that bites is in any room from then on, nor bosses.
- Signs show the way back to the counterweight, and from WEIGHT HOUSE to THE LANTERN. The
  hints in world.py may have several lines, and None for the mark that ends them: 63,
  which nothing may set.
- The sounds are tunes of one word: utter in events.asm.
- She walks back to the counterweight and holds up, as ever. The sea lifts it at half its
  pace, from THE BOTTOM to WEIGHT HOUSE without a stop: climb in world.py, a room or two a zone.
- A room on the way with no shaft gets one for that time: gap in weight.asm takes six columns
  of stone away before it is laid. The scenery stays. Whatever is not a statue is left out.
- The sea is blue paper, four rows under the top of the counterweight, over all there is.
  With the morning it is the only time the paper is not black.
- The tune rise begins as she leaves the bottom. A room takes a bar and a half, so its voices
  come in about one a zone, and it has all of them when she steps off, in 25 seconds.
- From WEIGHT HOUSE she walks. In THE LANTERN she may put out her lamp wherever she stands.
- Four of the five keepers are seen on the way up, yellow if she lit them.
- rise is a mark, so a code brings it back.

FEASTS

- Something found stops the world for 264 frames: party, in events.asm, run by think while
  fest is not 0. Half a second of silence and black, but for her and what rises out of her
  hands; at the great chord a ring, and its name in letters of two by two cells; then its
  key, drawn as a key, goes down while she shows what it does, twice; and a ring gives the
  room its light back. gifts in events.asm has a line for each: kind, key, column, gesture,
  name. A vial has no key, and is shorter.
- The screen alone is black: BG, BUF and ABASE keep the room, and hidden puts out what a
  sprite uncovers. Who else is in the room has no ink meanwhile.
- A lamp to come back to speaks the same language in 100 frames: its flame grows in three
  pictures, LIGHT KEPT, and her life fills a flame at a time. Once a visit, and only if
  there is something to fill or to keep.
- The morning tells the night and its medal: gold under 10 minutes, silver under 20,
  bronze under 30. The clock is not in a code, so who came by one has no time and no medal.

KEEPERS

- A keeper, letter g, is lit by her touch: mark k and its room. It is yellow from then on.
  The one at THE CLIFF comes with SNUFF. They are marks, so a code brings them back.

THE WAY OUT

After the first meeting: THE LENS, WICKWORKS, THE ROPE, COUNTERWEIGHT, and a jump
into the dark. events.asm does it while flee is not 0; flight and falls in world.py say where.

- The clock is twelve lamps along the top of the room. They go short, short, long: at
  bars 1, 2 and 4 of each tune, escape1 to escape4, so each plays once, whole. 16 bars,
  31 seconds. The plan said 36, three a lamp; this way the lamps keep the music.
- Each lamp has its note, A F D, an octave lower every three. The next one gutters.
- The first person to play it stood still in THE LENS and died: nothing said run. So the
  last row says VESPER COLLAPSES for three beats, then RUN WEST or RUN DOWN and the
  beats left, about a second each, yellow and with a tick under eleven. TURN BACK in any
  other room. While flee is 1
  the row is for this alone. Three signs before the way out light one after the other.
- Each room goes its own way, and the night of before is gone: the lens breaks bit by
  bit, WICKWORKS burns from the ground up, the rope parts in the middle, the
  counterweight goes from the top down. Then the rock loses its colour in the same
  order. The top of the floor and the ledges keep theirs: she must see where she runs.
- Blasts: a ring of light, the border and the ground with it, sooner and sooner. They
  hurt nobody. Red is still what hurts: the stones.
- Who stays eight beats in a room is looked for: a stone over her head every two beats.
  It breaks on whatever it meets, so it never shuts a way. Under a ledge, or where the
  ceiling is open, she is safe from it, not from the clock.
- The last lamp: all is white and cools, once, with no flicker for the sake of who must
  not see one; then OUT OF TIME in the middle while the dark closes. flee is 16 then.
  She tries again from THE LENS with twelve lamps. No lamp of Vesper answers on the way,
  so there is no other place.
- In the pause the clock waits, but for a bar.
- It ends in the room under COUNTERWEIGHT, with the mark fled. The music is cut in the
  middle of the fall, there is wind, and the zone's tune comes when her feet touch.
- falls: a line a thing. 1 is a heap that lies there when she comes. The others warn in
  red, then fall, faster and faster. She sets them off by where she is: left of a
  column, right of one, or by standing on the ledge itself.
- The wheel of WICKWORKS is gone once she is: behind the heap nobody could pass it.
- A stone takes one life and breaks. It breaks on ledges too: rock one cell thick in
  the air is missed by her steps. No heap in THE LENS: she may stand anywhere there.
- Heaps need rock in rows 1 and 19 of their columns: that is what they are made of.
- Whatever has fallen, there is a way on from every place. make flee proves it.
- One stone moves a frame, for four cells cost a fifth of it.
- A robot that knows the way takes 8 seconds, and 11 stopping to look. If it is too easy,
  let the lamps go every half bar.
- make flee builds build/flee/spectroid.tap, which begins as she goes.
- The great lamp of THE LANTERN has no lens now. The first time she comes back it burns,
  goes out, says short, short, long once more with the notes A F D, and is out for good,
  with the mark dim. flee is 2 meanwhile. Who leaves before the end sees it again. No text.

THE LAMP

All weapons are one lamp, and none runs out. light.asm holds them, in
bank 4; light goes there and back, whatever bank is in. It must not draw.

- FLAME, SPACE: straight, eight ways, three in the air. Lights lamps.
- EMBER, G: gathers for 20 frames, held or not, and flies when let go: a touch is enough. It
  is thrown in an arc, slides down walls and lies burning for 96 frames until someone steps
  on it. One at a time, and it takes the place of a flame. She may walk, jump and shoot
  flames while it gathers. Breaks crusts. Lights cords, as a flame does.
- GLEAM, A and M: whoever she goes through is dazed for a second.
- SNUFF, F: her light goes out. Nothing aims at her, and she cannot shoot. F or
  SPACE light it again, and SPACE shoots in the same frame. A lamp that rested
  for a second flares and dazes who is near.
- The dazed stand still, dim, take twice the harm, and always leave a flame when they
  fall. Others leave one by chance: as many times in eight as the lives she lacks, never
  when she lacks none. It sinks to the floor, burns for six seconds and mends one life.
- SAIL is no weapon. No weapon moves her, so none can open a way by accident.
- weak in foes.asm: a byte for each kind of foe, from 6. High half what an
  ember takes, low half a flame, 0 lets shots through. Salt is weak to embers.
  From a boss an ember takes three and a flame one, and no glare dazes it.
- daze: a byte a foe, foe0 last. dark: not 0 while the lamp is out.
- Shots: 1 flame, 2 ember in the air, 3 lying, 4 gathering, 5 on a wick, 9
  a blast.
- Cord: cells of ~ in a line, never on the edge of the room. The fire goes a
  cell every three frames up to the y at its end, which sets its mark. That y is no lamp
  but one more cell of cord, save in a room of whole: knot in world.py. opens names ~ too,
  so the rest burns from the top down and is not there the next time.
  Lit halfway, it burns one way and then the other. Creatures do not cross it.
- SNUFF is powers bit 3. Its item is u in world.py, kind 59 in memory, an eye that
  closed. Taking it sets the mark snuff, which wakes the statue at the cliff.
- A flame leaves as a glare for two frames and flies as a dart that lies the way it goes,
  dart0 and dart1, 6 by 2, white and yellow in turn. It ends as a star, hit0 and hit1; an ember, and
  who falls, as a star, a crown, the crown torn, and motes, boom0 to boom3. These stand on
  whole columns, one shift each: 1536 bytes less, and up to four dots off, which nobody
  sees. All fire that is an ember's flickers between two pictures: in the lamp when ready,
  in the air, lying, on a wick. orb0 is for what foes throw, never hers.
- The eight pictures of the rocket are gone, 1152 bytes.

THE FIRST

The oldest light, small, in the black of NADIR. Letter I, code in first.asm with the other
bosses; first.py draws it. It was a face as large as the room, and nobody saw a creature in it.

- A mask with two slits, a crown of rays, two long arms, a gown of smoke and no feet. Each state
  has a pose: stone, in the air, a hand at the crown, throwing, spent, struck, all open, with a
  lance. What stands still is drawn on whole columns, 168 bytes each; what moves has four shifts.
- It is stone until she is near. Then the crown lights, a ray at a time, and it opens its eyes.
- Its weapon is its life: it takes a ray from the crown and throws it. Dots show the whole way
  26 frames before, from where it is, through where she was, to what the ray will meet.
- Seven dead lanterns in the room: those it drank. A ray that meets one stays there and lights
  it, and the First has one less. That is all the count there is, on its head and in the room.
  A ray that meets rock goes back.
- It throws at where it last saw her lamp. With the lamp out it does not throw at all.
- Flames stop it once in 90 frames and take nothing.
- With four rays it opens all it has, flies lower and throws twice. With one it cannot fly: it
  falls, and runs at her lamp with the last ray before it.
- Her lamp out, it lifts that ray to look for her, gold and white. Lit again, it is dazzled
  for 25 frames. A flame then is the end: the ray goes up to the lantern over the middle.
- It is stone again, and the seven burn. Come back and they still do, so the thing I has no when.
- The dots are turned on and off in the room, so they never spoil what they cross. first.py
  keeps the crown apart, for it is four pictures instead of thirty.
- The crown and the body are two sprites that touch, and would never be still: first.alone
  looks at both as one. Late frames in the fight: 11 of 1581, but
  one in two for who shoots without rest.
- To shoot all the time made one frame in five late: it flies, and with three shots all is drawn
  every frame. Small pictures and the crown now end where the last dot does, and a narrow shot
  that has gone by no longer makes her be drawn again: see alone. One in eight is left. What costs
  now is the body, 28 rows, a third more when it looks left, for it is a mirror.
- She needs SNUFF. make nadir builds build/nadir/spectroid.tap, that room alone.

SECRETS

- False rock: % in world.py, a door of two by five cells from row 13. It looks like rock
  and is rock until the mark fled, so nothing of it can be met on the way to Falena or
  out of Pendulum. Then it is air. & is the same with glass behind: only GLEAM passes.
- One thing gives it away. The light of the signal never touches rock; every fourth bar
  it goes down these ten cells, in white. No text, no crack, nothing on the map.
- In memory both are cell 13, and kind 56, after the mark, says what they turn into,
  0 or 4. x is 1 west or 31 east. One a room.
- A secret may save a walk, never open what a power has not opened, and never be needed.
  make check proves the first two for every set of powers.
- THE RIBS and MANY EYES share a wall, false on both sides with glass in it. Who has GLEAM
  and the hot air of THE PRESS goes from GLASSWORKS to THE NEST by four doors, not ten:
  Pendulum, HOURGLASS and PITCH DARK are left out. It is the fast way, and it may be missed.
- THE SUNDIAL, the 35th room, lies between TWO HANDS and COUNTERWEIGHT, behind false rock
  on both sides. A sundial where there was never a sun: nothing to take, nothing that
  bites, nothing to need it for. It also saves two rooms on the way up with the sail.
  On the map it is a window with no thread.
- How long the night has been is counted from the first frame to the last light, falls and
  loading of rooms included, the pause not. THE SUNDIAL tells it, once a second, and so
  does the morning. A code does not keep it, for it has no letter to spare: who comes by
  one is told no hour, sooner than a false one. jiffy and digits, and hour in words.asm.
- make race walks the hidden ways and the open ones with a robot: from the gleam to the
  snuff 8 seconds and not 18, from the sail to THE ROPE 4 and not 7.

THE WALL BEHIND

It is black. It had a picture a room, then an outline a room, and each time they were asked to
go: a shape that only hangs there takes the eye and says nothing.

- Four rooms have something, for there it takes part: the lamp of THE LANTERN, that lights and
  goes out, the lens in THE LENS, that is Falena's clock, and the bosses of THE BELL and NADIR.
  behind in world.py, scenes.py. And THE FURNACE has the pipe that takes its fire to the hot
  air: paint.py, and whole in world.py.
- The drawings in chalk, that only the dark showed, went too, with the two empty places of
  WEIGHT LANDING. No room needs them: the pages tell the story.
- So the light of the signal falls where there is false rock, hot air aside, and in THE LANTERN.
- In the escape there is no scenery to go first: the rock loses its colour from the start, and
  in THE LENS once the glass has broken.
- Kind 57 turns the cells of colour x into colour y: glows in world.py. It puts out the great lamp.
- It gave back 6 KB.

THE STORY IN WORDS

The first person who finished the game did not know what it was about. What the walls
showed was not enough, so it is told. Eight pages felt like loose
bits of text, and the first of them is now a scene that moves.

- The beginning, prologue.asm: 2304 frames, 46 seconds, that no key cuts short, for he
  wants it read. Vesper under the ground, whose lamp says the signal and goes out; three
  keepers that turn to salt; the dark, and a light in it; she walks to where the ground
  ends, and the name of the game. times says what comes at which frame, counted from the
  tune, T_OPENING: a late frame moves nothing.
- It costs no picture: the tower is that of the title. The sprites are the game's, with BG
  and BUF to themselves. A new night has it each time; a code goes straight in, and so does
  the escape alone. The night does not count it.
- pages in world.py: one the first time she comes to a room, and one after the last light.
  THE NEST, the Sleeper and the oil. THE BOTTOM, what Falena did with the light, and the
  First. THE HEART, what the signal asks. The end, what putting it out did.
- Black screen, cyan letters, one every five frames, each with a key heard but for the
  spaces, a second at the end of a line, and a tune under them, T_STORY. They cannot be
  hurried either; at the end a push goes on. Left and right do not count, for she holds
  them as she comes in.
- No mark is spent: a room that was seen is a mark already. The text is one packed
  piece, read from BUF: leaf in room.asm. The tests skip the beginning, and make the
  pages fast, by writing over newgame.story, leaf.letter and leaf.pause.
- A page says what happened and why. No room says what to do: a game should be understood
  by playing it. The keys are in the map and with what she finds, and the lift shows its
  own. Two lines are left: the way out after Falena, and ONLY YOURS BURNS in THE LANTERN,
  for there is nothing to see there that says it.

STONE

A room keeps only what is on its wall. The machine lays the stone on entry, from the
cells, in 4 to 6 frames of the 16 to 20 a room takes. make test checks every room
against rock.py, pixel by pixel.

- Six stones: watch, pendulum, salt, press, pitch, nadir. The rooms of now use three
  and keep their old colours.
- Depth is read from the room's colours, so it costs nothing to find.
- Pixels, colours and cells of the 16 rooms went from about 41 KB to 20.

MUSIC

Three voices: A bass and kick, B drums and arpeggios, C the melody. Effects borrow
only B, so a shot never cuts the melody or the bass.

What hurts, hers or theirs, was lost under the bass. So a hit, a break, a wound and all
that is heavier are bright, begin with a crack, and the bass and the melody bow while they
last: BOW in sound.asm. They bow too under a note that is sung, as the Choir's. A flame on rock, the ember that is ready, that bursts, the lamp put
out and lit, the sail, a flame won back and the last one lost have sounds of their own.

- Dark, with weight below: the bass is the envelope used as a wave. The kick is on
  the same voice and holds a floor under it.
- The question is E B C in A minor, on steps 0, 3 and 6. The answer is E B C# A, and
  only rise and the last light have it. Alva's theme is A E D F E in the same rhythm, and its
  last note hangs.
- No zone has a major chord, nor the opening, the story or what is found: it sounded merry.
  Roots go by half steps, by the tritone, and to the minor on the sixth. Notes are low,
  long and few, and the melody seldom climbs above E5.
- The tune of a zone follows the danger, with no new data: voices are silenced. She comes in
  to the bass alone. Something awake that bites brings the drums and the melody; when it
  sleeps or dies the drums go. Once the boss of the zone is done the melody does not come
  back: reigns in world.py. layer says it, score in signal.asm decides, and sound.asm
  changes on the half bar. What is started with play is always whole.
- A boss has one warning, the same before every attack: sfxwarn1 the Choir, a breath drawn;
  sfxwarn2 the First, three steps of iron and one more; sfxwarn3 Falena, a shiver of wings.
  sfxdots and sfxstruck are the First's ray, sfxright an answer in THE HEART.
- A room with a lamp to come back to has only the wind. They are also the ones before a boss.
- Heard, not explained: one foot in two, on stone or, in THE PRESS, on iron, under all
  else; a statue that turns; a door as what it is made of, salt, silk or iron; and three
  knocks, short, short, long, the first time in THE STAIR, SALT CHIMNEY and THE BOTTOM,
  with nobody there: haunted in world.py.
- watch: a pulse in the dark that gathers a beat, and is alone again.
- salt: Alva's theme upside down, in bells. Half the beats, each harder.
- press: hammers, the second of the scale flat. At the end a heart under the iron.
- first: the bass walks Alva's theme. Every eighth bar all stops but the signal.
- pendulum: a clock, ticks in fours and wheels in threes, that meet every third bar.
  At the end the weight stops, and starts again.
- falena: Alva's theme backwards. Bar 0 is the lens, bar 1 she comes, then eight bars
  go round; the blow is on step 10. Start it with play, and change nothing during it.
- escape1 to escape4: her notes, running. One layer more for every three lamps gone.
- choir: only what lies under the singer. Voice B is theirs, so it is left empty, and
  they sing E B C over every root. Start it with play, and change nothing during it.
- pitch: no music, the heart of the Sleeper. sleeper: Alva's theme over that heart,
  for when the lamp is out.
- rise: a voice more for each zone passed. It is answered at the top, and stops.
- wind: wind and water only. The Watch has nothing else until its lamp is lit.
- story: for the pages. Four bars alone, then eight that go round. The letters, sfxkey,
  take voice B, so only an accompaniment is there.
- opening: once, 2304 frames. Its parts begin on 0, 768, 1152 and 1536. Her lantern is lit
  on 1248, the name of the game comes on 1920.
- hush, ask1 to ask3, say1 to say3, wrong, right: THE HEART, where nothing else is heard.
  The light asks E B C in glass, her lantern says them an octave lower. Each is held until
  the next is played. right goes on to C# A, wrong is no note. The lamp makes no sound of
  its own there.
- sea: swell and ebb over a slow bass, for the rooms that are full.
- found: the question, answered on frame 48 with a blow, for an item, a lamp lit and the
  end. 240 frames.

FAULTS

- make fuzz holds random keys, and a stick, in every room from every door for a minute,
  and says what must never be: a trace of a sprite, a screen that is not the room, her
  inside rock, a stack that moved, a game that hangs. Each fault has a seed: play(seed)
  in fuzz.py brings it back. Those already found are in faults in walk.py.
- A small picture cannot go in the last column: its second byte falls eight lines up.
- Who comes up from the room below starts with her head in the row of a hatch, so
  leave opens it, not the jump.
- On bent knees the picture has a new number every frame, for she may move and bend
  no further. renew keeps the others.

BALANCE

make people plays seven stretches with three kinds of player, new, fair and good: watch,
to the end of Falena; flee, the way out after her, begun with three lives; salt, to the
end of the Choir; press, to the gleam; pitch, to the snuff; moth, back to Falena and
through; nadir, to the end of the First. They see the foes 20, 14 or 9 frames late, slip
in 22, 10 or 3 choices of a hundred, and a fall makes them a little quicker. They know the
way, so only danger is measured, not getting lost. The numbers are for comparing two
versions, no more. A fourth kind, best, is asked for by name: a machine that sees all at
once and never slips. What hurts it nobody can avoid, and nothing does in PITCH and NADIR.

- The first people to play it, on the real machine, had far more life
  than danger. So a vial gives one life, not two: 5 to 10. An old code keeps what it had.
- The world wakes behind her. Where rooms were empty something lives now, and more comes
  once a thing is done: when in world.py. The way back from Falena is not the way in.
- Once the bell has rung everything is wilder. A wound is one flame, always: what costs two
  without a word is not fair. It is the same for all, so nothing needs more health to be a danger.
- What was wanted before that: nobody falls in a room without a boss. A boss beats a new player once
  or twice. A fair one gets through with half a life, a good one nearly whole.
  Now a new player may fall once in PRESS, PITCH or NADIR, a fair one seldom, a good one never.
- What came out, four to eight games each, with no vial taken. Lives lost on the way, lives
  lost to the boss, falls. The first line is from before, for little changed there:
    watch   new 4.2 11.5 1.6   fair 1.3 2.0 0   good 0.2 0.6 0
    salt    new 0.5  6.5 0.8   fair 0   1.2 0   good 0   1.2 0
    press   new 9.0      1.2   fair 4       0   good 2       0
    pitch   new 4.2      0.2   fair 4       0   good 1.5     0
    moth    new 4.3  5.8 1.2   fair 1.5 3.0 0.5 good 0   0   0
    nadir   new 2.4 10.2 1.5   fair 1   1.8 0   good 0   0   0
    vials   new 10       0.5   fair 8       0.2 good 3       0
  vials is the way round THE SKULL, THE RIBS and OIL CISTERN: what is not needed costs most.
- The flea stands in the open, with a way past it. Beside a block, or under the hole one
  leaves by, it caught even the machine that sees all.
- The echo is in THE NEST only once SNUFF is taken: who has just learned to put the lamp
  out has a reason to.
- The way out: new 14 seconds at most, fair 14, good 9, of 31. Nobody fails. They know
  the way and do not stop to wonder, so people will be slower. If they too have time to
  spare, nine lamps, 23 seconds, is the next thing to try.
- Two stones, in THE ROPE and over the hole of COUNTERWEIGHT, warned for just as long as
  the best runner took to be under them. Now they fall behind her. A stone may catch who
  hesitates, never who does it right.
- Salt is a rest between two fights, and is left so. In THE FURNACE oil falls beside the
  wick: close to it one is safe, a step away one is not.
- A lamp stands before each great danger, on the way and not in a corner. Those of WEIGHT
  LANDING, WICKWORKS and THE FALL were passed without a touch, and a fall then cost
  several rooms.
- One or two hurts are the price of a new creature. None waits where one lands without
  having seen it.
- The blind moth of MANY EYES hangs over the door of THE NEST. On the floor below the hole
  even a good player fell on it, and a fair one lost four lives on the way back. Up there
  one passes before it comes down, or hears it come.
- The eyes come straight and are shut with one shot by who waits until they are level. Who
  runs at them meets them.
- Vials help and are not needed. With 5, 9 and 15 lives a new player falls 1.3, 0.5 and 0.2
  times with the First.
- The orb of the First takes 19 frames from the eye to who stands under it, and is what
  hits a new player most. It leaves at beat 60 of every bar, so one learns to shoot and
  step away. If people do not, slow the orb before anything else.
- The first statue wakes 96 pixels away and bites 40 frames later, just as one who runs
  gets to it. That is on purpose: a lamp is in the next room.
- Her sides are felt at five heights, six lines apart: rock may be a cell thick, and at
  three heights a lip of it slipped between them. Plan.step and Room.dash say the same.
- Nothing thrown may leave by the top: y wraps to 248, and a picture drawn there falls on
  the interrupt table and the stack.
- Lighting or putting out the lamp in a room with shade takes two frames, not
  three. It is still seen as one change.
- Known and left: when a spider climbs behind her, a dot of its thread may stay on the
  screen until she moves.

KNOWN

- One frame in a hundred and forty is late, from start to end. In NADIR and THE LENS more are,
  when she shoots without rest: one in five, and one in forty. See make prof.
- Difficulty is measured with made-up players. One person has finished 1.0.0 and 1.1.0,
  in 16 minutes. See BALANCE.
- No room gives the wings any more. Their code, twings and the first of skills may go.
- Music is checked note by note against the machine, not by ear: frames in music.py
  does the sums of sound.asm.
- The banks have about 4 KB left, the fixed code 880 bytes. See make mem.
- make people does not get out of THE NEST nor through SALT and PRESS: its player does not know
  the new rooms. walk.py and way.py do. So the table in BALANCE is older than the bosses of 1.3.0.
- In THE HEART one cell may keep the wrong colour for a second.

NEXT

- People to play 1.3.0: its bosses and its rooms have been played by robots only.
- To hear the music on the machine, and to try a +2A and a +3.
