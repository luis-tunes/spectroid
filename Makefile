spectroid.tap: spectroid.asm dzx0.asm data.inc rooms.inc sfx.inc
	sjasmplus --nologo --msg=war --sym=spectroid.sym spectroid.asm

rooms.npz: world.py scenes.py skies.py paint.py
	python3 paint.py

data.inc: data.py rooms.npz actors.py music.py world.py
	python3 data.py

rooms.inc: data.inc

sfx.inc: music.py
	python3 music.py

test: spectroid.tap
	python3 graph.py
	python3 walk.py

prof: spectroid.tap
	python3 prof.py

stone: rooms.npz
	python3 rocktest.py

check: spectroid.tap
	python3 check.py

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
	cd lab.d && python3 paint.py 0 && python3 data.py && python3 music.py && \
	sjasmplus --nologo --msg=war -DLAB --sym=spectroid.sym spectroid.asm
	cp lab.d/spectroid.tap lab.tap

clean:
	rm -rf lab.d
	rm -f *.bin *.scr *.inc *.sym *.z80 *.wav *.png *.gif *.mp4 rooms.npz lab.tap spectroid.tap

.PHONY: test prof stone film lab clean check mem look
