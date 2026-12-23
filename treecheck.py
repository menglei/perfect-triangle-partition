"""An independent proof by dissection, with exact rational arithmetic.

The code has no dependency on verify.py.  It never constructs global vertices.
"""
import json
from fractions import Fraction as Q
from functools import lru_cache
from math import gcd, lcm
from pathlib import Path


def require(test, message):
    if not test:
        raise ValueError(message)


def integer(x):
    require(x.denominator == 1, 'An expected integer was fractional')
    return int(x)


def check_tree(path):
    templates = json.loads((path/'seeds.json').read_text(encoding='ascii'))
    for item in templates.values():
        boxes = item['tiles']
        S = item['side']
        count = len(boxes)
        require(type(S) is int and S > 0 and count > 1, 'Seed size')
        for i, (x, y, w, h) in enumerate(boxes):
            require(all(type(z) is int for z in (x,y,w,h)), 'Seed type')
            require(0 <= x < x+w <= S and 0 <= y < y+h <= S, 'Seed containment')
            require(count*w*h == S*S, 'Seed area')
            for u, v, a, b in boxes[:i]:
                require(u+a <= x or x+w <= u or y+h <= v or v+b <= y,
                        'Seed overlap')
    # Equal total area, containment and disjoint interiors certify this seed.
    # Each template gives a tiling of the unit square; record just the dimensions.
    @lru_cache(None)
    def template(k, s):
        require(type(s) is int and s >= 0, 'Template id')
        if k == 1:
            require(s == 0, 'Single-tile code')
            return 1, 1, [(1, 1)]
        seed = templates[str(s//4)]
        S, boxes = seed['side'], seed['tiles']
        require(k >= len(boxes), 'Missing template')
        w = h = Q(1)
        dimensions = []
        for t in range(k-len(boxes)):
            j = k-t
            if (s//2 + t) % 2 == 0:
                dimensions.append((w/j, h))
                w *= Q(j-1, j)
            else:
                dimensions.append((w, h/j))
                h *= Q(j-1, j)
        for _, _, a, b in boxes:
            if s % 2:
                a, b = b, a
            dimensions.append((w*a/S, h*b/S))
        require(len(dimensions) == k and all(x*y*k == 1 for x, y in dimensions),
                'Template area')
        dx = lcm(*(x.denominator for x, y in dimensions))
        dy = lcm(*(y.denominator for x, y in dimensions))
        return dx, dy, [(integer(x*dx), integer(y*dy)) for x, y in dimensions]

    area, (a, b, c), rows, instructions = json.loads(
        (path/'triangle.json').read_text(encoding='ascii'))
    require(all(type(x) is int and x > 0 for x in (area, a, b, c)), 'Parameters')
    n = a+b+c
    pending = iter(instructions)
    ends = []
    traps = set()
    scale = 1

    def fill(k, w, h, code):
        nonlocal scale
        require(k >= 1 and min(w, h) > 0 and 2*w*h == area*k, 'Box area')
        if type(code) is int:
            dx, dy, dims = template(k, code)
            unitx, unity = w/dx, h/dy
            scale = lcm(scale, unitx.denominator, unity.denominator)
            ends.append((unitx, unity, dims))
            return
        j, axis, first, second = code
        require(type(j) is int and 0 < j < k and axis in (0, 1), 'Box cut')
        if axis == 0:
            gap = w*j/k
            fill(j, gap, h, first)
            fill(k-j, w-gap, h, second)
        else:
            gap = h*j/k
            fill(j, w, gap, first)
            fill(k-j, w, h-gap, second)

    def walk(w, node):
        nonlocal scale
        p, q, m, *children = node
        require(all(type(x) is int and x > 0 for x in (p, q, m)), 'Node syntax')
        h = Q(p, q)
        v = (area*m/h - h)/2
        require(0 < v <= w, 'Retained trapezoid width')
        scale = lcm(scale, h.denominator, v.denominator)
        if v < w:
            code = next(pending, None)
            require(code is not None, 'Missing box code')
            fill(integer(2*(w-v)*h/area), w-v, h, code)
        if children:
            top, bottom = children
            middle = walk(v, top)
            require(walk(middle, bottom) == v+h, 'Wrong child heights')
        else:
            require(m == 1 and h not in traps, 'Trapezoid count or congruence')
            traps.add(h)
        return w+h

    sectors = [[], [], []]
    for i, w, node in rows:
        require(type(i) is int and i in range(3) and type(w) is int, 'Layer')
        sectors[i].append((w, walk(Q(w), node)))
    sentinel = object()
    require(next(pending, sentinel) is sentinel, 'Too many box codes')
    for runs, height, base in zip(sectors, (a, b, c), (b, c, a)):
        pos = base
        for start, stop in sorted(runs):
            require(start == pos, 'Layers have a gap or overlap')
            pos = stop
        require(pos == base+height, 'Sector height')
    require(sum(traps) == n, 'Wrong net height')
    require(int((path/'scale.txt').read_text(encoding='ascii')) == scale,
            'Recomputed scale differs from scale.txt')
    target = area*scale*scale
    common = 0
    for h in traps:
        leg = integer(h*scale)
        short = integer((Q(target, leg)-leg)/2)
        require(short > 0 and leg*(leg+2*short) == target, 'Trapezoid area')
        common = gcd(common, leg, short)
    seen = set()
    for sx, sy, dimensions in ends:
        dx, dy = integer(scale*sx), integer(scale*sy)
        for p, q in dimensions:
            w, h = dx*p, dy*q
            require(min(w,h) > 0 and 2*w*h == target, 'Parallelogram area')
            small = min(w, h)
            require(small not in seen, 'Congruent parallelograms')
            seen.add(small)
            common = gcd(common, w, h)
    count = len(traps)+len(seen)
    require(count > 1 and target*count == (n*scale)**2, 'Total area')
    return dict(rational_side=n, rational_area=area, pieces=count,
                trapezoids=len(traps), parallelograms=len(seen),
                layers=len(rows), boxes=len(instructions), box_leaves=len(ends),
                side_digits=len(str(n*scale)), edge_gcd=common, scale=scale)


if __name__ == '__main__':
    print(json.dumps(check_tree(Path(__file__).resolve().parent), indent=2))
    print('PASS: seed, exact rational dissection, integrality and noncongruence')

