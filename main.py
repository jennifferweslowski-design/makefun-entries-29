"""Set Cover Blitz: exact minimum cover, proven by iterative deepening.

Each instance gives a universe of U elements (U <= 40, so one Python
int is a bitmask of it) and M subsets. The answer is the smallest
number of subsets whose union is the universe, or -1 when some
element appears in no subset.

Method: clean the subsets (drop empties, duplicates and any subset
contained in another), take a greedy cover as an upper bound and a
coverage bound as a lower bound, then for each size k between them
run a depth-first search that either finds a cover of size k or
proves none exists. The search always branches on the uncovered
element covered by the fewest useful subsets, and prunes whenever
the elements left cannot fit in the picks left even using the
largest subset every time. The first k that works is the minimum.
"""

import os
import sys

sys.setrecursionlimit(10000)


def clean_masks(masks):
    keep = []
    seen = set()
    for m in masks:
        if m and m not in seen:
            seen.add(m)
            keep.append(m)
    keep.sort(key=lambda m: -m.bit_count())
    out = []
    for m in keep:
        dominated = False
        for big in out:
            if m | big == big:
                dominated = True
                break
        if not dominated:
            out.append(m)
    return out


def greedy(full, masks):
    covered = 0
    used = 0
    while covered != full:
        best = 0
        best_gain = 0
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
    masks = clean_masks(masks)
    upper = greedy(full, masks)
    max_pop = max(m.bit_count() for m in masks)
    lower = -(-universe // max_pop)
    coverers = [[] for _ in range(universe)]
    for idx, m in enumerate(masks):
        bits = m
        while bits:
            low = bits & -bits
            coverers[low.bit_length() - 1].append(idx)
            bits ^= low
    # Packing bound: elements no two of which share a subset each need
    # a pick of their own, so a maximal such family bounds k below.
    spread = [0] * universe
    for m in masks:
        bits = m
        while bits:
            low = bits & -bits
            spread[low.bit_length() - 1] |= m
            bits ^= low
    blocked = 0
    packing = 0
    for elem in sorted(range(universe), key=lambda e: len(coverers[e])):
        if not (blocked >> elem) & 1:
            packing += 1
            blocked |= spread[elem]
    lower = max(lower, packing)

    failed = set()

    def search(covered, picks_left):
        if covered == full:
            return True
        if picks_left == 0:
            return False
        key = (covered, picks_left)
        if key in failed:
            return False
        remaining = full & ~covered
        # dynamic coverage prune with the best gain still available
        best_gain = 0
        for m in masks:
            gain = (m & remaining).bit_count()
            if gain > best_gain:
                best_gain = gain
        if remaining.bit_count() > picks_left * best_gain:
            failed.add(key)
            return False
        # branch on the uncovered element with the fewest useful covers
        chosen = None
        bits = remaining
        while bits:
            low = bits & -bits
            elem = low.bit_length() - 1
            opts = [i for i in coverers[elem] if masks[i] & remaining]
            if chosen is None or len(opts) < len(chosen):
                chosen = opts
                if len(opts) <= 1:
                    break
            bits ^= low
        # try the widest new coverage first; skip a candidate whose new
        # coverage is contained in another candidate's
        chosen.sort(key=lambda i: -(masks[i] & remaining).bit_count())
        tried = []
        for i in chosen:
            new = masks[i] & remaining
            if any(new | t == t for t in tried):
                continue
            tried.append(new)
            if search(covered | masks[i], picks_left - 1):
                return True
        failed.add(key)
        return False

    for k in range(lower, upper):
        failed.clear()
        if search(0, k):
            return k
    return upper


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
