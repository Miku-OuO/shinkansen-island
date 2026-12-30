# The ground round a station, as it really is

`PLACE=ng all.sh LINE.json BVMAP_CACHE PHOTO_CACHE` makes everything in `ground/` for one place but the materials and the cars (about 35 s). `PLACE` is `ng` (Nagoya) or `tk` (Tokyo); `place.py` reads the place's own `KEY.json` in this folder (station, routes, widths kept free, roofs, tall buildings, fronts, words on signs).

| step | does |
|---|---|
| `dem.py` | bare-ground heights (GSI DEM5A) into `dem12/` where the old ones held a false hill |
| `vec.py` | reads GSI's experimental vector tiles (`experimental_bvmap`, z16): road edges, tracks, buildings, platforms |
| `plan.py` | from those lines to areas: carriageway, pavement, median, yard, plaza, car park, platforms; markings and crossings |
| `build.py` | areas to small meshes (`ng.bin`: ground, painted marks, things that stand and cast shadow) and what the worker needs (`ng.json`: tracks, trees, lamps, cars) |
| `facade.py` | shapes of the PLATEAU buildings (`ng_b.bin`), each with a kind of front; the shader in `ground.js` draws windows, balconies, shops |
| `signs.py` | run by `facade.py`: signs on the fronts along the streets (`ng_s.bin`, `ng_g.webp`), all names invented; unpack the Noto font first (`JFONT=file.otf`) or it takes minutes |
| `traffic.py` | run by `build.py`: lanes along the routes marked by hand in the place's json, stops at the painted lines, ways for people (`ng_t.json`); `class Life` in `ground.js` moves them |
| `light.py` | light map (`ng_l.webp`: r sky seen, g street lamps, b shop fronts), the aerial photo turned along the line (`ng_a.webp`), trees from the green crowns in it |
| `mats.py` | photo materials (Poly Haven, CC0) into one strip of 13 layers, `mat.webp`: 0-7 ground and roofs, 8-12 walls |
| `things.py` | cars, lamp, pole, two people in Blender (`bpy`) into `things.bin` |
| `ng.json`, `tk.json` (here) | car parks, taxi stand and the like, marked by hand from the aerial photo |

Local frame: u along the line, w across, metres; heights in centimetres. The place's `dir` says which way u runs: Nagoya + north, + east; Tokyo + SOUTH, + WEST (Marunouchi). Building shapes are stored in 1/50 m (16 bit, so nothing beyond 650 m).
A new place = one line in `PLACES` of `ground.js`, its own `KEY.*` files and its own hand-marked json. After a change raise `V` in `ground.js`, and `?v=` of `KEY.json` in `worldworker.js`.

Real: road edges, tracks, platforms, building shapes, places of trees. Estimated: kinds of windows, details of markings, lamps, cars, height of the yard (2.2 m under the Shinkansen's rails is taken for all of it).
Tokyo: the PLATEAU model covers Chiyoda ward only. The Yaesu side is raised from GSI's building outlines, its heights estimated from the kind of building and older 30 m surface heights (three towers by hand); the places of its kind carry `own`, and the worker then leaves out OSM's houses there.

The front shader (`BFS` in `ground.js`): kinds 0 ribbon, 1 single windows, 2 curtain wall, 3 balconies, 4 few windows, 5 plain, 6 roof, 7 steel, 8 red brick with white bands, 9 slate, 10 white membrane, 11 glass rail; + 16 = shops on the ground floor. Stretches of wall far off use a second program without window depth and rooms (`Place.fronts`).

Browsers without WebGL 2 keep the aerial photo and the PLATEAU models.

After `build.py` always run `facade.py` and `light.py` too (`all.sh` does): they add to the same json, and the map does not load without it.
