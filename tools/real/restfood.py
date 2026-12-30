# The dishes in the show cases of the three restaurants outside the gates, seen from straight above like food.py:
#   python restfood.py OUTDIR [name ...]      writes OUTDIR/shape_r_NAME.exr (colour, height); rest.py stands them up.  Dishes are the kinds Nagoya is known for, arranged our own way
import os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'food.py'), encoding='utf8').read(); cut_ = src.index('# ---- each dish is taken off'); exec(src[:cut_]); UNA_ = D['unagi']; D.clear(); D['unaju'] = UNA_
def rnd_(P, m, x=0, y=0, n=72): # turned: P = [(radius, height)] from the outside in
    V = [(r * math.cos(i / n * 6.2832), r * math.sin(i / n * 6.2832), z) for r, z in P for i in range(n)]; F = [(k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i) for k in range(len(P) - 1) for i in range(n)]; me = bpy.data.meshes.new('t'); me.from_pydata(V, [], F); me.shade_smooth(); add(me, m, (x, y, 0))
def plate(r=.0735, c=(244, 242, 236), rim=None, x=0, y=0): rnd_([(r, .012), (r * .97, .0125), (r * .80, .003), (.0002, .002)], mat('pl' + str(c), c, .14, coat=.7), x, y); rim and rnd_([(r, .0126), (r * .955, .0121)], mat('rim' + str(rim), rim, .2, coat=.5), x, y)
def deep(c=(236, 232, 220), inside=None): rnd_([(.0735, .016), (.0715, .0175), (.0690, .0150), (.0655, .002), (.0600, -.010)], mat('dp' + str(c), c, .14, coat=.8))
def ricebed(r, z, col=(244, 242, 234), h=.012): # a mound of rice, every grain
    m = mat('rb' + str(col), col, .32, tuple(int(v * .95) for v in col), 90, sss=.25); g = bpy.data.meshes.get('grain') or blob('grain', 2, lambda d: Vector((d.x * .0031, d.y * .00135, d.z * .00125)), None); disc(0, 0, z - .012, r, .012, m)
    for _ in range(int(3.14 * r * r / (.0019 ** 2))): a = R.uniform(0, 6.283); q = r * math.sqrt(R.random()); add(g, m, (q * math.cos(a), q * math.sin(a), z + h * max(0, 1 - (q / r) ** 2) + R.uniform(0, .0015)), (R.uniform(-.5, .5), R.uniform(-.5, .5), R.uniform(0, 6.3)))
def soup(c, r=.0685, z=0): disc(0, 0, z - .004, r, .004, mat('sp' + str(c), c, .05, tuple(int(v * .74) for v in c), 24, coat=.9)); [add(ico('oil', 2), mat('oil' + str(c), tuple(min(255, int(v * 1.35 + 22)) for v in c), .05, coat=1), (q * math.cos(a), q * math.sin(a), z + .0001), (0, 0, 0), (k := R.uniform(.0008, .0036), k, .0002)) for a, q in ((R.uniform(0, 6.3), R.uniform(0, r * .92)) for _ in range(46))]
def thin(n=46, col=(248, 220, 140)): # thin noodles in a nest
    m = mat('mn', col, .22, (236, 200, 116), 40, sss=.25, coat=.4)
    for b in range(n):
        a = R.uniform(0, 6.3); off = R.uniform(-.050, .050); L_ = math.sqrt(max(0, .062 ** 2 - off * off)); ph = R.uniform(0, 6.3); V, F = [], []; N_ = 40; w = .0011
        for i in range(N_ + 1):
            t = i / N_ * 2 - 1; x = t * L_; y = off + .0035 * math.sin(x * 120 + ph); r = math.hypot(x, y); z = .0012 + .0028 * math.sin(x * 90 + ph * 1.7) + b % 5 * .0008 - .016 * max(0, (r - .042) / .022) ** 2; [V.append((x, y + w * math.cos(q * 1.0472), z + w * math.sin(q * 1.0472))) for q in range(6)]
        F = [(i * 6 + j, (i + 1) * 6 + j, (i + 1) * 6 + (j + 1) % 6, i * 6 + (j + 1) % 6) for i in range(N_) for j in range(6)]; me = bpy.data.meshes.new('mn'); me.from_pydata(V, [], F); me.shade_smooth(); add(me, m, (0, 0, 0), (0, 0, a))
def char(x, y, z, r, a): disc(x, y, z, r, .0034, mat('char', (196, 142, 108), .42, (226, 186, 158), 34, .4, stripes=26, bias=.55, coat=.25), a); disc(x, y, z - .0004, r * 1.05, .0032, mat('charb', (112, 56, 28), .4, (84, 40, 20), 90, .3), a)
def halfegg(x, y, z): add(rbox('he', .0145, .0115, .008, mat('hew', (250, 246, 238), .25, sss=.3), .7), None, (x, y, z)); disc(x + .001, y, z + .0068, .0072, .0018, mat('hey', (244, 150, 34), .15, (250, 178, 60), 70, coat=.6))
@dish
def hitsu(): # chopped eel on rice in a round wooden tub
    rnd_([(.0735, .018), (.0735, .024), (.0670, .024), (.0660, .002)], mat('oke', (212, 168, 112), .45, (186, 138, 84), 60, .3, stripes=30)); rnd_([(.0737, .0205), (.0737, .0225)], mat('taga', (190, 140, 60), .2)); ricebed(.066, .004, (232, 214, 176), .010)
    m = [mat('hm%d' % k, c, .24, d, sc, .5, coat=.55, bias=bi) for k, (c, d, sc, bi) in enumerate((((150, 76, 34), (84, 38, 18), 60, .56), ((130, 62, 28), (70, 32, 16), 45, .52), ((168, 90, 42), (96, 44, 20), 70, .60)))]
    for i in range(60): a = i * 2.399; q = .057 * math.sqrt((i + .5) / 60); w, l = R.uniform(.0062, .0082), R.uniform(.0085, .0125); add(rbox('hx%d' % (i % 9), w, l, .0030, m[i % 3], .30, .0008, 10, 4, .22, i % 9), None, (q * math.cos(a), q * math.sin(a), .0165 + .0035 * (1 - q / .057) + R.uniform(0, .0022)), (R.uniform(-.22, .22), R.uniform(-.22, .22), R.uniform(0, 6.3)))
    leeks(.0, .0, .0235, .012, 26)
@dish
def unadon(): deep((40, 30, 30)); ricebed(.066, .002, (238, 226, 200), .008); [eel(-.018 + .036 * i, .002, .0135 + .001 * i, .10 * (i * 2 - 1), .0165, .046) for i in range(2)]; sesame(-.03, .03, -.03, .03, .0205, 26, (238, 222, 184))
@dish
def shirayaki(): # eel grilled without sauce on a long plate, wasabi
    box(.20, .11, (54, 70, 84), (44, 58, 72), []); [add(rbox('sy', .026, .040, .0055, mat('sy', (238, 214, 170), .35, (206, 160, 100), 40, .5, stripes=44, bias=.62, coat=.3), .22, .0012, 18, 6, -.2), None, (-.062 + .056 * i, .004, .0085), (0, 0, .03)) for i in range(3)]; ball(.080, -.032, .007, .0075, mat('wasa', (150, 180, 90), .5, (120, 156, 70), 200, .6), .25); shreds(.066, .092, .010, .040, .004, 60, mat('myo', (244, 200, 206), .4), .010)
@dish
def taiwan(): # thin noodles in a red broth, minced pork with chilli, chives
    deep((250, 248, 244)); rnd_([(.0730, .0172), (.0712, .0176)], mat('rl', (190, 30, 28), .2, coat=.5)); soup((150, 52, 18)); thin(34); m = [mat('mi%d' % i, c, .4, tuple(int(v * .7) for v in c), 160, .6, coat=.3) for i, c in enumerate(((136, 74, 40), (112, 56, 32), (160, 92, 52)))]; g = blob('mc', 3, lambda d: d * .0036 * (1 + .35 * noise.noise(d * 3)), None)
    for i in range(420): a = R.uniform(0, 6.3); q = abs(R.gauss(0, .019)); q < .05 and add(g, m[i % 3], (q * math.cos(a), q * math.sin(a), .006 + .013 * math.exp(-(q / .020) ** 2) + R.uniform(-.002, .002)), (R.uniform(0, 3), R.uniform(0, 3), 0), (R.uniform(.5, 1.1),) * 3)
    [add(rbox('nira', .0150, .0019, .0007, mat('nira%d' % (i % 2), [(46, 104, 36), (74, 136, 48)][i % 2], .35), .4, .0002), None, (.030 * math.cos(a) + R.gauss(0, .007), .030 * math.sin(a) + R.gauss(0, .007), .0105 + R.uniform(0, .004)), (R.uniform(-.3, .3), R.uniform(-.3, .3), R.uniform(0, 6.3))) for i, a in enumerate(R.uniform(0, 6.3) for _ in range(74))]
    [disc(q * math.cos(a), q * math.sin(a), .010 + R.uniform(0, .008), .0028, .0014, mat('chi', (206, 30, 20), .2, coat=.5), (R.uniform(-.6, .6), R.uniform(-.6, .6), 0)) for a, q in ((R.uniform(0, 6.3), abs(R.gauss(0, .024))) for _ in range(34)) if q < .055]
@dish
def shoyu(): # soy broth, pork slices, egg, bamboo, seaweed, leeks
    deep((250, 248, 244)); rnd_([(.0730, .0172), (.0712, .0176)], mat('rb', (30, 60, 130), .2, coat=.5)); soup((118, 62, 22)); thin(40); char(-.026, .016, .0085, .0225, (.12, -.10, 0)); char(-.004, .032, .0100, .0215, (.10, .08, .6)); halfegg(.030, .018, .0085); leeks(.006, -.006, .015, .0085, 60); [add(rbox('men', .0190, .0034, .0024, mat('men', (190, 140, 72), .35, (164, 112, 50), 60, .3), .3, .0006), None, (.022 + .002 * i, -.032 + .0072 * i, .0085 + .001 * (i % 2)), (0, 0, .35 + .1 * i)) for i in range(4)]; nori(-.040, -.034, .013, .019, .026, .5)
@dish
def gyoza():
    plate(.0735, (246, 244, 240), (60, 90, 150))
    for i in range(6): add(rbox('gy%d' % i, .0215, .0092, .0088, mat('gyo', (238, 216, 168), .3, (190, 122, 52), 34, .4, stripes=12, bias=.62, coat=.4), .5, .0012, 22, 6, -.18, i), None, (-.012 + .003 * (i % 2), .038 - .0158 * i, .0115), (.18, 0, .05 * (i % 3 - 1))); [add(rbox('pl', .0016, .0075, .0014, mat('gyr', (246, 230, 192), .35), .5), None, (-.028 + .0075 * k, .0445 - .0158 * i, .0175), (.5, 0, 0)) for k in range(5)]
    rnd_([(.0175, .008), (.0165, .0085), (.0150, .005), (.0002, .005)], mat('sm', (246, 244, 240), .14, coat=.7), .046, -.026); disc(.046, -.026, .0045, .0152, .0016, mat('ta', (74, 28, 12), .05, coat=1))
@dish
def chahan():
    plate(.0735, (246, 244, 240), (190, 40, 34)); ricebed(.052, .004, (240, 206, 124), .026); f = lambda q: .030 * max(0, 1 - (q / .052) ** 2)
    for k, (c, n, s) in enumerate((((250, 214, 96), 60, (.0042, .0034, .0026)), ((206, 112, 84), 34, (.0034, .0032, .0030)), ((104, 164, 62), 44, (.0026, .0026, .0020)))): [add(rbox('ch%d' % k, *s, mat('chm%d' % k, c, .35, tuple(int(v * .85) for v in c), 90), .5), None, (q * math.cos(a), q * math.sin(a), .0055 + f(q)), (R.uniform(-.6, .6), R.uniform(-.6, .6), R.uniform(0, 3))) for a, q in ((R.uniform(0, 6.3), .048 * math.sqrt(R.random())) for _ in range(n))]
@dish
def miso(): # cutlet on cabbage under dark miso sauce
    plate(.0735, (52, 48, 46)); shreds(-.055, .055, .008, .050, .006, 620, CABB()); [cutlet(-.042 + i * .0178, -.010 + .002 * (i % 2), .0165, -.08) for i in range(6)]; disc(.050, .030, .012, .0115, .004, mat('lem', (250, 222, 70), .35), (.3, .2, 0)); sesame(-.045, .045, -.03, .012, .0285, 60, (240, 226, 190)); ball(-.050, .034, .012, .0085, mat('tom', (214, 40, 30), .15, coat=.6), .03)
@dish
def ebi(): plate(.0735, (246, 242, 230), (120, 60, 30)); shreds(-.050, .050, .012, .052, .006, 560, CABB()); [shrimp(-.004, .006 - .021 * i, .0160 + .0005 * i, .10 - .05 * i, .040) for i in range(3)]; ball(.046, .034, .013, .0120, mat('tar', (250, 244, 214), .4, (236, 228, 190), 160, .7, sss=.2), .2, 5); disc(-.052, .026, .012, .0115, .004, mat('lem', (250, 222, 70), .35), (.3, .2, 0))
@dish
def misodon(): deep((120, 40, 34)); ricebed(.066, .001, h=.007); shreds(-.045, .045, -.045, .045, .010, 320, CABB()); [cutlet(-.036 + i * .0180, .000 + .002 * (i % 2), .0180, .06) for i in range(5)]; halfegg(.0, .046, .0165)
D = {'r_' + k: v for k, v in D.items()}; ONLY = ['r_' + n for n in ONLY]; exec(src[cut_:])
