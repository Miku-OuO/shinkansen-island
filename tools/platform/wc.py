# The toilets of a station: partitions and doors, wash basins, grab bars, screens between the urinals, the wide room's fittings, signs.
# Modelled here and baked with Blender, like hall.py:
#   python wc.py OUTDIR           writes wc.glb and wc.webp        (FAST=1: no baked shade)
# The bowls and urinals themselves are the ones of the trains (toilet.js), because the water that runs in them follows their shape. The pictures of
# people and the wheelchair on the signs are the general public signs, drawn here. x across, y up, z out of the wall.
import os
_k = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.py'), encoding='utf8').read(); _s = lambda a, b=None: _k[_k.index(a):_k.index(b) if b else None]
exec(_s('import sys', '# the canopy, one bay')); S = 1024
LAM = solid((226, 216, 198), 5); EDGE = steel((), (186, 188, 190)); CTOP = solid((236, 234, 228), 6); SKIRT = solid((196, 184, 166), 7); CHR = steel((), (206, 208, 210)); BLK = solid((34, 35, 38), 4); WHT = solid((244, 244, 241), 3); GREY = solid((120, 124, 128), 4); LEDGE = solid((214, 210, 202), 6)
H0, H1 = .09, 2.12
# ---------- one cubicle, 1.1 m wide and 1.7 m deep: its left side and its front, the door is a part of its own ----------
o = obj('wside', 60); o.part([*box(-.02, .02, H0, H1, 0, 1.70, LAM, 'b', 34), *box(-.025, .025, H1, H1 + .03, 0, 1.72, EDGE, 'bu', 40), *box(-.02, .02, 0, H0, 1.60, 1.68, EDGE, 'tu', 40), *box(-.02, .02, 0, H0, .10, .18, EDGE, 'tu', 40)])
o = obj('wfront', 60); o.part([*box(-.55, -.37, H0, H1, 1.66, 1.70, LAM, '', 60), *box(.41, .55, H0, H1, 1.66, 1.70, LAM, '', 60), *box(-.55, .55, H1, H1 + .03, 1.655, 1.705, EDGE, 'u', 50), *box(-.50, -.42, 0, H0, 1.66, 1.70, EDGE, 'tu', 40), *box(.44, .52, 0, H0, 1.66, 1.70, EDGE, 'tu', 40)])
def leaf(d, W, H, u): d.rectangle([0, 0, W, H], fill=(214, 200, 176)); d.rectangle([W * .02, H * .01, W * .98, H * .99], outline=(196, 180, 154), width=4)
def lock(d, W, H, u): d.rectangle([0, 0, W, H], fill=(196, 198, 200)); d.rounded_rectangle([W * .18, H * .30, W * .82, H * .70], 8, fill=(150, 152, 156))
def bolt(d, W, H, u): d.rounded_rectangle([0, 0, W - 1, H - 1], 8, fill=(200, 202, 204)); d.rounded_rectangle([W * .12, H * .36, W * .88, H * .64], 10, fill=(120, 123, 127)); d.ellipse([W * .52, H * .24, W * .78, H * .76], fill=(226, 228, 230), outline=(140, 143, 147), width=3)
o = obj('wdoor', 60); o.part([*box(0, .78, H0 + .01, H1 - .02, -.018, .018, draw(leaf), '', 60)]); o.part([*box(.66, .75, .92, 1.10, .018, .032, draw(lock), 'b', 150), *box(.60, .75, .96, 1.06, -.05, -.018, CHR, 'f', 150, b=draw(bolt)), *box(.36, .42, 1.66, 1.74, -.055, -.018, CHR, 'f', 100)]) # hinge at x = 0; the outside looks toward +z
o = obj('wfree', 60); o.part([q4((-.018, -.018, 0), (.018, -.018, 0), (.018, .018, 0), (-.018, .018, 0), solid((40, 150, 90), 2), 300)]); o = obj('wbusy', 60); o.part([q4((-.018, -.018, 0), (.018, -.018, 0), (.018, .018, 0), (-.018, .018, 0), solid((206, 50, 44), 2), 300)])
# the wall behind the bowl with a ledge, paper, the panel of the washing seat, a shelf
def remote(d, W, H, u):
    d.rounded_rectangle([0, 0, W - 1, H - 1], 14, fill=(238, 238, 236)); d.rounded_rectangle([W * .03, H * .08, W * .97, H * .92], 10, outline=(200, 200, 198), width=3)
    for i, c in enumerate(((214, 96, 70), (70, 120, 180), (206, 110, 140), (120, 124, 128))): x = W * (.08 + .17 * i); d.rounded_rectangle([x, H * .30, x + W * .13, H * .74], 8, fill=(250, 250, 249), outline=c, width=5); d.ellipse([x + W * .045, H * .40, x + W * .085, H * .54], fill=c)
    d.rounded_rectangle([W * .78, H * .22, W * .94, H * .78], 10, fill=(84, 150, 110)); [d.ellipse([W * (.10 + .05 * i), H * .14, W * (.115 + .05 * i), H * .20], fill=(90, 200, 110)) for i in range(4)]
def paper(d, W, H, u): d.rectangle([0, 0, W, H], fill=(206, 208, 210)); [d.rounded_rectangle([W * (.04 + .49 * i), H * .20, W * (.47 + .49 * i), H * .92], 12, fill=(250, 249, 245)) for i in range(2)]; d.rectangle([0, 0, W, H * .16], fill=(170, 173, 176))
o = obj('wset', 80); o.part([*box(-.53, .53, 0, 1.02, 0, .13, LEDGE, 'bu', 44), *box(-.53, .53, 1.02, 1.045, 0, .145, CTOP, 'bu', 60)]); o.part([*box(-.17, .17, .30, .44, .13, .25, WHT, 'b', 70), *box(-.05, .05, .84, .92, .13, .142, CHR, 'b', 120)])
o.part([*box(.505, .53, .88, 1.06, .62, 1.04, WHT, 'r', 60, l=draw(remote)), *box(.40, .53, .62, .76, .66, .96, CHR, 'r', 60, l=draw(paper)), *box(.36, .53, .765, .785, .64, .98, CHR, 'r', 60)])
rod = lambda p, q, r=.017: _rod(p, q, r)
def _rod(p, q, r):
    a, b = np.array(p, float), np.array(q, float); d = (b - a) / np.linalg.norm(b - a); e = np.cross(d, [0, 1, 0]) if abs(d[1]) < .9 else np.cross(d, [1, 0, 0]); e /= np.linalg.norm(e); f = np.cross(d, e); C = [(math.cos(t) * e + math.sin(t) * f) * r for t in [math.pi / 3 * i for i in range(6)]]
    return [q4(tuple(a + C[i - 1]), tuple(a + C[i]), tuple(b + C[i]), tuple(b + C[i - 1]), CHR, 50) for i in range(6)]
o = obj('wbars', 60); o.part([*rod((.50, .70, .35), (.50, .70, 1.10)), *rod((.50, .70, 1.10), (.50, 1.50, 1.10)), *rod((-.42, .70, .12), (-.42, .70, .82)), *rod((-.42, .52, .12), (-.42, .52, .82)), *rod((-.42, .52, .82), (-.42, .70, .82))])
# ---------- urinals: the ledge behind each and the screen between two ----------
o = obj('wuback', 70); o.part([*box(-.45, .45, 0, 1.28, 0, .10, LEDGE, 'bu', 46), *box(-.45, .45, 1.28, 1.305, 0, .115, CTOP, 'bu', 60), *box(-.045, .045, 1.10, 1.19, .10, .112, BLK, 'b', 160)]); o.part([*box(-.17, .17, .015, .02, .10, .62, solid((150, 146, 138), 10), 'bu', 60)])
o = obj('wuscr', 60); o.part([*box(-.012, .012, .50, 1.36, .10, .56, solid((206, 224, 228), 4), 'b', 50), *box(-.016, .016, 1.36, 1.38, .09, .57, EDGE, 'b', 50)])
o = obj('wubar', 60); o.part([*rod((-.33, 1.02, .12), (-.33, 1.02, .60)), *rod((.33, 1.02, .12), (.33, 1.02, .60)), *rod((-.33, 1.02, .60), (-.33, .02, .60)), *rod((.33, 1.02, .60), (.33, .02, .60)), *rod((-.33, 1.17, .14), (.33, 1.17, .14))])
# ---------- wash basins: 0.85 m of counter with an oval hole (the bowl hangs in it), tap, soap, mirror frame, light ----------
o = obj('wbasin', 90); NE = 20; RX, RZ, CZ = .205, .150, .295; _c = [math.atan2(z / RZ, x / RX) % (2 * math.pi) for x in (-.42, .42) for z in (.56 - CZ, .02 - CZ)]; _t = sorted([2 * math.pi * i / NE for i in range(NE)] + _c); NE = len(_t); el = [(RX * math.cos(t), CZ + RZ * math.sin(t)) for t in _t + _t[:1]] # the four corners are among the points, so the edge of the counter stays straight
def edge(x, z): # out from the oval to the rectangle round it
    dx, dz = x, z - CZ; k = min((.42 / abs(dx)) if abs(dx) > 1e-6 else 9e9, ((.56 - CZ) / dz if dz > 0 else (CZ - .02) / -dz) if abs(dz) > 1e-6 else 9e9); return (dx * k, CZ + dz * k)
o.part([q4((el[i][0], .80, el[i][1]), (el[i + 1][0], .80, el[i + 1][1]), (edge(*el[i + 1])[0], .80, edge(*el[i + 1])[1]), (edge(*el[i])[0], .80, edge(*el[i])[1]), CTOP, 46) for i in range(NE)][::1])
o.part([*box(-.425, .425, .62, .80, .54, .56, SKIRT, 'bt', 46), *box(-.425, .425, .10, .62, 0, .36, SKIRT, 'bt', 34), *box(-.425, .425, .80, .92, 0, .02, CTOP, 'b', 46)])
o.part([*cbox(-.02, .02, .80, .985, .035, .075, .008, CHR, 'u', 90), *box(-.017, .017, .955, .985, .075, .215, CHR, 'b', 90), *cbox(.13, .165, .80, .92, .045, .08, .007, CHR, 'u', 80), *box(.139, .156, .905, .92, .08, .16, CHR, 'b', 80)])
o.part([*box(-.40, .40, .98, .995, 0, .03, EDGE, 'b', 60), *box(-.40, .40, 1.985, 2.0, 0, .03, EDGE, 'b', 60), *box(-.41, -.40, .98, 2.0, 0, .03, EDGE, 'b', 40), *box(.40, .41, .98, 2.0, 0, .03, EDGE, 'b', 40), *box(-.42, .42, 2.06, 2.12, 0, .10, WHT, 'b', 50)])
def dry(d, W, H, u): d.rounded_rectangle([0, 0, W - 1, H - 1], 20, fill=(230, 231, 231)); d.rounded_rectangle([W * .1, H * .10, W * .9, H * .26], 12, fill=(60, 64, 70)); d.rounded_rectangle([W * .3, H * .80, W * .7, H * .86], 6, fill=(90, 170, 220))
o = obj('wdry', 70); o.part([*box(-.15, .15, .78, 1.40, 0, .20, WHT, 'b', 60, f=draw(dry)), *box(-.13, .13, 1.40, 1.44, .02, .09, WHT, 'bu', 60)])
# ---------- the wide room ----------
o = obj('wsdoor', 60) # a sliding door, 1.06 m
def sleaf(d, W, H, u): d.rectangle([0, 0, W, H], fill=(236, 232, 222)); d.rectangle([0, H * .93, W, H], fill=(186, 188, 190)); d.rectangle([W * .40, H * .10, W * .60, H * .34], fill=(214, 230, 236)); d.rectangle([W * .40, H * .10, W * .60, H * .34], outline=(180, 184, 188), width=4)
o.part([*box(-.53, .53, .015, 2.10, -.02, .02, draw(sleaf), 'u', 50)]); o.part([*rod((.42, .75, .055), (.42, 1.30, .055)), *rod((.42, .75, -.055), (.42, 1.30, -.055))])
o = obj('wsfr', 50); o.part([*box(-.56, .56, 2.10, 2.24, -.05, .05, EDGE, 't', 40), *box(-.56, -.52, 0, 2.10, -.05, .05, EDGE, 'tu', 30), *box(.52, .56, 0, 2.10, -.05, .05, EDGE, 'tu', 30)])
def btn(d, W, H, u): d.rounded_rectangle([0, 0, W - 1, H - 1], 14, fill=(206, 208, 210)); [(d.ellipse([W * .18, H * y, W * .82, H * y + W * .64], fill=c), d.ellipse([W * .26, H * y + W * .08, W * .74, H * y + W * .56], outline=(255, 255, 255), width=5)) for y, c in ((.12, (60, 160, 100)), (.54, (206, 70, 60)))]
o = obj('wbtn', 60); o.part([*box(-.055, .055, .86, 1.10, 0, .025, WHT, 'b', 90, f=draw(btn))])
o = obj('wbed', 60); o.part([*box(-.43, .43, .78, .84, .02, .56, WHT, 'b', 50), *box(-.43, .43, .84, .94, .02, .06, WHT, 'bu', 50), *box(-.43, -.39, .84, .94, .06, .56, WHT, 'bu', 50), *box(.39, .43, .84, .94, .06, .56, WHT, 'bu', 50), *box(-.40, .40, .30, .78, .02, .08, WHT, 'bt', 40), *box(-.06, .06, .86, .88, .05, .55, solid((70, 120, 170), 5), 'ub', 50)])
o = obj('wchair', 60); o.part([*box(-.17, .17, .55, 1.05, 0, .07, WHT, 'b', 50), *box(-.17, .17, .48, .55, 0, .30, WHT, 'b', 50), *box(-.17, -.12, .55, .80, .07, .30, WHT, 'bu', 50), *box(.12, .17, .55, .80, .07, .30, WHT, 'bu', 50), *box(-.03, .03, .55, .74, .24, .30, WHT, 'u', 50)])
o = obj('wosto', 70); o.part([*box(-.30, .30, .10, .84, 0, .46, WHT, 'bt', 40), q4((-.30, .84, .46), (.30, .84, .46), (.30, .84, .40), (-.30, .84, .40), WHT, 40), q4((-.30, .84, .08), (.30, .84, .08), (.30, .84, 0), (-.30, .84, 0), WHT, 40), q4((-.30, .84, .40), (-.24, .84, .40), (-.24, .84, .08), (-.30, .84, .08), WHT, 40), q4((.24, .84, .40), (.30, .84, .40), (.30, .84, .08), (.24, .84, .08), WHT, 40)])
o.part([q4((-.24, .60, .38), (.24, .60, .38), (.24, .60, .10), (-.24, .60, .10), WHT, 60), q4((-.24, .60, .10), (.24, .60, .10), (.24, .84, .08), (-.24, .84, .08), WHT, 60), q4((.24, .60, .38), (-.24, .60, .38), (-.24, .84, .40), (.24, .84, .40), WHT, 60), q4((-.24, .60, .38), (-.24, .60, .10), (-.24, .84, .08), (-.24, .84, .40), WHT, 60), q4((.24, .60, .10), (.24, .60, .38), (.24, .84, .40), (.24, .84, .08), WHT, 60), *rod((0, .84, .04), (0, 1.08, .04)), *rod((0, 1.08, .04), (0, 1.02, .18)), *box(-.25, .25, 1.20, 1.21, 0, .03, EDGE, 'b', 50), *box(-.25, .25, 1.90, 1.91, 0, .03, EDGE, 'b', 50)])
o = obj('wscr', 40); o.part([*box(-1.46, 1.46, 0, 2.30, -.05, .05, LAM, 'u', 28)]) # a wall you walk round, so nobody looks in
# ---------- signs ----------
def man(d, x, y, h, c): r = h * .115; d.ellipse([x - r, y, x + r, y + 2 * r], fill=c); d.rounded_rectangle([x - h * .165, y + h * .25, x + h * .165, y + h * .60], h * .05, fill=c); d.rectangle([x - h * .105, y + h * .55, x - h * .012, y + h], fill=c); d.rectangle([x + h * .012, y + h * .55, x + h * .105, y + h], fill=c)
def woman(d, x, y, h, c): r = h * .115; d.ellipse([x - r, y, x + r, y + 2 * r], fill=c); d.polygon([(x - h * .09, y + h * .25), (x + h * .09, y + h * .25), (x + h * .22, y + h * .70), (x - h * .22, y + h * .70)], fill=c); d.rectangle([x - h * .085, y + h * .68, x - h * .012, y + h], fill=c); d.rectangle([x + h * .012, y + h * .68, x + h * .085, y + h], fill=c)
def chair(d, x, y, h, c): w = int(h * .085); r = h * .10; d.ellipse([x - h * .16 - r, y, x - h * .16 + r, y + 2 * r], fill=c); d.line([x - h * .14, y + h * .24, x - h * .10, y + h * .56], fill=c, width=w); d.line([x - h * .12, y + h * .38, x + h * .10, y + h * .38], fill=c, width=w); d.line([x - h * .10, y + h * .56, x + h * .14, y + h * .56], fill=c, width=w); d.line([x + h * .14, y + h * .54, x + h * .26, y + h * .88], fill=c, width=w); d.line([x + h * .24, y + h * .88, x + h * .34, y + h * .86], fill=c, width=w); d.arc([x - h * .34, y + h * .40, x + h * .20, y + h * .96], 60, 250, fill=c, width=w)
def baby(d, x, y, h, c): r = h * .15; d.ellipse([x - r, y + h * .1, x + r, y + h * .1 + 2 * r], fill=c); d.rounded_rectangle([x - h * .17, y + h * .44, x + h * .17, y + h * .78], h * .1, fill=c); d.ellipse([x - h * .22, y + h * .70, x - h * .02, y + h * .92], fill=c); d.ellipse([x + h * .02, y + h * .70, x + h * .22, y + h * .92], fill=c)
MB, WR, AB = (36, 86, 160), (200, 56, 72), (36, 110, 90)
def board(bg, what):
    def f(d, W, H, u): d.rectangle([0, 0, W, H], fill=bg); [fn(d, W * x, H * .12, H * .76, (255, 255, 255)) for fn, x in what]
    return draw(f)
o = obj('wsM', 90); o.lit = 1; o.part([*box(-.32, .32, 1.25, 2.15, 0, .03, board(MB, [(man, .5)]), 'b', 60)]); o = obj('wsW', 90); o.lit = 1; o.part([*box(-.32, .32, 1.25, 2.15, 0, .03, board(WR, [(woman, .5)]), 'b', 60)])
o = obj('wsA', 90); o.lit = 1; o.part([*box(-.30, .30, 1.45, 2.0, 0, .03, board(AB, [(chair, .28), (baby, .74)]), 'b', 70)])
o = obj('wsB', 90); o.lit = 1; o.part([*box(-1.0, 1.0, -.25, .25, 0, .04, board((250, 250, 248), []), 'b', 90, f=draw(lambda d, W, H, u: (d.rectangle([0, 0, W, H], fill=(250, 250, 248)), man(d, W * .13, H * .1, H * .8, MB), d.rectangle([W * .245, H * .12, W * .252, H * .88], fill=(120, 124, 130)), woman(d, W * .37, H * .1, H * .8, WR), d.rectangle([W * .495, H * .12, W * .502, H * .88], fill=(120, 124, 130)), chair(d, W * .63, H * .1, H * .8, AB), baby(d, W * .86, H * .1, H * .8, AB))))]) # over the way in
def tac(d, W, H, u): d.rectangle([0, 0, W, H], fill=(226, 228, 228)); d.rectangle([W * .06, H * .16, W * .94, H * .92], fill=(250, 250, 248)); d.rectangle([W * .10, H * .22, W * .40, H * .86], fill=(170, 200, 232)); d.rectangle([W * .60, H * .22, W * .90, H * .86], fill=(240, 186, 194)); d.rectangle([W * .43, H * .22, W * .57, H * .5], fill=(170, 214, 190)); [d.rectangle([W * x, H * .24, W * x + W * .04, H * .36], fill=(90, 94, 100)) for x in (.12, .18, .24, .62, .68, .74, .80)]; d.ellipse([W * .485, H * .72, W * .515, H * .72 + W * .03], fill=(230, 50, 40)); d.rectangle([W * .06, H * .05, W * .5, H * .11], fill=(60, 64, 70))
o = obj('wmap', 90); o.part([*box(-.45, .45, .95, 1.55, 0, .04, WHT, 'b', 60, f=draw(tac))])

_b = _s('# ---------- lay the faces out', '# the far canopy'); _f = "if not o.name.startswith('h')"; assert _f in _b
exec(_b.replace('cycles.samples = 48', 'cycles.samples = 200').replace(_f, "if o.name not in ('wfree', 'wbusy', 'wsB')").replace('distance = 1.6', 'distance = .5'))
exec(_s('# what lies between the pieces').replace("'kit.webp'", "'wc.webp'").replace("'kit.glb'", "'wc.glb'"))
