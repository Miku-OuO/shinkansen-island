# The driver's cab in Blender (so far the N700S)
- frame.py: the page's own numbers for the cab (cab.js); parts.py: every piece; cab.py: light and the file.
- `python cab.py OUT look b` quick pictures; `python cab.py ../../cabs` bake (SIZE=2048 SPP=80, about 11 min); `... geo` writes the shapes again with the light of the last bake (only if no shape changed).
- surf.py PHOTODIR OUT/surf.webp: surfaces from Poly Haven photos (GET=1 fetches them); sheet.html + sheet.mjs: the drawn boards and labels.
- The page side is cabreal.js; levers, screens, lamps, wipers, shade and glass still come from cab.js and cabgear.js. After a new file raise V in cabreal.js.
- Something a finger can move: `add.part(name, point, reach)` before its pieces and `add.part()` after them; the page moves it (class Parts in cabreal.js, cabPress in three3d.js).
- The number of the part goes in the fourth number of each position (attribute pn in cabreal.js, up to 55 parts; NMV). Parts called cd, hd, rl are cabinet doors: they turn about an upright line, their light is worked out shut, and what stands between `add.inside(1)` and `add.inside(0)` is lit with the doors off.
- Surfaces named `sheet:@...` show the live picture that cabpanel.js draws (lamps, meters, gauge, the radio's read-out). What each breaker feeds: feed() there; what a press does: cabPress in three3d.js.
- Never give a closed solid a flat map of its own (uv): its two sides would share one patch of light. Leave it None.
- Groups: static, seat (turns), fold (the folding seat's pan), back (rear wall, turned left for right at the train's other end, so nothing written on it), door (its leaf).
