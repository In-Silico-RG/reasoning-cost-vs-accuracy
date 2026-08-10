#!/usr/bin/env python3
"""Reproduce the headline statistics from data/dataset.csv.

Reports, per problem: number of runs, exact-match accuracy, and the median and
range of the reasoning-trace length. Then compares the two problems with an
exact Mann-Whitney U test computed by enumerating every partition, which is
feasible at n = 8 per group and avoids any normal approximation.
"""

import csv
import itertools
from pathlib import Path
from statistics import median

rows = list(csv.DictReader((Path(__file__).parent / "data" / "dataset.csv").open()))

groups = {}
for r in rows:
    groups.setdefault(r["item"], []).append(r)

print(f"{'problem':22s} {'n':>3s} {'exact match':>12s} {'median words':>13s} {'range':>16s}")
print("-" * 70)
lengths = {}
for name, rs in groups.items():
    w = sorted(int(r["palabras_razonamiento"]) for r in rs)
    lengths[name] = w
    ok = sum(1 for r in rs if r["correcta"].lower() == "true")
    print(f"{name:22s} {len(rs):3d} {ok:>7d}/{len(rs):<4d} {median(w):13.0f} {f'{w[0]}-{w[-1]}':>16s}")

if len(lengths) == 2:
    (na, a), (nb, b) = sorted(lengths.items(), key=lambda kv: median(kv[1]))
    print(f"\nmedian ratio  {nb} / {na} = {median(b) / median(a):.2f}x")
    print(f"ranges overlap: {a[-1] > b[0]}")

    U = sum((y > x) + 0.5 * (y == x) for x in a for y in b)
    pool, n1 = a + b, len(a)
    hits = tot = 0
    for comb in itertools.combinations(range(len(pool)), n1):
        s = set(comb)
        x = [pool[i] for i in comb]
        y = [pool[i] for i in range(len(pool)) if i not in s]
        tot += 1
        if sum((q > p) + 0.5 * (q == p) for p in x for q in y) >= U:
            hits += 1
    print(f"Mann-Whitney U = {U:.0f} of {len(a) * len(b)} pairs")
    print(f"exact one-sided p = {hits / tot:.5f}  ({hits}/{tot} partitions)")
