spectroid.tap: spectroid.asm dzx0.asm data.inc sfx.inc
	sjasmplus --nologo --msg=war --sym=spectroid.sym spectroid.asm

rooms.npz: world.py scenes.py skies.py paint.py
	python3 paint.py

data.inc: data.py rooms.npz actors.py music.py world.py
	python3 data.py

sfx.inc: music.py
	python3 music.py

test: spectroid.tap
	python3 graph.py
	python3 walk.py

prof: spectroid.tap
	python3 prof.py

stone: rooms.npz
	python3 rocktest.py

film: spectroid.tap
	python3 film.py

clean:
	rm -f *.bin *.scr *.inc *.sym *.z80 *.wav *.png *.mp4 rooms.npz spectroid.tap

.PHONY: test prof stone film clean
