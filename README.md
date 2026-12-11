# Minimum Spanning Tree Blitz: Fastest Solver Wins

[![make.fun competition](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/ovokai/mst-blitz-20261211/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/ovokai/mst-blitz-20261211/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Exact minimum spanning tree total weight for one undirected graph, in
pure Python 3 standard library. The program reads the single
`/input/<id>.in` file and writes the answer (one exact integer, or -1
when the graph is disconnected) to `/output/<id>.out`.

## Algorithm

Kruskal with a representation chosen by measurement:

1. The header is parsed first: one vertex answers 0 and fewer than
   n - 1 edges answers -1, both without parsing the edge list.
2. All integers are parsed in one C-level pass
   (`list(map(int, data.split()))`) and sliced into parallel u, v, w
   columns.
3. Edge indices are sorted by weight using the weight column's own
   `__getitem__` as the sort key — no tuple or packed key is built per
   edge.
4. The Kruskal scan uses union-find with path halving and union by
   size, stopping as soon as n - 1 tree edges are taken. Self-loops
   and repeated edges need no special casing, and all arithmetic is
   exact Python integers, so weights near 2^62 and totals past 2^63
   come out in full.

## Measured comparison

Best-of-7 in-process times on this machine (Python 3.12 locally; the
grader runs 3.13) for the kit practice test (17,600 vertices, 50,600
edges) and synthetic graphs at hidden-test scale (dense 390-vertex
complete graph plus repeats, 49,800-vertex chain, 49,800-vertex
two-component disconnected graph, 27,720-vertex equal-weight 1/2/3
graph, 39,600-vertex star):

| approach | practice | dense | chain | disconnected | equal weights | star |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| index-sort Kruskal (shipped) | 78–93 ms | 76–86 ms | 101–130 ms | 102–125 ms | 77–83 ms | 84–102 ms |
| packed-key Kruskal (`w<<32\|u<<16\|v`) | 93 ms | 94–96 ms | 126–127 ms | 119–120 ms | 133–134 ms | 103–109 ms |
| tuple-sort Kruskal (`(w, u, v)`) | 90 ms | 139 ms | 158 ms | 148 ms | 211 ms | 134 ms |
| heap Prim | 198 ms | 152 ms | 254 ms | 186 ms | 366 ms | 263 ms |

The shipped index-sort variant had the lowest total across all six
datasets. End to end as a subprocess (interpreter start included) the
practice test took about 111 ms best-of-5 locally.

## Verification

- All 7 kit examples reproduce the reference outputs byte for byte,
  including the practice answer 16852277187083699135348.
- 600 random small graphs (self-loops, repeated edges, equal weights,
  disconnected graphs, weights at 2^53–2^54 and 2^62 - 1) were
  cross-checked against an independent heap-Prim implementation; all
  matched.
- Local sandbox simulation (temporary input/output directories via
  `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR`, working directory `/`)
  run twice produced identical output. The defaults remain `/input`
  and `/output`; the output directory is created if needed, never
  removed, and the answer file is chmodded 0644.
