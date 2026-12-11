"""Exact minimum spanning tree total weight, tuned for speed.

Algorithm: Kruskal.  Edges are never materialised as tuples or packed
keys; instead the three input columns (u, v, w) stay in parallel lists
and an index list is sorted with the weight column as the sort key,
which measured faster than packed-integer keys, (w, u, v) tuples and
heap Prim on practice-scale and synthetic dense/chain/equal-weight
graphs.  Union-find uses path halving plus union by size, and the scan
stops as soon as n - 1 tree edges are taken.  All arithmetic is exact
Python integer arithmetic, so weights near 2**62 and totals past
2**63 are written out in full.
"""

import os


def solve(data):
    # Step 1: read only the header first.  A single vertex is already
    # connected (answer 0) and fewer than n - 1 edges can never connect
    # the graph (answer -1); both skip parsing the edge list entirely.
    nl = data.find(b"\n")
    head = data[:nl].split() if nl >= 0 else data.split()
    n = int(head[0])
    m = int(head[1])
    if n == 1:
        return 0
    if m < n - 1:
        return -1

    # Step 2: parse every integer in one C-level pass, then slice the
    # flat list into the u, v and w columns (also C-level).
    nums = list(map(int, data.split()))
    us = nums[2::3]
    vs = nums[3::3]
    ws = nums[4::3]
    del nums

    # Step 3: sort edge indices by weight.  The key function is the
    # weight list's own __getitem__, so comparisons happen on plain
    # integers without building a tuple or packed key per edge.
    order = list(range(m))
    order.sort(key=ws.__getitem__)

    # Step 4: Kruskal scan with union-find.  Path halving keeps finds
    # near-constant, union by size keeps trees shallow even on a long
    # chain whose edges arrive in path order, and self-loops or repeat
    # edges simply find both ends already in one component.
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for i in order:
        ru = us[i]
        rv = vs[i]
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += ws[i]
            taken += 1
            if taken == need:
                return total
    return -1


def main():
    # Step 5: locate the single input file, solve it, and write the
    # answer next to the same stem in the output directory.  The
    # directories default to the grader's /input and /output and can be
    # overridden by environment variables for local simulation.  The
    # output directory is created if needed and never removed.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    listing = os.listdir(in_dir)
    names = sorted(name for name in listing if name.endswith(".in"))
    name = names[0] if names else sorted(listing)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answer = solve(data)
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, name[:-3] + ".out" if name.endswith(".in") else name + ".out")
    with open(out_path, "wb") as fh:
        fh.write(b"%d\n" % answer)
    os.chmod(out_path, 0o644)


main()
