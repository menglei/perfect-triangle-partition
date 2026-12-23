"""Construct all global vertices from a plan.  All lengths are scaled integers."""
from pathlib import Path
from collections import Counter
import json
import sys


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def divide(a, b):
    q, r = divmod(a, b)
    check(r == 0, 'Nonintegral lattice coordinate or tile count')
    return q


def numbers(item):
    if type(item) == list:
        for x in item:
            numbers(x)
    else:
        check(type(item) == int, 'Expected integer or array')


def expand(data, scale, seed):
    """Yield counterclockwise polygons in the global axial frame."""
    numbers(data)
    unit, abc, rows, instructions = data
    check(type(scale) == int and scale > 0 and unit > 0, 'Invalid unit')
    a, b, c = [x * scale for x in abc]
    check(min(a, b, c) > 0, 'Invalid sector size')
    n = a + b + c
    area = unit * scale * scale
    queue = iter(instructions)

    def box(x, t, w, h, k, recipe):
        if type(recipe) == list:
            j, axis, left, right = recipe
            check(axis in (0, 1) and 0 < j < k, 'Invalid box division')
            if axis == 0:
                gap = divide(w * j, k)
                yield from box(x, t, gap, h, j, left)
                yield from box(x + gap, t, w - gap, h, k - j, right)
            else:
                gap = divide(h * j, k)
                yield from box(x, t, w, gap, j, left)
                yield from box(x, t + gap, w, h - gap, k - j, right)
        elif k == 1 and recipe == 0:
            yield polygon(x, t, w, h, 0)
        else:
            check(recipe >= 0, 'Invalid template')
            pattern = seed[str(recipe//4)]
            S, boxes = pattern['side'], pattern['tiles']
            check(type(S) is int and S > 0 and k >= len(boxes) > 1, 'Template size')
            for j in range(k, len(boxes), -1):
                if (recipe // 2 + k - j) % 2:
                    strip = divide(h, j)
                    h -= strip
                    yield polygon(x, t + h, w, strip, 0)
                else:
                    strip = divide(w, j)
                    w -= strip
                    yield polygon(x + w, t, strip, h, 0)
            for x0, y0, dx, dy in boxes:
                numbers([x0, y0, dx, dy])
                if recipe % 2:
                    x0, y0, dx, dy = y0, x0, dy, dx
                u, v = divide(x0 * w, S), divide(y0 * h, S)
                p, q = divide(dx * w, S), divide(dy * h, S)
                yield polygon(x + u, t + v, p, q, 0)

    def level(x, t, w, record):
        p, q, count, *children = record
        check(min(p, q, count) > 0, 'Invalid node')
        h = divide(p * scale, q)
        keep = divide(count * area - h * h, 2 * h)
        check(0 < keep <= w, 'Invalid retained width')
        d = w - keep
        if d:
            num = divide(2*d*h, area)
            rec = next(queue, None)
            check(rec is not None, 'Missing box instruction')
            yield from box(x, t, d, h, num, rec)
        if children:
            first, second = children
            delta = yield from level(x+d, t, keep, first)
            last = yield from level(x+d, t+delta, keep+delta, second)
            check(delta + last == h, 'Child heights do not match')
        else:
            check(count == 1, 'Invalid trapezoid leaf')
            yield polygon(x+d, t, keep, h, h)
        return h

    for i, start, node in rows:
        check(i in (0, 1, 2), 'Invalid sector')
        limit = (a + b, b + c, c + a)[i]

        def point(x, t):
            y = limit - t
            if i == 0:
                return (x, y)
            if i == 1:
                return (y, n - x - y)
            return (n - x - y, x)

        def polygon(x, t, w, h, flare):
            return (point(x, t+h), point(x+w+flare, t+h),
                    point(x+w, t), point(x, t))

        yield from level(0, start*scale, start*scale, node)
    check(next(queue, None) is None, 'Unused box instructions')


def verify(n, polygons, verbose=False):
    """Read vertices alone. No seed, plan, subdivision, or area input."""
    check(type(n) == int and n > 0, 'Invalid outer side')
    events = {}
    shapes = set()
    stats = Counter()
    area = None
    gcd = 0
    from math import gcd as common

    def event(axis, point, value):
        key = (axis, tuple(point))
        s = events.get(key, 0) + value
        if s:
            events[key] = s
        else:
            del events[key]

    def segment(p, q, sign):
        a = q[0] - p[0]
        b = q[1] - p[1]
        if a == 0 and b != 0:
            axis = 0
        elif a != 0 and b == 0:
            axis = 1
        elif a != 0 and a == -b:
            axis = 2
        else:
            raise ValueError('Zero length or off-grid edge')
        event(axis, p, sign)
        event(axis, q, -sign)
        return abs(a or b), axis

    outer = [(0, 0), (n, 0), (0, n)]
    for i in range(3):
        segment(outer[i-1], outer[i], -1)

    for num, quad in enumerate(polygons, 1):
        check(len(quad) == 4, 'Expected four vertices')
        lengths = []
        directions = set()
        for i, (x, y) in enumerate(quad):
            check(type(x) == type(y) == int and min(x, y) >= 0 and x+y <= n,
                  'Noninteger point or point outside triangle')
            length, axis = segment(quad[i-1], quad[i], 1)
            lengths.append(length)
            directions.add(axis)
            if gcd != 1:
                gcd = common(gcd, length)
        # Strict left turns: on the three lattice axes the determinant
        # sign is determined by the signs of displacement components.
        def direction(p, q):
            return tuple((b > a) - (b < a) for a, b in zip(p, q))
        turns = [direction(quad[i-1], quad[i]) for i in range(4)]
        for i, (u,v) in enumerate(turns):
            r, s = turns[i-1]
            check(r*v > s*u, 'Non-convex or incorrectly oriented quadrilateral')
        # Signed twice area equals the determinant of the diagonals.
        (x0,y0), (x1,y1), (x2,y2), (x3,y3) = quad
        d = (x2-x0)*(y3-y1) - (x3-x1)*(y2-y0)
        if area is None:
            area = d
        check(d == area and d > 0, 'Nonpositive or unequal area')
        shape = tuple(sorted(lengths))
        check(shape not in shapes, 'Repeated side multiset')
        shapes.add(shape)
        stats[len(directions)] += 1
        if verbose and num % 100000 == 0:
            print('processed', num, 'open events', len(events), flush=True)
    check(len(shapes) > 1, 'Trivial partition')
    check(len(shapes)*area == n*n, 'Area does not sum to canvas')
    check(not events, 'Unmatched oriented boundary')
    return dict(side=n, area=area, pieces=len(shapes), trapezoids=stats[3],
                parallelograms=stats[2], unmatched_events=len(events), edge_gcd=gcd)


def main():
    import argparse
    from contextlib import nullcontext
    base = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--from-vertices', type=Path, metavar='FILE',
                        help='check an exported JSON Lines file, ignoring all other data')
    parser.add_argument('--export', type=Path, metavar='FILE',
                        help='also write vertices as JSON Lines (large, creates a new file)')
    parser.add_argument('--verbose', action='store_true')
    args = parser.parse_args()
    if args.from_vertices:
        check(not args.export, 'Choose either input or output')
        with args.from_vertices.open(encoding='ascii') as f:
            n = json.loads(next(f))
            report = verify(n, (json.loads(line) for line in f), args.verbose)
    else:
        plan = json.loads((base/'triangle.json').read_text(encoding='ascii'))
        scale = int((base/'scale.txt').read_text(encoding='ascii'))
        seed = json.loads((base/'seeds.json').read_text(encoding='ascii'))
        n = sum(plan[1])*scale
        quads = expand(plan, scale, seed)
        def emit(stream, source):
            print(n, file=stream)
            for quad in source:
                print(json.dumps(quad, separators=(',', ':')), file=stream)
                yield quad
        with (args.export.open('x', encoding='ascii', newline='\n')
              if args.export else nullcontext()) as stream:
            report = verify(n, emit(stream, quads) if stream else quads, args.verbose)
        check(report['area'] == plan[0]*scale**2, 'Declared area is incorrect')
    print('PASS: vertices, direction, convexity, containment, area, distinct shapes, coverage')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
