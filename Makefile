# make          spectroid.tap
# make assets   draws, composes and packs what the tape is made of
# make test     plays the whole game on a simulated 128K. README.md has the rest
#
# Everything made is in build. A few rooms alone are a game too: test/alone has
# them, GAME is its name, and build/GAME is where it is made.
# A is for whoever takes words: make look A=9, make bell A=film

export PYTHONPATH = $(CURDIR)/assets/rooms:$(CURDIR)/assets/art:$(CURDIR)/assets/music:$(CURDIR)/tools:$(CURDIR)/test:$(CURDIR)/test/alone
export PYTHONDONTWRITEBYTECODE = 1
PY  = python3
ASM = sjasmplus --nologo --msg=war --sym=spectroid.sym -i. -i../../src $(DEF) ../../src/spectroid.asm
SRC = $(wildcard src/*.asm)
ART = $(wildcard assets/rooms/* assets/art/*.py)
PACKED = $(wildcard assets/packed/*)
B   = build/spectroid

spectroid.tap: $B/spectroid.tap
	cp $< $@

$B/spectroid.tap: $(SRC) $(PACKED)
	mkdir -p $B
	cp assets/packed/* $B
	cd $B && $(ASM)

assets: $B/packed

$B/packed: $B/rooms.npz tools/pack.py $(wildcard assets/music/*.py)
	$(PY) tools/pack.py
	mkdir -p assets/packed
	cp $B/*.bin $B/*.inc $B/title.scr assets/packed
	touch $@

$B/rooms.npz: $(ART)
	mkdir -p $B
	$(PY) assets/art/paint.py

# What tests and tools look at: the assets as they are now, and the tape made of them
ready: $B/packed
	@$(MAKE) --no-print-directory spectroid.tap

# A few rooms alone
build/%/spectroid.tap: test/alone/%.py test/alone/mk.py $(SRC) $B/packed
	mkdir -p build/$*
	cp $B/rooms.npz build/$*
	GAME=$* $(PY) assets/art/paint.py
	GAME=$* $(PY) tools/pack.py
	cd build/$* && $(ASM)

build/lab/spectroid.tap build/bell/spectroid.tap build/nadir/spectroid.tap: DEF = -DLAB
build/moth/spectroid.tap: DEF = -DLAB -DSECOND

# The way out after Falena, alone: the whole game, begun there
build/flee/spectroid.tap: DEF = -DFLEE
build/flee/spectroid.tap: $(SRC) $(PACKED)
	mkdir -p build/flee
	cp assets/packed/* build/flee
	cd build/flee && $(ASM)

lab: build/lab/spectroid.tap

# These are played as well
lens:  build/lens/spectroid.tap
	$(PY) test/falena.py $A
moth:  build/moth/spectroid.tap
	$(PY) test/falena2.py $A
bell:  build/bell/spectroid.tap
	$(PY) test/choir.py $A
nadir: build/nadir/spectroid.tap
	$(PY) test/thefirst.py $A
flee:  build/flee/spectroid.tap ready
	$(PY) test/wayout.py $A

test: ready
	$(PY) test/graph.py
	$(PY) test/walk.py

check: ready
	$(PY) test/check.py
	$(PY) test/way.py

fuzz people race: ready
	$(PY) test/$@.py $A

mem look prof film: ready
	$(PY) tools/$@.py $A

# The tunes named in A, or all of them, as build/NAME.wav
hear:
	mkdir -p build
	$(PY) assets/music/music.py $A

clean:
	rm -rf build

.PHONY: assets ready lab lens moth bell nadir flee test check fuzz people race mem look prof film hear clean
