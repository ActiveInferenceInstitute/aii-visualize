# Worked case for check a variational bound

A joint of (0.1, 0.3) gives a posterior of (0.25, 0.75). Try the uniform q, then q equal to the exact posterior. All logs use natural units.

Give the second state zero joint mass while keeping positive q there. The finite-gap calculation must reject that support change.

```pycon
>>> from math import isclose, log
>>> def gap(joint, q):
...     if not sum(joint) or any(p and not j for j, p in zip(joint, q, strict=True)):
...         return None
...     f = sum(p * (log(p) - log(j)) for j, p in zip(joint, q, strict=True) if p)
...     surprisal = -log(sum(joint))
...     kl = sum(p * log(p * sum(joint) / j) for j, p in zip(joint, q, strict=True) if p)
...     return f, surprisal, kl
>>> f, surprise, kl = gap((0.1, 0.3), (0.5, 0.5))
>>> kl > 0 and isclose(f - surprise, kl, abs_tol=1e-12)
True
>>> f, surprise, kl = gap((0.1, 0.3), (0.25, 0.75))
>>> isclose(f, surprise, abs_tol=1e-12) and isclose(kl, 0, abs_tol=1e-12)
True
>>> gap((0.1, 0), (0.5, 0.5)) is None
True

```

This is an original, synthetic exercise. The [pinned public entry point](https://github.com/ActiveInferenceInstitute/aii-visualize/blob/ca218e3a2160955c3c9bd07b132f4b7ac8453231/README.md) supplies project context for the method. Execute a native path separately if a claim depends on that path.
