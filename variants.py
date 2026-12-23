"""Count choices and generate any member of the family in README.md."""
from collections import Counter
from contextlib import nullcontext
from fractions import Fraction
from itertools import zip_longest
from pathlib import Path
import argparse
import json
import runpy

ROOT = Path(__file__).resolve().parent
ORIGINAL = runpy.run_path(str(ROOT/'verify.py'))
check = ORIGINAL['check']
divide = ORIGINAL['divide']


def count_choices(data, seeds):
    unit, abc, rows, boxes = data
    pending = iter(boxes)
    stats = Counter()

    def block(k, code):
        if isinstance(code, list):
            j, axis, first, second = code
            check(0 < j < k and axis in (0, 1), 'Incorrect split')
            stats['split'] += 1
            block(j, first)
            block(k-j, second)
        elif k == 1:
            check(code == 0, 'Singleton')
            stats['singletons'] += 1
        else:
            r = len(seeds[str(code//4)]['tiles'])
            check(k >= r > 1, 'Template')
            stats['strips'] += k-r
            stats['templates'] += 1
            stats['seed_tiles'] += r

    def cut(total, node):
        p, q, kept, *kids = node
        check(0 < kept <= total, 'Area counts')
        if total > kept:
            stats['removed'] += 1
            block(total-kept, next(pending))
        if kids:
            g, f = [Fraction(a, b) for a, b, *_ in kids]
            check(g+f == Fraction(p, q), 'Heights')
            j = kept*g/(g+f) - g*f/unit
            check(j.denominator == 1, 'Fractional population')
            cut(int(j), kids[0])
            cut(kept-int(j), kids[1])
        else:
            check(kept == 1, 'Trapezoid leaf')
            stats['trapezoids'] += 1

    for _, w, root in rows:
        h = Fraction(root[0], root[1])
        k = h*(2*w+h)/unit
        check(k.denominator == 1, 'Row count')
        cut(int(k), root)
    check(next(pending, None) is None, 'Extra box')
    count = stats['seed_tiles'] + stats['strips'] + stats['singletons'] + stats['trapezoids']
    check(count*unit == sum(abc)**2, 'Tile count')
    stats['bits'] = stats['removed'] + stats['split'] + stats['strips'] + 2*stats['templates']
    return dict(stats)


def variant(data, scale, seeds, mask, size):
    """Consume bits from least significant to most significant, in preorder."""
    unit, abc, rows, boxes = data
    a, b, c = [scale*v for v in abc]
    n = a+b+c
    area = unit*scale**2
    pending = iter(boxes)
    pos = 0

    def bit():
        nonlocal pos
        value = (mask >> pos) & 1
        pos += 1
        return value

    # A sequence of flips acts by X=x+offset or X=t-x+offset.
    def poly(x, t, w, h, flare, mirror, offset):
        def xy(u, v):
            u = offset + (v-u if mirror else u)
            y = limit-v
            if sector == 0:
                return u, y
            if sector == 1:
                return y, n-u-y
            return n-u-y, u
        q = (xy(x, t+h), xy(x+w+flare, t+h), xy(x+w, t), xy(x, t))
        return q[::-1] if mirror else q

    def box(x, t, w, h, k, code, mirror, offset):
        if isinstance(code, list):
            j, axis, lo, hi = code
            swap = bit()
            if axis == 0:
                gap = divide(w*j, k)
                u = x+w-gap if swap else x
                v = x if swap else x+gap
                yield from box(u, t, gap, h, j, lo, mirror, offset)
                yield from box(v, t, w-gap, h, k-j, hi, mirror, offset)
            else:
                gap = divide(h*j, k)
                u = t+h-gap if swap else t
                v = t if swap else t+gap
                yield from box(x, u, w, gap, j, lo, mirror, offset)
                yield from box(x, v, w, h-gap, k-j, hi, mirror, offset)
        elif k == 1:
            yield poly(x, t, w, h, 0, mirror, offset)
        else:
            seed = seeds[str(code//4)]
            S, tiles = seed['side'], seed['tiles']
            for j in range(k, len(tiles), -1):
                low = bit()
                if (code//2 + k-j) % 2:
                    r = divide(h, j)
                    h -= r
                    yield poly(x, t if low else t+h, w, r, 0, mirror, offset)
                    if low:
                        t += r
                else:
                    r = divide(w, j)
                    w -= r
                    yield poly(x if low else x+w, t, r, h, 0, mirror, offset)
                    if low:
                        x += r
            flipx, flipt = bit(), bit()
            for u, v, dx, dy in tiles:
                if code % 2:
                    u, v, dx, dy = v, u, dy, dx
                if flipx:
                    u = S-u-dx
                if flipt:
                    v = S-v-dy
                yield poly(x+divide(w*u, S), t+divide(h*v, S),
                           divide(w*dx, S), divide(h*dy, S), 0, mirror, offset)

    def visit(x, t, w, node, mirror, offset):
        p, q, m, *children = node
        h = divide(p*scale, q)
        short = divide(m*area-h*h, 2*h)
        d = w-short
        if d:
            if bit():
                step = 2*x+w-t
                offset += -step if mirror else step
                mirror = not mirror
            k = divide(2*d*h, area)
            yield from box(x, t, d, h, k, next(pending), mirror, offset)
        if children:
            g = yield from visit(x+d, t, short, children[0], mirror, offset)
            f = yield from visit(x+d, t+g, short+g, children[1], mirror, offset)
            check(g+f == h, 'Height mismatch')
        else:
            yield poly(x+d, t, short, h, h, mirror, offset)
        return h

    for sector, start, node in rows:
        limit = (a+b, b+c, c+a)[sector]
        yield from visit(0, start*scale, start*scale, node, False, 0)
    check(pos == size and next(pending, None) is None, 'Choice count')


def signature(quad):
    return sorted(max(abs(x-u), abs(y-v))
                  for (x, y), (u, v) in zip(quad, quad[1:]+quad[:1]))


def main():
    parser = argparse.ArgumentParser(description='Without a mask only count the choices.')
    parser.add_argument('--mask', help='hexadecimal integer, all or alternate')
    parser.add_argument('--export', type=Path, help='create a new JSON Lines vertex file')
    parser.add_argument('--case', type=int, choices=(60690,), default=60690)
    args = parser.parse_args()
    base = ROOT
    data = json.loads((base/'triangle.json').read_text(encoding='ascii'))
    seeds = json.loads((base/'seeds.json').read_text(encoding='ascii'))
    scale = int((base/'scale.txt').read_text(encoding='ascii'))
    stats = count_choices(data, seeds)
    print(json.dumps(stats, indent=2))
    size = stats['bits']
    check(size == 35797, 'Unexpected count')
    print('PASS: 2^'+str(size)+' choices')
    if args.mask is None:
        check(args.export is None, 'Choose a mask for export')
        return
    if args.mask == 'all':
        mask = (1 << size)-1
    elif args.mask == 'alternate':
        mask = int('10'*(size//2)+'1'*(size % 2), 2)
    else:
        mask = int(args.mask, 16)
    check(0 <= mask < 1 << size, 'Mask out of range')
    n = scale*sum(data[1])

    def checked(stream):
        old = ORIGINAL['expand'](data, scale, seeds)
        new = variant(data, scale, seeds, mask, size)
        if stream:
            print(n, file=stream)
        changes = 0
        for i, (p, q) in enumerate(zip_longest(old, new), 1):
            check(p and q and signature(p) == signature(q), 'Tile dimensions changed')
            if set(p) != set(q):
                changes += 1
                if changes == 1:
                    print('First changed tile:', i)
                    print('New axial coordinates divided by D:',
                          ' '.join('('+str(Fraction(x, scale))+', '+str(Fraction(y, scale))+')'
                                   for x, y in q))
            if stream:
                print(json.dumps(q, separators=(',', ':')), file=stream)
            yield q
        check(bool(changes) == bool(mask), 'Wrong change status')
        print('Tiles with changed positions:', changes)

    context = args.export.open('x', encoding='ascii', newline='\n') if args.export else nullcontext()
    with context as stream:
        report = ORIGINAL['verify'](n, checked(stream))
    check(report['pieces'] == args.case and report['area'] == data[0]*scale**2,
          'Unexpected geometry')
    print('PASS: variant covers the triangle with the same', args.case, 'tile shapes')


if __name__ == '__main__':
    main()
