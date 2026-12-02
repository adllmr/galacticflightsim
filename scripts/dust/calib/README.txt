v160: calibrating the procedural dust to Vergely et al.'s 25 pc map (data/dust_cubes.json).
  dcube.py     decodes the embedded cubes (mag/kpc)
  proc.py      numpy port of the v157 procedural clouds (vnoise, the 64^3 table, dnRidge) - identical to the game's
  newproc.py   the v160 clouds with bubbles (dustCloudsRaw, dustBubbles), parameters P
  band.py      variance of ln density in bands of scale (2D spectrum of the midplane slab), within 1.5 kpc of the Sun
  bub.py       cavities (below 0.1, 0.2, 0.3 of the mean): volume fraction, counts by size, walls
  fit.py       the procedural field smoothed to the map's resolution, compared: python3 fit.py '{"av":1.5,"b":2.8,...}'
  skycmp2.py   the sky's optical depth (dustNearMap in the page, localhost:8765) from 8 places near the Sun, real cubes and procedural;
               the statistics in the v160 section of README.md
  phys.js      node: require('./phys.js') loads the page's physics script (dustClouds, dustAt, skyMap ...) without a browser
