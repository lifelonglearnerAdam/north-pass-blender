BLENDER ?= blender
PYTHON ?= python3
BG = $(BLENDER) -b --factory-startup -Y --offline-mode --python-exit-code 1
SHOT = shot/NorthPass.blend

.PHONY: help bridge hauler-inputs hauler ore-study inputs verify-inputs scene check stills preview board test
help:
	@printf '%s\n' 'make bridge   Build and render the standalone transfer bridge; no downloads.' 'make hauler-inputs; make hauler; make ore-study   Review two controlled cargo renders.' 'make inputs   Download checked external inputs and prepare the pinned plant geometry.' 'make scene    Build eight assets, bake the wind and assemble the 120-frame scene.' 'make check    Check the saved libraries and image/volume paths offline.' 'make stills   Render frames 1, 60 and 120.' 'make preview  Render the five-second H.264 movie.' 'make board    Prepare the asset contact sheet for the optional Blender review window.'
bridge:
	$(BG) --python src/build_assets.py -- TransferBridge
hauler-inputs:
	$(PYTHON) src/fetch_sources.py --group hauler
hauler:
	$(PYTHON) src/fetch_sources.py --group hauler --verify
	$(BG) --python src/build_assets.py -- Hauler
ore-study:
	$(BG) assets/Hauler.blend --python src/ore_study.py
inputs:
	$(PYTHON) src/fetch_sources.py
	$(PYTHON) tools/prepare_engine.py
verify-inputs:
	$(PYTHON) src/fetch_sources.py --verify
	$(PYTHON) tools/prepare_engine.py --verify
scene: verify-inputs
	$(PYTHON) src/prepare_dem.py
	$(BG) --python src/bake_fx.py
	$(BG) --python src/build_assets.py
	$(BG) --python src/assemble.py
	$(MAKE) check
check:
	$(BG) $(SHOT) --python src/check_links.py
stills:
	$(BG) $(SHOT) --python src/render.py -- stills
preview:
	$(BG) $(SHOT) --python src/render.py -- preview
board:
	$(PYTHON) src/progress_board.py assets
test:
	$(PYTHON) -m unittest discover -s tests -p 'test_*.py'
