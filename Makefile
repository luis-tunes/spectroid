# make          spectroid.tap
# make assets   draws, composes and packs what the tape is made of
# make test     plays the whole game on a simulated 128K. README.md has the rest
#
# Everything made is in build. A few rooms alone are a game too: test/alone has
# them, GAME is its name, and build/GAME is where it is made.
# A is for whoever takes words: make look A=9, make choir A=film

export PYTHONPATH = $(CURDIR)/assets/rooms:$(CURDIR)/assets/art:$(CURDIR)/assets/music:$(CURDIR)/tools:$(CURDIR)/test:$(CURDIR)/test/alone
export PYTHONDONTWRITEBYTECODE = 1
PY  = python3
ASM = sjasmplus --nologo --msg=war --sym=spectroid.sym -i. -i../../src $(DEF) ../../src/spectroid.asm
SRC = $(wildcard src/*.asm)
ART = $(wildcard assets/rooms/* assets/art/*.py)
B   = build/spectroid

spectroid.tap: $B/spectroid.tap
	cp $< $@

$B/spectroid.tap: $(SRC) $B/data.inc
	cd $B && $(ASM)

$B/data.inc: tools/pack.py $B/rooms.npz assets/music/music.py
	$(PY) tools/pack.py

$B/rooms.npz: $(ART)
	mkdir -p $B
	$(PY) assets/art/paint.py

# A few rooms alone
build/%/spectroid.tap: test/alone/%.py test/alone/mk.py $(SRC) $B/data.inc
	mkdir -p build/$*
	cp $B/rooms.npz build/$*
	GAME=$* $(PY) assets/art/paint.py
	GAME=$* $(PY) tools/pack.py
	cd build/$* && $(ASM)

build/lab/spectroid.tap build/bell/spectroid.tap build/nadir/spectroid.tap: DEF = -DLAB
build/moth/spectroid.tap: DEF = -DLAB -DSECOND

# The way out after Falena, alone: the whole game, begun there
build/flee/spectroid.tap: DEF = -DFLEE
build/flee/spectroid.tap: $B/spectroid.tap
	mkdir -p build/flee
	cp $B/*.inc $B/*.bin $B/title.scr build/flee
	cd build/flee && $(ASM)

lab lens moth bell nadir flee: %: build/%/spectroid.tap

test: $B/spectroid.tap
	$(PY) test/graph.py
	$(PY) test/walk.py

check: $B/spectroid.tap
	$(PY) test/check.py
	$(PY) test/way.py

fuzz people race: $B/spectroid.tap
	$(PY) test/$@.py $A

falena:   build/lens/spectroid.tap
falena2:  build/moth/spectroid.tap
choir:    build/bell/spectroid.tap
thefirst: build/nadir/spectroid.tap
wayout:   $B/spectroid.tap
falena falena2 choir thefirst wayout:
	$(PY) test/$@.py $A

mem look prof film: $B/spectroid.tap
	$(PY) tools/$@.py $A

# The tunes named in A, or all of them, as build/NAME.wav
hear:
	mkdir -p build
	$(PY) assets/music/music.py $A

clean:
	rm -rf build

.PHONY: lab lens moth bell nadir flee test check fuzz people race falena falena2 choir thefirst wayout mem look prof film hear clean
