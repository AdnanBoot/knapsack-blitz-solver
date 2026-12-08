import os
from bisect import bisect_right
from math import gcd


def solve_dp_weight(items, cap):
    """0/1 knapsack DP over capacities [0..cap]."""
    dp = [0] * (cap + 1)
    cur_w = 0
    for w, v in items:
        new_w = cur_w + w
        if new_w > cap:
            new_w = cap
        # Slice copies on the RHS ensure each item is used at most once.
        dp[w : new_w + 1] = map(
            max, dp[w : new_w + 1], map(v.__add__, dp[: new_w + 1 - w])
        )
        cur_w = new_w
    return max(dp)


def solve_dp_value(items, cap, total_v):
    """0/1 knapsack DP over values [0..total_v], storing minimum weight."""
    inf = cap + 1
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    cur_v = 0
    for w, v in items:
        new_v = cur_v + v
        dp[v : new_v + 1] = map(
            min, dp[v : new_v + 1], map(w.__add__, dp[: cur_v + 1])
        )
        cur_v = new_v
    for val in range(total_v, -1, -1):
        if dp[val] <= cap:
            return val
    return 0


def solve_mitm(items, cap):
    """Meet-in-the-middle for small item counts (n <= 34)."""
    mid = len(items) >> 1

    def gen_subsets(half):
        subs = [(0, 0)]
        for w, v in half:
            subs.extend([(cw + w, cv + v) for cw, cv in subs if cw + w <= cap])
        return subs

    left_subs = gen_subsets(items[:mid])
    right_subs = gen_subsets(items[mid:])

    # Keep only the Pareto frontier (strictly increasing weight and value).
    left_subs.sort()
    weights = []
    values = []
    best_v = -1
    for cw, cv in left_subs:
        if cv > best_v:
            best_v = cv
            if weights and weights[-1] == cw:
                values[-1] = cv
            else:
                weights.append(cw)
                values.append(cv)

    ans = 0
    for rw, rv in right_subs:
        idx = bisect_right(weights, cap - rw) - 1
        cand = rv + values[idx]
        if cand > ans:
            ans = cand
    return ans


def main():
    input_dir = "/input"
    output_dir = "/output"
    in_name = next(f for f in os.listdir(input_dir) if f.endswith(".in"))
    in_path = os.path.join(input_dir, in_name)
    out_path = os.path.join(output_dir, in_name[:-3] + ".out")

    with open(in_path, "rb") as f:
        nums = list(map(int, f.read().split()))

    t = nums[0]
    idx = 1
    out = []
    inf_cost = 1 << 60

    for _ in range(t):
        n_all = nums[idx]
        cap = nums[idx + 1]
        idx += 2

        if n_all == 0 or cap == 0:
            idx += 2 * n_all
            out.append("0")
            continue

        items = []
        total_w = 0
        total_v = 0
        g = 0
        end = idx + 2 * n_all
        for i in range(idx, end, 2):
            w = nums[i]
            v = nums[i + 1]
            if w <= cap and v > 0:
                items.append((w, v))
                total_w += w
                total_v += v
                g = gcd(g, w)
        idx = end

        n = len(items)
        if n == 0:
            out.append("0")
            continue
        if total_w <= cap:
            out.append(str(total_v))
            continue

        # Every subset weight is a multiple of g, so sum(w_i) <= cap iff sum(w_i // g) <= cap // g.
        scaled_cap = cap // g if g > 1 else cap

        # Estimate cost of each feasible exact method and pick the cheapest.
        cost_w = n * scaled_cap if n * scaled_cap <= 3_500_000 else inf_cost
        cost_v = n * total_v if n * total_v <= 3_500_000 else inf_cost
        cost_m = (1 << (n >> 1)) * n if n <= 34 else inf_cost

        if cost_w <= cost_v and cost_w <= cost_m:
            dp_items = [(w // g, v) for w, v in items] if g > 1 else items
            ans = solve_dp_weight(dp_items, scaled_cap)
        elif cost_v <= cost_m:
            ans = solve_dp_value(items, cap, total_v)
        else:
            ans = solve_mitm(items, cap)

        out.append(str(ans))

    os.makedirs(output_dir, exist_ok=True)
    with open(out_path, "w", encoding="ascii") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
