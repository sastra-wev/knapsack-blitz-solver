#!/usr/bin/env python3
"""Exact 0/1 knapsack solver for the make.fun Knapsack Blitz bounty.

Reads one batch of cases from the only .in file in the input folder and
writes one answer per case to the matching .out file in the output
folder. Every case is guaranteed to meet at least one of four bounds,
and the solver picks, per case, an exact method that is fast under a
bound the case meets:

  * every usable item fits        -> the answer is their total value
  * at most 30 usable items        -> meet in the middle
  * n * W small                    -> dynamic programming over capacities
  * n * total value small          -> dynamic programming over values

Standard library only; no stdin, no stdout, no network.
"""

import os
from bisect import bisect_right

MITM_LIMIT = 30


def solve_all_fit(total_value):
    return total_value


def solve_meet_in_middle(items, capacity):
    """Exact answer by splitting the items in two halves.

    Each half's subsets are enumerated, reduced to the Pareto frontier
    (sorted by weight, values strictly increasing), and combined with a
    binary search for the best partner that fits the room left.
    """

    def frontier(pairs):
        pairs.sort()
        weights = []
        values = []
        best = -1
        for w, v in pairs:
            if v > best:
                weights.append(w)
                values.append(v)
                best = v
        return weights, values

    def subsets(part):
        found = [(0, 0)]
        for w, v in part:
            found += [(sw + w, sv + v) for sw, sv in found]
        return [p for p in found if p[0] <= capacity]

    half = len(items) // 2
    left_w, left_v = frontier(subsets(items[:half]))
    right_w, right_v = frontier(subsets(items[half:]))
    answer = 0
    for w, v in zip(left_w, left_v):
        i = bisect_right(right_w, capacity - w) - 1
        if i >= 0:
            cand = v + right_v[i]
            if cand > answer:
                answer = cand
    return answer


def solve_dp_capacity(items, capacity):
    """dp[w] = best value with total weight at most w.

    The scan runs over the whole row for every item: under the
    at-most semantics a cell's value propagates to every heavier cell,
    so stopping the scan at the weight reached so far would leave the
    heavier cells stale and understate later transitions. (Whole-row
    slice comprehensions were also tried for this update and measured
    slower than the plain loop — a max() call and two fresh lists per
    item outweigh the loop they replace.)
    """
    dp = [0] * (capacity + 1)
    for wi, vi in items:
        for w in range(capacity, wi - 1, -1):
            cand = dp[w - wi] + vi
            if cand > dp[w]:
                dp[w] = cand
    return dp[capacity]


def solve_dp_value(items, total_value, capacity):
    """dp[v] = least weight achieving exactly value v (a huge sentinel
    when v is not achievable); the answer is the largest v whose least
    weight fits. As in the capacity DP, each item's scan stops at the
    total value reached so far."""
    unreachable = 1 << 62
    dp = [unreachable] * (total_value + 1)
    dp[0] = 0
    reached = 0
    for wi, vi in items:
        for v in range(reached, -1, -1):
            cand = dp[v] + wi
            if cand < dp[v + vi]:
                dp[v + vi] = cand
        reached += vi
    for v in range(total_value, -1, -1):
        if dp[v] <= capacity:
            return v
    return 0


def solve_case(raw_items, capacity):
    items = []
    total_weight = 0
    total_value = 0
    for w, v in raw_items:
        if w <= capacity and v > 0:
            items.append((w, v))
            total_weight += w
            total_value += v
    if not items:
        return 0
    if total_weight <= capacity:
        return solve_all_fit(total_value)
    n = len(items)
    if n <= MITM_LIMIT:
        return solve_meet_in_middle(items, capacity)
    cost_capacity = n * capacity
    cost_value = n * total_value
    if cost_capacity <= cost_value:
        return solve_dp_capacity(items, capacity)
    return solve_dp_value(items, total_value, capacity)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    stem = None
    for name in os.listdir(in_dir):
        if name.endswith(".in"):
            stem = name[:-3]
            break
    with open(os.path.join(in_dir, stem + ".in"), "rb") as handle:
        numbers = list(map(int, handle.read().split()))
    pos = 0
    cases = numbers[pos]
    pos += 1
    answers = []
    for _ in range(cases):
        n = numbers[pos]
        capacity = numbers[pos + 1]
        pos += 2
        raw = []
        for _ in range(n):
            raw.append((numbers[pos], numbers[pos + 1]))
            pos += 2
        answers.append(str(solve_case(raw, capacity)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem + ".out"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
