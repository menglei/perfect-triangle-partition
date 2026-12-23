# A perfect partition of an equilateral triangle

[中文说明与证明](README.zh-CN.md) · [Exact cutting plan](triangle.json) · [Expected output](results.txt) · [Template credits](TEMPLATES.md)

**An equilateral triangle on the triangular lattice admits a partition into 60,690 pairwise non-congruent convex polyiamonds of equal area.** Every piece is a quadrilateral. There are 389 proper isosceles trapezoids and 60,301 parallelograms. Reflections count as congruences. A long edge may meet several shorter edges.

This gives an affirmative answer for the **equilateral triangular canvas** mentioned in [Érika Roldán's project update](https://github.com/ErikaRoldanRoa/sophie-taeuber-arp-problem/tree/40de2420840ffd44989e68383ba544c375851cf0#since-the-paper) and [Freeman Slaughter's polygon notes](https://github.com/FreemanSlaughter/perfect-mondrian/tree/474bbbab78bb62546f3905c483e91a5e4a085661/polygon-partitions). Roldán's [original paper](https://arxiv.org/abs/2612.12915) studies the regular hexagon.

## Reproduce the result

Download this repository, unpack it, and run these commands in its root with Python 3.10 or later. Both verifiers use only the standard library and exact arithmetic. No search, network access or solver is needed.

```sh
python -I -S -B treecheck.py
python -I -S -B verify.py
python -I -S -B selftest.py
```

The first program checks every cut with rational arithmetic. The second builds integer vertices, then checks the polygons using only the outer side and their vertices. Both must report 60,690 pieces and print `PASS`. The last program must reject all five damaged examples, including a translation of just one piece by one lattice step.

The certificate consists of [triangle.json](triangle.json), [seeds.json](seeds.json) and [scale.txt](scale.txt). The SHA-256 of the cutting plan is `e81482222bee17144726d4ca391a0a6df84077190248335cc3adb31658bb7388`. [Checksums](SHA256SUMS.txt) cover the distribution.

To check the geometry separately, export the polygons once. The first line is the integer side length and each remaining line is a quadrilateral in counterclockwise axial coordinates. The second command needs only the exported file and `verify.py`.

```sh
python -I -S -B verify.py --export tiles.jsonl
python -I -S -B verify.py --from-vertices tiles.jsonl
```

## The construction

Use axial coordinates $(x,y)$ for the Euclidean point $(x+y/2,\sqrt{3}y/2)$. A unit equilateral triangle has area one in our normalization. First work over the rationals. Set

$$
(a,b,c)=(840,1050,1680),\qquad n=a+b+c=3570,\qquad A=210.
$$

The total area is $3570^2=60690\cdot210$. The actual lattice side is $3570D$, where $D$ is the integer in [scale.txt](scale.txt). The area of each final piece is $210D^2$ unit triangles.

Join $(b,a)$ to $(0,a)$, $(b,n-b)$ and $(a+b,0)$. Inside the triangle $x,y\geq0$, $x+y\leq n$, the three resulting sectors are as follows.

|Sector|Additional inequalities|Short base $B$|Leg $H$|Pieces|
|---|---|---:|---:|---:|
|A|$y\leq a$ and $x+y\leq a+b$|1,050|840|11,760|
|B|$x\leq b$ and $y\geq a$|1,680|1,050|22,050|
|C|$x\geq b$ and $x+y\geq a+b$|840|1,680|26,880|

The inequalities cover the triangle with disjoint interiors. Each sector is a trapezoid of area $H(2B+H)$. In local coordinates take $B\leq t\leq B+H$, $0\leq u\leq t$, and put $v=B+H-t$. Map $(u,v)$ to $(u,v)$, $(v,n-u-v)$ or $(n-u-v,u)$ for A, B or C. These cyclic permutations of barycentric coordinates preserve lengths.

### Reading the certificate

The top-level array in `triangle.json` contains $A$, the three parameters, [14 layers](LAYERS.md), and a list of parallelogram recipes. Each layer gives a zero-based sector, its initial width, and a tree. Read layers in file order.

* A node `[p,q,m]` or `[p,q,m,first,second]` acts on a trapezoid with short base $w$ and leg $h=p/q$. Keep the rightmost trapezoid with short base $s=(mA/h-h)/2$. The checker requires $0<s\leq w$. Its area is $h(2s+h)=mA$.
* If $s<w$, take the next recipe for the parallelogram of width $w-s$ and leg $h$ on the left. Its area is $2(w-s)h$, a positive integral multiple of $A$. A leaf requires $m=1$. Otherwise the children divide the kept trapezoid parallel to its bases. Their legs $g,f$ sum to $h$ and their short bases are $s,s+g$. Process the first child before the second.
* In the $(u,t)$ plane each removed parallelogram is a rectangle. For $r$ pieces, `[j,axis,lo,hi]` splits the indicated coordinate interval in the ratio $j:(r-j)$, with axis 0 for $u$ and 1 for $t$. Recurse on the low part first. The single-piece code is 0.
* For $r>1$ an integer code $z$ selects template $\lfloor z/4\rfloor$ with $l$ rectangles. For $i=r,r-1,\ldots,l+1$ strip off the upper $1/i$ fraction of one coordinate interval, starting on axis $\lfloor z/2\rfloor\bmod 2$ and alternating axes. Each strip has area $A$. Scale the template to fill the remaining rectangle, interchanging its axes first if $z$ is odd.

The checker verifies all templates by containment, pairwise disjoint interiors, and equal areas summing to the square. The recursive operations therefore tile each layer. The layer intervals cover each sector exactly. Clearing all denominators gives lattice vertices. Edges run along grid lines, so each polygon is a union of whole unit triangles. Convexity implies edge connectivity by joining interior points with a path through the interior avoiding lattice vertices.

### A seam that can be checked by hand

Run `python -I -S -B tile.py 3337` and repeat for 3338. Lengths in the table have been divided by $D$.

|Piece|Short base|Long base|Leg|Area before dilation|
|---|---:|---:|---:|---:|
|3337|23/2|37/2|7|$7(23/2+37/2)=210$|
|3338|67/2|73/2|3|$3(67/2+73/2)=210$|

The shared segment goes from $(2283/2,730)$ to $(1160,730)$. Its length is $37/2$. This is the entire long base of 3337 and part of the short base of 3338.

## Why the checks suffice

The 389 trapezoids have distinct leg lengths. Each has exactly one pair of parallel sides. The 60,301 parallelograms have distinct shorter side lengths and two pairs of parallel sides. This proves pairwise non-congruence within and across both families. The vertex checker also finds **60,690 distinct sorted quadruples of side lengths**, an independent sufficient test even when flips are allowed.

The vertex checker tests lattice directions, containment, strict left turns and positive equal area. The determinant of the two diagonals is the normalized oriented area in axial coordinates. To test coverage it adds every oriented polygon boundary and subtracts the oriented outer triangle. For each lattice axis it records $+1$ at an edge's start and $-1$ at its end, reversing signs for the outer triangle. Every event cancels.

Indeed, on each supporting line the running sum of these events is the signed edge multiplicity between consecutive endpoints. Thus cancellation works even at T-junctions. Intersect with a generic ray from any point off the edges, avoiding vertices and crossings. The signed crossing count proves that the sum of the polygon indicators equals the triangle indicator there. Any interior overlap or uncovered interior region would violate this on an open set. The finite union is closed, so the boundary is covered as well.

The same pieces admit at least $2^{35797}$ inequivalent arrangements. See the [choice argument in Chinese](README.zh-CN.md) and run `python -I -S -B variants.py --mask alternate` to check one example.

## Provenance and status

The triangular cutting plan was found by computational search in this project. The square templates and strip method draw on [Victor Tao and contributors' perfect Mondrian work](https://github.com/platers/mondrian-problem/tree/9d2c7c69972b861fa1f1e8fc67d01ccae348d052/perfect). [Template indices](TEMPLATES.md) and the [original MIT notice](LICENSE-seed.txt) are included. Freeman Slaughter's work on transferring rectangle partitions to the triangular lattice provided important context.

This is a computational construction shared for independent verification. OpenAI Codex was used extensively to develop the construction, search, verification programs and exposition. The two checks use different mathematical tests and were developed in the same project. External review is welcome. No claim of optimality or priority is made.
