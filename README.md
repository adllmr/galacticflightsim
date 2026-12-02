# Galactic Flight Simulator

Fly a spaceship through a realistic Milky Way: its stars, open and globular clusters, dwarf galaxies, stellar streams, nebulae, black holes (Sgr A\* and the dormant black holes found by Gaia) and the planets, all moving under the Galaxy's gravity. Plan journeys between them, from low Earth orbit to the Galactic centre, and watch your orbit in energy and angular momentum as a dynamicist would.

**Play it:** https://galacticflightsim.com (a PC with a keyboard and mouse or trackpad; any modern browser).

The whole game is one page, [`docs/index.html`](docs/index.html) (in `docs/`, which GitHub Pages serves). Its help (in the menu, or the **I** key) explains the controls, the physics and where everything comes from.

## Running it locally

```bash
npm run serve        # http://localhost:8080
# or: cd docs && python3 -m http.server 8080
```

## Tests and build scripts

`scripts/` holds the browser tests (Playwright, headless Chromium) and the scripts that built the game's data from the catalogues. With a server on port 8765 (`cd docs && python3 -m http.server 8765`):

```bash
pip install playwright && python3 -m playwright install chromium
python3 scripts/run_tests.py            # the quick set
python3 scripts/run_tests.py smoke_test # one test
```

`DEVLOG.md` is the full development log, version by version.

## Licence

The code is released under the [MIT licence](LICENSE).

The game also contains data, catalogues and images by others, each under its own licence and credited in the game's help (**Credits and licences**). Some of them are for **non-commercial use only**, notably Gaia's data (ESA/Gaia/DPAC, CC BY-NC 3.0 IGO) and the Digitized Sky Survey (CC BY-NC-SA 4.0, behind the Eagle and Orion nebulae's maps), so the game as a whole may be used, shared and changed for non-commercial purposes only, with those credits kept.
