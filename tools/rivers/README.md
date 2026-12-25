Rivers and lakes of the map, from the vector tiles of 国土地理院 (地理院地図Vector, `experimental_bvmap`; 国土地理院コンテンツ利用規約, no application needed, source credited).

Run inside this folder, in order, with `numpy scipy numba shapely pillow mapbox-vector-tile`:

    python3 1_fetch.py 11        # about 2300 tiles, 70 MB, into raw/
    python3 2_extract.py 11      # water polygons and stream lines -> w11.pkl
    python3 3_network.py         # thinned centre lines at about 31 m
    python3 4_upstream.py        # joins gaps at weirs, finds the way to the sea, km of river upstream of every point
    python3 5_lines.py           # lines in eight grades
    python3 6_cells.py           # rivers/*.json, true outlines without the sea (about 4 minutes)
    python3 7_country.py         # rivers.json and rivers-small.json, graded lines and the larger lakes
    git -C ../.. archive e49602a dem12 | tar x && mv dem12 dem12_orig   # the height tiles as they were before any water went into them
    python3 level.py             # height of the water along every river near a line -> level.npz (falls to the sea all the way, stays below crossing tracks)
    python3 9_level_tiles.py     # wl12/ (that height as small pictures, for the 3D view) and dem12/ with the wide water laid at it

`raw/`, `*.pkl` and `*.npz` are not kept in the repository.

`8_low_water.py` is the earlier, simpler step for low ground only; `9_level_tiles.py` does its work too. In the 3D view `wet.js` reads `rivers/` and `wl12/`, `water3d.js` draws the water.
