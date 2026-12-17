#!/usr/bin/env python3
"""Futoshiki Blitz solver.

Reads a batch of Futoshiki puzzles from /input/<id>.in (or
$MAKEFUN_INPUT_DIR) and writes solved grids to /output/<id>.out (or
$MAKEFUN_OUTPUT_DIR).  With no input files present it falls back to
reading the batch from stdin and writing the grids to stdout, which
is how the brief's sample command works locally.

Solver: candidate bitmask per cell, queue-driven propagation
(singleton values leave their row/column; each inequality trims the
smaller cell below the larger cell's maximum and the larger cell
above the smaller cell's minimum, so bounds travel through chains
of empty cells), then MRV branching on the cell with fewest
candidates.
"""
import os
import sys


def propagate(dom, peers, lt, gt, full, stack):
    """Propagate domain reductions.  `stack` holds cells whose domain
    just shrank.  Returns False on contradiction."""
    inq = bytearray(len(dom))
    for c in stack:
        inq[c] = 1
    while stack:
        x = stack.pop()
        inq[x] = 0
        dx = dom[x]
        if dx == 0:
            return False
        # Singleton: its value leaves the whole row and column.
        if dx & (dx - 1) == 0:
            ndx = ~dx
            for p in peers[x]:
                dp = dom[p]
                if dp & dx:
                    dp &= ndx
                    if dp == 0:
                        return False
                    dom[p] = dp
                    if not inq[p]:
                        inq[p] = 1
                        stack.append(p)
        # Inequality bounds through empty cells: x < y forces
        # y > min(x); z < x forces z < max(x).
        lo = (dx & -dx).bit_length()  # smallest candidate value
        keep = full & ~((1 << lo) - 1)  # values > lo
        for y in lt[x]:
            dy = dom[y]
            ndy = dy & keep
            if ndy != dy:
                if ndy == 0:
                    return False
                dom[y] = ndy
                if not inq[y]:
                    inq[y] = 1
                    stack.append(y)
        hi = dx.bit_length()  # largest candidate value
        keep = (1 << (hi - 1)) - 1  # values < hi
        for z in gt[x]:
            dz = dom[z]
            ndz = dz & keep
            if ndz != dz:
                if ndz == 0:
                    return False
                dom[z] = ndz
                if not inq[z]:
                    inq[z] = 1
                    stack.append(z)
    return True


def search(dom, peers, lt, gt, full):
    """MRV search over propagated domains; returns solved domains
    or None."""
    # Pick the undecided cell with the fewest candidates.
    best = -1
    best_n = 99
    for i, d in enumerate(dom):
        n = d.bit_count()
        if 1 < n < best_n:
            best_n = n
            best = i
            if n == 2:
                break
    if best < 0:
        return dom
    d = dom[best]
    while d:
        bit = d & -d
        d ^= bit
        nd = dom[:]
        nd[best] = bit
        if propagate(nd, peers, lt, gt, full, [best]):
            r = search(nd, peers, lt, gt, full)
            if r is not None:
                return r
    return None


_PEERS = {}


def peers_for(n):
    """Row/column peer lists depend only on N; batches repeat sizes,
    so build them once per size instead of once per puzzle."""
    peers = _PEERS.get(n)
    if peers is None:
        peers = []
        for r in range(n):
            for c in range(n):
                ps = [r * n + cc for cc in range(n) if cc != c]
                ps += [rr * n + c for rr in range(n) if rr != r]
                peers.append(ps)
        _PEERS[n] = peers
    return peers


def solve_puzzle(n, givens, ineq):
    cells = n * n
    full = (1 << n) - 1
    peers = peers_for(n)
    lt = [[] for _ in range(cells)]  # lt[x]: cells that must exceed x
    gt = [[] for _ in range(cells)]  # gt[x]: cells that must be below x
    for a, b in ineq:
        lt[a].append(b)
        gt[b].append(a)
    dom = [full] * cells
    # Seed propagation only with cells that can push something out:
    # givens (singletons) and inequality endpoints (bounds).  A plain
    # empty cell with a full domain propagates nothing until some
    # other cell shrinks it, at which point it is queued anyway.
    seed = []
    seen = bytearray(cells)
    for i, v in enumerate(givens):
        if v:
            dom[i] = 1 << (v - 1)
            seed.append(i)
            seen[i] = 1
    for a, b in ineq:
        if not seen[a]:
            seen[a] = 1
            seed.append(a)
        if not seen[b]:
            seen[b] = 1
            seed.append(b)
    if not propagate(dom, peers, lt, gt, full, seed):
        raise ValueError("unsatisfiable puzzle")
    dom = search(dom, peers, lt, gt, full)
    if dom is None:
        raise ValueError("unsatisfiable puzzle")
    return [d.bit_length() for d in dom]


def solve_batch(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n, k = nums[pos], nums[pos + 1]
        pos += 2
        givens = nums[pos:pos + n * n]
        pos += n * n
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        sol = solve_puzzle(n, givens, ineq)
        for r in range(n):
            out_lines.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    except OSError:
        names = []
    if not names:
        sys.stdout.write(solve_batch(sys.stdin.buffer.read()))
        return
    os.makedirs(out_dir, exist_ok=True)
    for name in names:
        with open(os.path.join(in_dir, name), "rb") as fh:
            result = solve_batch(fh.read())
        out_path = os.path.join(out_dir, name[:-3] + ".out")
        with open(out_path, "w") as fh:
            fh.write(result)
        os.chmod(out_path, 0o644)


if __name__ == "__main__":
    main()
