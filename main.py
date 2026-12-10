"""0/1 Knapsack Blitz solver.

Reads the batch from /input/<id>.in (the only file in /input) and writes
one max total value per case to /output/<id>.out. Never stdin/stdout.

Per case, with n = usable items (weight <= W):
  - total usable weight <= W            -> answer is the total value
  - n * W <= 2,000,000                  -> DP over capacities
  - n * total usable value <= 2,000,000 -> DP over values (min weight)
  - n <= 30                             -> meet in the middle
The cheapest applicable method is picked per case.
"""

import os
from bisect import bisect_right

INF = 4_000_000_000_000_000_000


def dp_capacity(items, W):
    # dp[c] = best value with capacity exactly c (or at most c, monotone).
    # Vectorised per item with list comprehensions (C-speed inner loop).
    dp = [0] * (W + 1)
    for wt, val in items:
        if wt > W:
            continue
        shifted = [x + val for x in dp[: W + 1 - wt]]
        # dp[wt + i] = max(dp[wt + i], dp[i] + val)
        dp[wt:] = [a if a >= b else b
                   for a, b in zip(dp[wt:], shifted)]
    return dp[W]


def dp_values(items, total_value, W):
    # dp[v] = min weight achieving value v.
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for wt, val in items:
        if val == 0:
            continue
        shifted = [x + wt for x in dp[: total_value + 1 - val]]
        dp[val:] = [a if a <= b else b
                    for a, b in zip(dp[val:], shifted)]
    best = 0
    for v in range(total_value, -1, -1):
        if dp[v] <= W:
            best = v
            break
    return best


def mitm(items, W):
    n = len(items)
    half = n // 2
    left = items[:half]
    right = items[half:]

    def subsets(part):
        res = [(0, 0)]
        for wt, val in part:
            # list-comp over the OLD res only (never extend while iterating)
            res = res + [(w + wt, v + val) for w, v in res if w + wt <= W]
        return res

    # Pareto-prune the right half: sort by weight, keep strictly
    # increasing values, so each entry is unbeaten.
    r = subsets(right)
    r.sort()
    rw = []
    rv = []
    best_v = -1
    for w, v in r:
        if v > best_v:
            best_v = v
            rw.append(w)
            rv.append(v)

    best = 0
    for w, v in subsets(left):
        rem = W - w
        i = bisect_right(rw, rem) - 1
        if i >= 0:
            tot = v + rv[i]
            if tot > best:
                best = tot
    return best


def solve_case(items, W):
    # items: list of (weight, value) with weight <= W and value > 0.
    if not items or W == 0:
        return 0
    total_w = 0
    total_v = 0
    for wt, val in items:
        total_w += wt
        total_v += val
    if total_w <= W:
        return total_v
    n = len(items)
    cost_cap = n * W if W <= 2_000_000 else 1 << 62
    cost_val = n * total_v
    if n <= 30:
        # MITM costs ~2^(n/2); use it only when it beats both DPs.
        mitm_cost = 1 << (n // 2 + 1)
        if mitm_cost < cost_cap and mitm_cost < cost_val:
            return mitm(items, W)
    if cost_cap <= cost_val:
        if cost_cap <= 2_000_000:
            return dp_capacity(items, W)
        if n <= 30:
            return mitm(items, W)
        if cost_val <= 2_000_000:
            return dp_values(items, total_v, W)
    else:
        if cost_val <= 2_000_000:
            return dp_values(items, total_v, W)
        if n <= 30:
            return mitm(items, W)
        if cost_cap <= 2_000_000:
            return dp_capacity(items, W)
    # No bound met (the rules guarantee one is): fall back to whichever
    # DP array is smaller rather than allocating a gigantic one.
    if W <= total_v:
        return dp_capacity(items, W)
    return dp_values(items, total_v, W)


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = [f for f in os.listdir(in_dir) if f.endswith(".in")]
    names.sort()
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    nums = list(map(int, data.split()))
    pos = 0
    T = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(T):
        N = nums[pos]
        W = nums[pos + 1]
        pos += 2
        if N == 0 or W == 0:
            pos += 2 * N
            out_lines.append("0")
            continue
        items = []
        for _ in range(N):
            wt = nums[pos]
            val = nums[pos + 1]
            pos += 2
            if wt <= W and val > 0:
                items.append((wt, val))
        out_lines.append(str(solve_case(items, W)))
    os.makedirs(out_dir, exist_ok=True)
    stem = name[:-3]
    with open(os.path.join(out_dir, stem + ".out"), "w") as fh:
        fh.write("\n".join(out_lines))
        fh.write("\n")


if __name__ == "__main__":
    main()
