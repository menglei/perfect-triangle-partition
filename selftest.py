"""Five negative controls. No input files are edited."""
import json
import runpy
from itertools import chain
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    geometry = runpy.run_path(str(root/'verify.py'))
    plan = json.loads((root/'triangle.json').read_text(encoding='ascii'))
    seeds = json.loads((root/'seeds.json').read_text(encoding='ascii'))
    scale = int((root/'scale.txt').read_text(encoding='ascii'))
    n = scale*sum(plan[1])
    stream = geometry['expand'](plan, scale, seeds)
    first, second = next(stream), next(stream)

    def reject(quads, expected):
        try:
            geometry['verify'](n, quads)
        except ValueError as exc:
            if str(exc) != expected:
                raise
            print('REJECTED:', exc)
            return
        raise ArithmeticError('Invalid control was accepted')

    reject([first, first], 'Repeated side multiset')
    reject([first[::-1], second], 'Non-convex or incorrectly oriented quadrilateral')
    reject([first, [(0,0),(1,0),(1,1),(0,1)]], 'Nonpositive or unequal area')
    reject([first, [(x+n,y) for x,y in second]], 'Noninteger point or point outside triangle')
    # Preserve every shape, orientation, area and lattice direction. Move just
    # the second tile by one lattice step, still entirely inside the triangle.
    for dx, dy in ((1,0), (0,1), (-1,0), (0,-1), (-1,1), (1,-1)):
        alt = [(x+dx, y+dy) for x,y in second]
        if all(x >= 0 and y >= 0 and x+y <= n for x,y in alt):
            break
    else:
        raise ArithmeticError('No admissible shift')
    print('Second tile was translated by', (dx,dy))
    reject(chain((first, alt), stream), 'Unmatched oriented boundary')
    print('PASS: five deliberate defects were detected')


if __name__ == '__main__':
    main()
