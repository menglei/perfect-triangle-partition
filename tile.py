"""Print one tile in the vertex stream. The first tile is 1."""
from pathlib import Path
from fractions import Fraction
from itertools import islice
import argparse
import json
import runpy

def inspect_tile(number, integer=False):
    base = Path(__file__).resolve().parent
    # This utility deliberately shares the expander in verify.py.
    expansion = runpy.run_path(str(base/'verify.py'))['expand']
    data = json.loads((base/'triangle.json').read_text(encoding='ascii'))
    scale = int((base/'scale.txt').read_text(encoding='ascii'))
    seeds = json.loads((base/'seeds.json').read_text(encoding='ascii'))
    area, parameters, rows, recipes = data
    n = sum(parameters)
    if number < 1 or number > n*n//area:
        raise ValueError('Tile index outside the drawing')
    quads = expansion(data, scale, seeds)
    v = next(islice(quads,number-1,number))
    def length(p,q):
        return max(abs(p[0]-q[0]),abs(p[1]-q[1]))
    sides = [length(p,v[(j+1)%4]) for j,p in enumerate(v)]
    signed = sum(v[j-1][0]*p[1]-v[j-1][1]*p[0] for j,p in enumerate(v))
    if signed != area*scale**2:
        raise ArithmeticError('Unexpected area')
    parallelogram = all(v[0][i]+v[2][i] == v[1][i]+v[3][i] for i in range(2))
    unit = 1 if integer else scale
    def fmt(z):return str(Fraction(z,unit))
    print('Tile',number,'of',n*n//area)
    print('Parallelogram' if parallelogram else 'Trapezoid')
    print('Outer side',fmt(n*scale))
    print('Axial vertices, counterclockwise')
    for x,y in v:
        print('  ('+fmt(x)+', '+fmt(y)+')')
    print('Cyclic side lengths',', '.join(map(fmt,sides)))
    print('Normalized area',Fraction(signed,unit*unit))

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('number',type=int)
    p.add_argument('--integer',action='store_true',help='Print the scaled integer coordinates')
    args=p.parse_args()
    inspect_tile(args.number,args.integer)
