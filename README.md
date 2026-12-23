# A perfect equilateral triangle with 41,160 pieces

[中文说明与证明](README.zh-CN.md) · [Cutting plan](triangle.json) · [Expected output](results.txt) · [Original 60,690-piece construction](https://github.com/menglei/perfect-triangle-partition/tree/821d8176f6ea5b1fe005d5765ffc646a7c3b2433)

**An equilateral triangle on the triangular lattice can be tiled by 41,160 convex polyiamonds of equal area, no two congruent even under reflection.** The pieces are 311 proper isosceles trapezoids and 40,849 parallelograms. A long edge may meet several shorter edges.

This construction uses **19,530 fewer pieces** than our first example. It gives an upper bound on the minimum number of pieces. The minimum remains open.

|Construction|Proper trapezoids|Parallelograms|Total pieces|Digits in the integer side length|
|---|---:|---:|---:|---:|
|[First version](https://github.com/menglei/perfect-triangle-partition/tree/821d8176f6ea5b1fe005d5765ffc646a7c3b2433)|389|60,301|60,690|139|
|[This version](triangle.json)|311|40,849|41,160|82|

Érika Roldán's team [reported an independent reconstruction of the first version](https://github.com/ErikaRoldanRoa/sophie-taeuber-arp-problem/blob/3e2e21d8057becd746e222fc54b5e0668fdb3983/README.md#L161-L166). That check applies only to the 60,690-piece example. The new construction has passed both checks below in this project. Independent verification is welcome.

## Reproduce the result

Download this revision, unpack it and run the following commands in the repository root with Python 3.10 or later. All checks use the standard library and exact arithmetic. They require no search, network access or external solver.

```sh
python -I -S -B treecheck.py
python -I -S -B verify.py
python -I -S -B selftest.py
```

The first program verifies the rational dissection. The second constructs the integer vertices and then checks the polygons using only those vertices and the outer side length. Both should report 41,160 pieces and print `PASS`. The last program should reject five defective examples, including a translation of just one tile by one lattice step.

The three certificate files are [triangle.json](triangle.json), [seeds.json](seeds.json) and [scale.txt](scale.txt). The cutting plan has SHA-256 `657222bef2cbfdc4e9c1df19714b3ee4be43d491c7e31cae1844e8db3e4f3ed3`. The [manifest](SHA256SUMS.txt) covers all the other files in this revision.

To check the polygons separately, export the complete vertex list to a new file. The first line gives the integer side length. Each subsequent line gives four counterclockwise vertices in axial coordinates. The second command reads only the export.

```sh
python -I -S -B verify.py --export tiles.jsonl
python -I -S -B verify.py --from-vertices tiles.jsonl
```

## How the count drops

Represent the point $(x,y)$ by $(x+y/2,\sqrt{3}y/2)$ in the Euclidean plane. Normalize area so a unit equilateral triangle has area one. We first work with rational coordinates. Keep two arm lengths at 840 and 1,050, shorten the third from 1,680 to 1,050, and use a new cutting plan. Thus

$$
(a,b,c)=(840,1050,1050),\qquad n=a+b+c=2940,\qquad A=210.
$$

The count is $2940^2/210=41160$. The actual lattice side is $2940D$ and each tile contains $210D^2$ unit triangles, with $D$ given in [scale.txt](scale.txt). The greatest common divisor of all tile edge lengths is 1.

Join $(b,a)$ to $(0,a)$, $(b,n-b)$ and $(a+b,0)$. Inside the triangle $x,y\geq0$, $x+y\leq n$, this gives three sectors.

|Sector|Additional inequalities|Short base $B$|Leg $H$|Pieces|
|---|---|---:|---:|---:|
|A|$y\leq a$ and $x+y\leq a+b$|1,050|840|11,760|
|B|$x\leq b$ and $y\geq a$|1,050|1,050|15,750|
|C|$x\geq b$ and $x+y\geq a+b$|840|1,050|13,650|

The inequalities cover the triangle with disjoint interiors. Each sector is a trapezoid of area $H(2B+H)$. In local coordinates take $B\leq t\leq B+H$, $0\leq u\leq t$ and set $v=B+H-t$. Map $(u,v)$ to $(u,v)$, $(v,n-u-v)$ or $(n-u-v,u)$ for A, B or C. These cyclic permutations of barycentric coordinates preserve lengths.

### Reading the certificate

The top-level array in `triangle.json` contains $A$, the three arm lengths, [ten layers](LAYERS.md) and a list of parallelogram recipes. Each layer gives a zero-based sector number, its initial width and a tree. Read the layers in file order.

1. A node `[p,q,m]` or `[p,q,m,first,second]` acts on a trapezoid with short base $w$ and leg $h=p/q$. Keep the rightmost trapezoid with short base $s=(mA/h-h)/2$. The checker requires $0<s\leq w$. Its area is $h(2s+h)=mA$.
2. If $s<w$, use the next recipe for the parallelogram of width $w-s$ and leg $h$ on the left. Its area is $2(w-s)h$, a positive integer multiple of $A$. A leaf requires $m=1$. Otherwise the children divide the kept trapezoid parallel to its bases. Their legs $g,f$ sum to $h$ and their short bases are $s,s+g$. Process the first child before the second.
3. In the $(u,t)$ plane each removed parallelogram is a rectangle. For $r$ pieces, `[j,axis,lo,hi]` splits the indicated coordinate interval in the ratio $j:(r-j)$, with axis 0 for $u$ and 1 for $t$. Recurse on the low part first. The single-piece code is 0.
4. For $r>1$ an integer code $z$ selects template $\lfloor z/4\rfloor$ with $l$ rectangles. For $i=r,r-1,\ldots,l+1$ strip off the upper $1/i$ fraction of one coordinate interval, starting on axis $\lfloor z/2\rfloor\bmod 2$ and alternating axes. Each strip has area $A$. Scale the template to fill the remaining rectangle, interchanging its axes first if $z$ is odd.

The checker verifies template containment, disjoint interiors and equal areas summing to the square. The cuts therefore tile each layer. The layer intervals cover each sector exactly. Clearing all denominators gives lattice vertices. All edges follow grid lines, so each polygon consists of whole unit triangles. Any two of their interior points can be joined inside the convex polygon along a path avoiding lattice vertices. This gives connectivity through whole unit edges.

### Check a seam by hand

Run `python -I -S -B tile.py 12337` and repeat for 12456. Divide lengths by $D$.

|Piece|Short base|Long base|Leg|Area before dilation|
|---|---:|---:|---:|---:|
|12,337|3071/136|3649/136|17/4|$(17/4)(3071/136+3649/136)=210$|
|12,456|29/2|41/2|6|$6(29/2+41/2)=210$|

The shared segment runs from $(1002,840)$ to $(1002,1709/2)$. Its length is $29/2$. It is the entire short base of piece 12,456 and only part of the long base of piece 12,337.

## Why the checks suffice

The 311 proper trapezoids have distinct leg lengths and exactly one pair of parallel sides. The 40,849 parallelograms have distinct shorter side lengths and two pairs of parallel sides. These facts distinguish all pieces. The vertex checker also finds **41,160 distinct sorted quadruples of side lengths**. Congruence would preserve that quadruple, even under reflection.

The vertex checker tests integer coordinates, grid directions, containment, four strict left turns and positive equal areas. The determinant of the two diagonals gives the normalized signed area. To test coverage it adds every oriented tile boundary and subtracts the oriented outer triangle. For each lattice axis it records $+1$ at an edge's start and $-1$ at its end, reversing signs for the outer triangle. All events cancel.

Indeed, on each supporting line the running sum of these events is the signed edge multiplicity between consecutive endpoints. Thus cancellation works even at T-junctions. Intersect the boundaries with a generic ray from any point off the edges, avoiding vertices and crossings. The signed crossing count shows that the sum of the tile indicators equals the triangle indicator there. Any interior overlap or uncovered interior region would violate this on an open set. The finite union is closed, so it covers the boundary too.

The same tiles admit at least $2^{9820}$ inequivalent arrangements. There are 587 choices of which side to remove a parallelogram from, 446 binary splits whose parts can be exchanged, 6,751 strips that can be taken from either end and 1,018 template placements with two independent reversals each. See the [argument for distinctness](README.zh-CN.md). Run `python -I -S -B variants.py --mask alternate` to check one example. The count follows from the argument, with only selected masks tested.

## Provenance and status

This is the equilateral-triangle question described in [Érika Roldán's project](https://github.com/ErikaRoldanRoa/sophie-taeuber-arp-problem/tree/40de2420840ffd44989e68383ba544c375851cf0#since-the-paper) and [Freeman Slaughter's polygon notes](https://github.com/FreemanSlaughter/perfect-mondrian/tree/474bbbab78bb62546f3905c483e91a5e4a085661/polygon-partitions). Roldán's [original paper](https://arxiv.org/abs/2612.12915) studies a regular hexagon.

The triangular cutting plan was found by computational search in this project. The square templates and strip method draw on [Victor Tao and contributors' perfect Mondrian work](https://github.com/platers/mondrian-problem/tree/9d2c7c69972b861fa1f1e8fc67d01ccae348d052/perfect). The [template indices](TEMPLATES.md) and [original MIT notice](LICENSE-seed.txt) are included.

OpenAI Codex was used extensively in the search, construction, verification code and exposition. The two programs use different mathematical checks and were developed within this project. This version has not been peer reviewed.
