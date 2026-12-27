# The platform's little store "売店 えきまど": papers and magazines, the till, snacks and travel things, drinks. Run by stall.py with SHOP=kiosk
mid = lambda n: ((K.at[n][0] + K.at[n][2]) / 2, (K.at[n][1] + K.at[n][3]) / 2)
def plain(a, ux, uy, w, h, sw, em=0): u, v = mid(sw); K.quad(a, ux, uy, w, h, (u, v, u, v), K.PS if sw in K.pr else 1, 9, em)
def edge(A0, A1, y, zf, tags): # the white rail on a shelf's front with a card under each kind
    K.band((A0, y - .034, zf + .003), X, Y, A1 - A0, .034, 'white', .3); [K.pic((x - .033, y - .0325, zf + .005), X, Y, .066, .0317, t, 9) for x, t in tags]
def block(x, y, z, w, h, d, front, em=0): # a small printed box seen from the front and above
    u = K.at[front]; e = (u[0] + .002, u[1] + .004, u[2] - .002, u[1] + .008); K.pic((x, y, z), X, Y, w, h, front, 9); K.quad((x, y + h, z), X, NZ, w, d, e, K.PS); K.quad((x + w, y, z), NZ, Y, d, h, (u[2] - .006, u[3], u[2] - .003, u[1]), K.PS); K.quad((x, y, z - d), Z, Y, d, h, (u[0] + .003, u[3], u[0] + .006, u[1]), K.PS)
def papers(A0, A1):
    K.obj('stall'); K.box(A0, A1, .10, .20, .55, W - .02, 'steel', 'ft', .3); K.band((A0, .20, .56), X, Y, A1 - A0, 2.12, 'white', .16); K.box(A1, A1 + .025, .10, 2.32, .45, W - .02, 'white', 'flr', .25); K.box(A0 - .0, A0 + .012, .20, 2.10, .56, W - .10, 'white', 'fr', .25)
    # newspapers, folded once, standing in four bays, several behind one another
    n = 4; st = (A1 - A0 - .02) / n; K.box(A0, A1, .20, .30, W - .055, W - .04, 'steel', 'ftb', .3)
    for c in range(n):
        x = A0 + .012 + st * (c + .5); w = min(.30, st - .03); t = 'np%d' % c
        for q in range(5): a = R.uniform(-.004, .004); z = W - .085 - q * .016; h = .285 - .004 * q; K.pic((x - w / 2 + a, .205, z), X, (0, .985, -.17), w, h, t, .12, part=(0, 0, 1, .98)); u = K.at[t]; K.quad((x - w / 2 + a, .205 + h * .985, z - h * .17), X, (0, .3, -.954), w, .012, (u[0] + .01, u[1] + .004, u[2] - .01, u[1] + .002), K.PS)
        K.box(x + st / 2 - .006, x + st / 2, .20, .44, W - .20, W - .045, 'steel', 'flrt', .3) if c < n - 1 else None
        K.pic((x - .066, .236, W - .0385), X, Y, .132, .0634, 'tp%d' % c, 9)
    # magazines leaning back on four steps, their lower edge behind a clear bar
    for j, (y, z) in enumerate(((.56, W - .13), (.90, W - .24), (1.24, W - .35), (1.58, W - .46))):
        K.box(A0, A1, y - .03, y, z - .09, z + .035, 'white', 'ftu', .16); n = 6; st = (A1 - A0 - .02) / n; K.box(A0, A1, y, y + .035, z + .026, z + .032, 'steel', 'ftb', .3)
        for c in range(n):
            t = 'mg%d' % ((c + j * 5) % 12); x = A0 + .015 + st * (c + .5); w = .206
            for q in range(3 if (c + j) % 3 else 2): a = R.uniform(-.004, .004); K.pic((x - w / 2 + a, y + .001 + q * .001, z - q * .010), X, (0, .978, -.208), w, w * 247 / 176, t, .15); K.quad((x + w / 2 + a, y + .001, z - q * .010), NZ, (0, .978, -.208), .007, w * 247 / 176, (*mid('ivory'), *mid('ivory')), 1, .3)
            K.pic((x - .033, y - .031, z + .0365), X, Y, .066, .0300, 'tm%d' % ((c + j * 5) % 12), 9)
        lamp('stall', (A0 + .02, y - .0325, z - .02), X, Z, A1 - A0 - .04, .012, 14) if j else None
    K.box(A0, A1, 2.06, 2.32, .56, W - .16, 'white', 'fu', .3); K.pic((A0 + .06, 2.10, W - .155), X, Y, A1 - A0 - .12, .185, 'pop3', .3, em=.6); lamp('stall', (A0 + .03, 2.055, W - .24), X, Z, A1 - A0 - .06, .03, 26)
def cup(k, x, y, z): # instant noodles: a paper cup, wider at the top, a printed lid
    u = K.at['cu%d' % k]; H = .108; Y_ = (0, .012, H - .006, H); R_ = (.036, .037, .0485, .0505); T = [(j / 10 - .5) * math.pi * 1.1 for j in range(11)]; K.grid([[(x + r * math.sin(q), y + h, z + r * math.cos(q)) for q in T] for h, r in zip(Y_, R_)], [[(math.sin(q), -.1, math.cos(q)) for q in T] for _ in Y_], [[(u[0] + (u[2] - u[0]) * (.0 + .5 * j / 10), u[3] + (u[1] - u[3]) * h / H) for j in range(11)] for h in Y_], K.PS)
    v = K.at['cl%d' % k]; cx, cy, hw, hh = (v[0] + v[2]) / 2, (v[1] + v[3]) / 2, (v[2] - v[0]) * .48, (v[3] - v[1]) * .48; A = [q * math.pi / 8 for q in range(17)]; K.grid([[(x, y + H + .001, z)] * 17, [(x + .0505 * math.cos(q), y + H, z - .0505 * math.sin(q)) for q in A]][::-1], [[(0, 1, 0)] * 17] * 2, [[(cx, cy)] * 17, [(cx + hw * math.cos(q), cy - hh * math.sin(q)) for q in A]][::-1], K.PS)
def snacks(A0, A1, H1): # shelves up to H1, hooks with travel things from there to A1
    K.obj('stall'); slats(A0, A1, .10, .42, W - .03); K.box(A0, A1, .42, .45, .55, W - .02, 'pwood', 'ft', .2); K.band((A0, .45, .60), X, Y, A1 - A0, 1.87, 'pwood', .15); K.box(A1, A1 + .025, .10, 2.32, .45, W - .02, 'pwood', 'flr', .25); K.box(H1, H1 + .018, .45, 2.06, .60, W - .10, 'pwood', 'flr', .2); K.box(A0 - .018, A0, .45, 2.32, .56, W - .10, 'pwood', 'flr', .2)
    for j, (y, d) in enumerate(((.45, .56), (.80, .52), (1.10, .46), (1.40, .40), (1.74, .36))):
        zf = .60 + d; w_ = H1 - A0
        if j: K.box(A0, H1, y - .020, y, .60, zf, 'pwood', 'ftu', .16); lamp('stall', (A0 + .02, y - .0235, zf - .045), X, Z, w_ - .04, .014, 15)
        if j == 0: # cup noodles, three deep
            n = 7; st = w_ / n; [cup(c * 4 // n, A0 + st * (c + .5), y, zf - .065 - r * .108) for r in range(3) for c in range(n)]; [cup(c * 4 // n, A0 + st * (c + .5), y + .1095, zf - .068 - r * .108) for r in range(1, 3) for c in range(n) if (c * 3 + r) % 5]; edge(A0, H1, y + .0, zf + .025, [(A0 + w_ * (k + .5) / 4, 'tc%d' % k) for k in range(4)])
        elif j in (1, 2): # chocolate, gum and sweets in slanting trays
            n = 5; st = w_ / n
            for c in range(n):
                g = 'gm%d' % ((c + (j - 1) * 5) % 10); w = st - .016; h = w * .4
                for r in range(5): block(A0 + st * c + .008, y + .012 + r * .030, zf - .012 - r * .062, w, h, .016, g)
                K.box(A0 + st * (c + 1) - .003, A0 + st * (c + 1) + .001, y, y + .09, zf - .30, zf - .0085, 'steel', 'flrt', .3)
            K.box(A0, H1, y, y + .022, zf - .008, zf - .004, 'steel', 'ftb', .3); edge(A0, H1, y, zf, [(A0 + st * (c + .5), 'tg%d' % ((c + (j - 1) * 5) % 10)) for c in range(n)])
        else:
            n = 5; st = w_ / n
            for c in range(n): [bag('n%d' % ((c + j * 5) % 8), A0 + st * (c + .5), y, zf - .06 - r * .09, .19, r * 2 + c, st - .012) for r in range(2)]
            edge(A0, H1, y, zf, [(A0 + st * (c + .5), 'tn%d' % ((c + j * 5) % 8)) for c in range(n)])
    K.box(A0, A1, 2.06, 2.32, .60, W - .16, 'white', 'fu', .3); K.pic((A0 + .06, 2.10, W - .155), X, Y, min(1.3, A1 - A0 - .12), .185, 'pop4', .3, em=.6); lamp('stall', (A0 + .03, 2.055, W - .24), X, Z, A1 - A0 - .06, .03, 26)
    n = 4; st = (A1 - H1 - .018) / n; Z0 = .84; K.band((H1 + .018, .45, Z0), X, Y, A1 - H1 - .018, 1.61, 'white', .14)
    for r in range(7): K.box(H1 + .018, A1, .56 + r * .225, .572 + r * .225, Z0, Z0 + .004, 'steel', 'ft', .3)
    for r in range(5):
        for c in range(n):
            i = (c + r * 5) % 12; x = H1 + .018 + st * (c + .5); w = .112; h = w * 190 / 120; y = .62 + r * .285; top = y + h
            K.box(x - .0025, x + .0025, top - .018, top - .013, Z0, Z0 + .175, 'steel', 'flrtu', .3); m = 4 + (c + r) % 2
            for q in range(m): a = R.uniform(-.003, .003); z = Z0 + .15 - q * .024; K.pic((x - w / 2 + a, y, z), X, Y, w, h, 'hb%d' % i, .1); u = mid('ivory'); K.quad((x + w / 2 + a, y + .02, z), (-.2, 0, -.98), Y, .012, h - .05, (*u, *u), 1)
            K.pic((x - .033, top - .012, Z0 + .177), X, Y, .066, .0317, 'th%d' % i, 9)
TK0, TK1 = -1.60, -.06; papers(-L + .09, TK0 - .042); till(TK0, TK1, 'menu2'); snacks(TK1 + .04, 1.32, .82)
fridge(1.36, L - .09, [[19, 20, 17, 18, 21, 17], [11, 5, 6, 7, 5, 11], [3, 4, 0, 1, 2, 3], [9, 10, 7, 8, 9, 10], [13, 14, 12, 12, 13, 14], [16, 15, 15, 16, 16, 15]])
K.obj('stall'); [plain((x, y, z), ux, uy, w, h, 'blue') for x, y, z, ux, uy, w, h in ((-L - .105, 2.365, FZ + .006, X, Y, 2 * L + .21, .075), (L + .105, 2.365, FZ + .006, NZ, Y, FZ, .075), (-L - .105, 2.365, 0, Z, Y, FZ, .075))]
