# A piece of platform with nothing on it: roof, columns, floor and edges only, for everywhere between the shops. Run by stall.py with SHOP=plain (it wants a shop: a crumb under the floor stands for one)
for o_ in ('stall', 'prox'): K.obj(o_).quad((-.005, -.5, .005), X, NZ, .01, .01, (*mid('white'), *mid('white')) if 0 else (.5, .5, .5, .5), 1, 9)
