import os
from math import gcd


def solve_dp_weight(items, cap):
    """0/1 knapsack DP over capacities [0..cap]."""
    if len(items) > 2 * cap and cap <= 4096:
        buckets = [[] for _ in range(cap + 1)]
        for w, v in items:
            buckets[w].append(v)
        pruned = []
        for w in range(1, cap + 1):
            b = buckets[w]
            if b:
                lim = cap // w
                if len(b) > lim:
                    b.sort(reverse=True)
                    b = b[:lim]
                for v in b:
                    pruned.append((w, v))
        items = pruned
    else:
        items.sort()

    dp = [0] * (cap + 1)
    cur_w = 0
    for w, v in items:
        new_w = cur_w + w
        if new_w > cap:
            new_w = cap
        # Slice copies on the RHS ensure each item is used at most once.
        dp[w : new_w + 1] = [
            a if a >= (bv := b + v) else bv
            for a, b in zip(dp[w : new_w + 1], dp[: new_w + 1 - w])
        ]
        cur_w = new_w
    return max(dp)


def solve_dp_value(items, cap, total_v):
    """0/1 knapsack DP over values [0..total_v], storing minimum weight."""
    items.sort(key=lambda x: x[1])
    inf = cap + 1
    dp = [inf] * (total_v + 1)
    dp[0] = 0
    cur_v = 0
    for w, v in items:
        new_v = cur_v + v
        dp[v : new_v + 1] = [
            a if a <= (bw := b + w) else bw
            for a, b in zip(dp[v : new_v + 1], dp[: cur_v + 1])
        ]
        cur_v = new_v
    for val in range(total_v, -1, -1):
        if dp[val] <= cap:
            return val
    return 0


def _gen_pareto(half, cap):
    """Generate sorted Pareto-optimal (weight, value) pairs for half of items."""
    subs = [(0, 0)]
    for w, v in half:
        a = subs
        lim = cap - w
        b = [(cw + w, cv + v) for cw, cv in subs if cw <= lim]
        na = len(a)
        nb = len(b)
        merged = []
        append = merged.append
        i = j = 0
        best_v = -1
        while i < na and j < nb:
            aw, av = a[i]
            bw, bv = b[j]
            if aw < bw:
                if av > best_v:
                    best_v = av
                    append((aw, av))
                i += 1
            elif bw < aw:
                if bv > best_v:
                    best_v = bv
                    append((bw, bv))
                j += 1
            else:
                v_max = av if av >= bv else bv
                if v_max > best_v:
                    best_v = v_max
                    append((aw, v_max))
                i += 1
                j += 1
        while i < na:
            aw, av = a[i]
            if av > best_v:
                best_v = av
                append((aw, av))
            i += 1
        while j < nb:
            bw, bv = b[j]
            if bv > best_v:
                best_v = bv
                append((bw, bv))
            j += 1
        subs = merged
    return subs


def solve_mitm(items, cap):
    """Meet-in-the-middle with Pareto-frontier merging (n <= 34)."""
    mid = len(items) >> 1
    left_subs = _gen_pareto(items[:mid], cap)
    right_subs = _gen_pareto(items[mid:], cap)

    ans = 0
    li = len(left_subs) - 1
    for rw, rv in right_subs:
        rem = cap - rw
        while left_subs[li][0] > rem:
            li -= 1
        cand = rv + left_subs[li][1]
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
        append = items.append
        base_v = 0
        total_w = 0
        total_v = 0
        g = 0
        end = idx + 2 * n_all
        for i in range(idx, end, 2):
            w = nums[i]
            v = nums[i + 1]
            if w <= cap and v > 0:
                if w == 0:
                    base_v += v
                else:
                    append((w, v))
                    total_w += w
                    total_v += v
                    if g != 1:
                        g = gcd(g, w)
        idx = end

        n = len(items)
        if n == 0:
            out.append(str(base_v))
            continue
        if total_w <= cap:
            out.append(str(base_v + total_v))
            continue

        # Every subset weight is a multiple of g, so sum(w_i) <= cap iff sum(w_i // g) <= cap // g.
        scaled_cap = cap // g if g > 1 else cap

        # Estimate cost of each feasible exact method and pick the cheapest.
        eff_n = n if (scaled_cap > 512 or n <= 2 * scaled_cap) else min(n, scaled_cap * 7)
        cost_w = eff_n * scaled_cap if eff_n * scaled_cap <= 3_500_000 else inf_cost
        cost_v = n * total_v if n * total_v <= 3_500_000 else inf_cost
        cost_m = (1 << ((n + 1) >> 1)) * 4 if n <= 34 else inf_cost

        if cost_w <= cost_v and cost_w <= cost_m:
            dp_items = [(w // g, v) for w, v in items] if g > 1 else items
            ans = solve_dp_weight(dp_items, scaled_cap)
        elif cost_v <= cost_m:
            ans = solve_dp_value(items, cap, total_v)
        else:
            ans = solve_mitm(items, cap)

        out.append(str(base_v + ans))

    os.makedirs(output_dir, exist_ok=True)
    with open(out_path, "w", encoding="ascii") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
