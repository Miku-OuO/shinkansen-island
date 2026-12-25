Rivers and lakes of the map, from the vector tiles of 国土地理院 (地理院地図Vector, `experimental_bvmap`; 国土地理院コンテンツ利用規約, no application needed, source credited).

Run inside this folder, in order, with `numpy scipy numba shapely pillow mapbox-vector-tile`:

    python3 1_fetch.py 11        # about 2300 tiles, 70 MB, into raw/
    python3 2_extract.py 11      # water polygons and stream lines -> w11.pkl
    python3 3_network.py         # thinned centre lines at about 31 m
    python3 4_upstream.py        # joins gaps at weirs, finds the way to the sea, km of river upstream of every point
    python3 5_lines.py           # lines in eight grades
    python3 6_cells.py           # rivers/*.json, true outlines without the sea (about 4 minutes)
    python3 7_country.py         # rivers.json and rivers-small.json, graded lines and the larger lakes
    python3 8_low_water.py       # only for new dem12 tiles: low ground inside the water outline goes under the 3D water sheet, outside it stays above

`raw/`, `*.pkl` and `*.npz` are not kept in the repository.
