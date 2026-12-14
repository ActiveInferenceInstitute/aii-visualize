"""Recompute the binary variational free energy table, including endpoint masses."""

from math import log

print("belief,free_energy,surprisal")
for i in range(41):
    belief = i / 40
    joint = ((belief, 3 / 8), (1 - belief, 1 / 8))
    energy = sum(q * log(q / p) for q, p in joint if q > 0)
    surprisal = -log(sum(p for _, p in joint))
    print(f"{belief:.3f},{energy:.12f},{surprisal:.12f}")
