spectroid.tap: spectroid.asm swift.asm sound.asm far.asm moves.asm foes.asm light.asm choir.asm first.asm events.asm dzx0.asm data.inc rooms.inc map.inc events.inc
	sjasmplus --nologo --msg=war --sym=spectroid.sym spectroid.asm

rooms.npz: world.py scenes.py skies.py first.py rock.py paint.py
	python3 paint.py

data.inc: data.py rooms.npz actors.py first.py music.py world.py
	python3 data.py

rooms.inc map.inc events.inc: data.inc

test: spectroid.tap
	python3 graph.py
	python3 walk.py

prof: spectroid.tap
	python3 prof.py

check: spectroid.tap
	python3 check.py
	python3 way.py

# A minute of random keys in every room
fuzz: spectroid.tap
	python3 fuzz.py

# People who see late and slip, and what the way costs them
people: spectroid.tap
	python3 people.py

# What the hidden ways save
race: spectroid.tap
	python3 race.py

mem: spectroid.tap
	@python3 mem.py

look: spectroid.tap
	python3 look.py

film: spectroid.tap
	python3 film.py

# A room to try the hero in, with every power: lab.tap
lab: spectroid.tap lab.py
	mkdir -p lab.d
	cp *.py *.asm rooms.npz lab.d
	cat lab.py >>lab.d/world.py
	cd lab.d && python3 paint.py 0 -1 && python3 data.py && \
	sjasmplus --nologo --msg=war -DLAB --sym=spectroid.sym spectroid.asm
	cp lab.d/spectroid.tap lab.tap

# The first meeting with Falena, alone: lens.tap
lens: lens.tap
	python3 falena.py

lens.tap: spectroid.tap lens.py
	mkdir -p lens.d
	cp *.py *.asm rooms.npz lens.d
	cat lens.py >>lens.d/world.py
	cd lens.d && python3 paint.py 0 1 && python3 data.py && \
	sjasmplus --nologo --msg=war --sym=spectroid.sym spectroid.asm
	cp lens.d/spectroid.tap lens.tap

# And the second, with what one has by then: moth.tap
moth: moth.tap
	python3 falena2.py

moth.tap: spectroid.tap moth.py
	mkdir -p moth.d
	cp *.py *.asm rooms.npz moth.d
	cat moth.py >>moth.d/world.py
	cd moth.d && python3 paint.py 0 1 && python3 data.py && \
	sjasmplus --nologo --msg=war -DLAB -DSECOND --sym=spectroid.sym spectroid.asm
	cp moth.d/spectroid.tap moth.tap

# The Choir, alone: bell.tap
bell: bell.tap
	python3 choir.py

bell.tap: spectroid.tap bell.py
	mkdir -p bell.d
	cp *.py *.asm rooms.npz bell.d
	cat bell.py >>bell.d/world.py
	cd bell.d && python3 paint.py 0 1 2 && python3 data.py && \
	sjasmplus --nologo --msg=war -DLAB --sym=spectroid.sym spectroid.asm
	cp bell.d/spectroid.tap bell.tap

# The First, alone: nadir.tap
nadir: nadir.tap
	python3 thefirst.py

nadir.tap: spectroid.tap nadir.py
	mkdir -p nadir.d
	cp *.py *.asm rooms.npz nadir.d
	cat nadir.py >>nadir.d/world.py
	cd nadir.d && python3 paint.py 0 1 2 && python3 data.py && \
	sjasmplus --nologo --msg=war -DLAB --sym=spectroid.sym spectroid.asm
	cp nadir.d/spectroid.tap nadir.tap

# The way out after Falena, alone: flee.tap, and what may happen on it
flee: spectroid.tap
	python3 flee.py
	mkdir -p flee.d
	cp *.asm *.inc *.bin title.scr flee.d
	cd flee.d && sjasmplus --nologo --msg=war -DFLEE spectroid.asm
	cp flee.d/spectroid.tap flee.tap

clean:
	rm -rf lab.d lens.d moth.d bell.d nadir.d flee.d
	rm -f *.bin *.scr *.inc *.sym *.z80 *.wav *.png *.gif *.mp4 rooms.npz lab.tap lens.tap moth.tap bell.tap nadir.tap flee.tap spectroid.tap

.PHONY: test race fuzz prof film lab lens moth bell nadir flee clean check mem look people
