"""Exact set cover benchmark: branch and bound from above.

Each instance asks for the fewest subsets whose union is the whole
universe (U <= 40 elements, held in one Python int as a bitmask), or
-1 when some element is in no subset at all.

The search starts from a greedy cover, which sets the bar. A
depth-first search then looks only for covers that beat the bar: at
every node it takes the first uncovered element and tries, widest
first, the subsets that cover it. Two bounds keep the search small:
the picks still needed are at least the elements left divided by the
widest gain any subset still offers, and a node whose covered mask
was already reached with no more picks is never explored again.
When the search ends, the bar is the exact minimum.
"""

import os
import sys

sys.setrecursionlimit(10000)


def greedy_cover(full, masks):
    covered = 0
    used = 0
    while covered != full:
        best_gain = 0
        best = 0
        for m in masks:
            gain = (m & ~covered).bit_count()
            if gain > best_gain:
                best_gain = gain
                best = m
        if best_gain == 0:
            return None
        covered |= best
        used += 1
    return used


def solve_one(universe, masks):
    full = (1 << universe) - 1
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    # one copy of each distinct non-empty subset is enough
    masks = sorted({m for m in masks if m},
                   key=lambda m: -m.bit_count())
    best = [greedy_cover(full, masks)]
    coverers = [[] for _ in range(universe)]
    for idx, m in enumerate(masks):
        bits = m
        while bits:
            low = bits & -bits
            coverers[low.bit_length() - 1].append(idx)
            bits ^= low
    seen = {}

    def dfs(covered, used):
        if covered == full:
            if used < best[0]:
                best[0] = used
            return
        if used + 1 >= best[0]:
            return
        prev = seen.get(covered)
        if prev is not None and prev <= used:
            return
        seen[covered] = used
        remaining = full & ~covered
        widest = 0
        for m in masks:
            gain = (m & remaining).bit_count()
            if gain > widest:
                widest = gain
        if widest == 0:
            return
        need = -(-remaining.bit_count() // widest)
        if used + need >= best[0]:
            return
        # branch on the uncovered element with the fewest useful
        # subsets: it constrains the search the most, earliest
        options = None
        bits = remaining
        while bits:
            low = bits & -bits
            elem = low.bit_length() - 1
            opts = [i for i in coverers[elem] if masks[i] & remaining]
            if options is None or len(opts) < len(options):
                options = opts
                if len(opts) <= 1:
                    break
            bits ^= low
        options.sort(key=lambda i: -(masks[i] & remaining).bit_count())
        tried = []
        for i in options:
            new = masks[i] & remaining
            if any(new | t == t for t in tried):
                continue
            tried.append(new)
            dfs(covered | masks[i], used + 1)

    dfs(0, 0)
    return best[0]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = [n for n in os.listdir(in_dir) if n.endswith(".in")][0]
    with open(os.path.join(in_dir, name)) as fh:
        nums = list(map(int, fh.read().split()))
    pos = 0
    total = nums[pos]
    pos += 1
    answers = []
    for _ in range(total):
        universe = nums[pos]
        count = nums[pos + 1]
        pos += 2
        masks = []
        for _ in range(count):
            size = nums[pos]
            pos += 1
            mask = 0
            for _ in range(size):
                mask |= 1 << nums[pos]
                pos += 1
            masks.append(mask)
        answers.append(str(solve_one(universe, masks)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
