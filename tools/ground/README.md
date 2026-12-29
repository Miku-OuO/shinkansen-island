# The ground round a station, as it really is

`all.sh LINE.json BVMAP_CACHE PHOTO_CACHE` makes everything in `ground/` for one place but the materials and the cars (about 30 s).

| step | does |
|---|---|
| `dem.py` | bare-ground heights (GSI DEM5A) into `dem12/` where the old ones held a false hill |
| `vec.py` | reads GSI's experimental vector tiles (`experimental_bvmap`, z16): road edges, tracks, buildings, platforms |
| `plan.py` | from those lines to areas: carriageway, pavement, median, yard, plaza, car park, platforms; markings and crossings |
| `build.py` | areas to small meshes (`ng.bin`: ground, painted marks, things that stand and cast shadow) and what the worker needs (`ng.json`: tracks, trees, lamps, cars) |
| `facade.py` | shapes of the PLATEAU buildings (`ng_b.bin`), each with a kind of front; the shader in `ground.js` draws windows, balconies, shops |
| `signs.py` | run by `facade.py`: signs on the fronts along the streets (`ng_s.bin`, `signs.webp`), all names invented; unpack the Noto font first (`JFONT=file.otf`) or it takes minutes |
| `traffic.py` | run by `build.py`: lanes along the routes marked by hand in `nagoya.json`, stops at the painted lines, ways for people (`ng_t.json`); `class Life` in `ground.js` moves them |
| `light.py` | light map (`ng_l.webp`: r sky seen, g street lamps, b shop fronts), the aerial photo turned along the line (`ng_a.webp`), trees from the green crowns in it |
| `mats.py` | photo materials (Poly Haven, CC0) into one strip, `mat.webp` |
| `things.py` | cars, lamp, pole, two people in Blender (`bpy`) into `things.bin` |
| `nagoya.json` | car parks, taxi stand and the like, marked by hand from the aerial photo |

Local frame: u along the line (+ north), w across (+ east), metres; heights in centimetres.
A new place = one line in `PLACES` of `ground.js`, its own `KEY.*` files and its own hand-marked json. After a change raise `V` in `ground.js`, and `?v=` of `KEY.json` in `worldworker.js`.

Real: road edges, tracks, platforms, building shapes, places of trees. Estimated: kinds of windows, details of markings, lamps, cars, height of the yard (2.2 m under the Shinkansen's rails is taken for all of it).
Browsers without WebGL 2 keep the aerial photo and the PLATEAU models.

After `build.py` always run `facade.py` and `light.py` too (`all.sh` does): they add to the same json, and the map does not load without it.
