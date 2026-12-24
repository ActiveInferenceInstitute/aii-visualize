"""Recompute the binary bound, reporting energy in nats to twelve decimal places."""

from math import log

joint_masses = (3 / 8, 1 / 8)
surprisal = -log(sum(joint_masses))
print("belief,free_energy,surprisal")
for i in range(41):
    belief = i / 40
    trial = (belief, 1 - belief)
    energy = sum(q * log(q / p) for q, p in zip(trial, joint_masses, strict=True) if q > 0)
    print(f"{belief:.3f},{energy:.12f},{surprisal:.12f}")
