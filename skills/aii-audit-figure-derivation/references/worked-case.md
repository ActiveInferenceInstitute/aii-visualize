# Worked case for audit a figure derivation

A synthetic manifest records three distinct byte digests for source, plotted table and figure. Verify the digest table by name.

Replace the plotted values while leaving the figure untouched. A digest check of the figure alone misses the change.

```pycon
>>> from hashlib import sha256
>>> original = {"source": b"raw input", "table": b"x,y\n1,2\n", "figure": b"synthetic figure"}
>>> declared = {name: sha256(blob).hexdigest() for name, blob in original.items()}
>>> def mismatches(files):
...     actual = {name: sha256(blob).hexdigest() for name, blob in files.items()}
...     return sorted(
...         name for name in declared.keys() | actual.keys() if declared.get(name) != actual.get(name)
...     )
>>> mismatches(original)
[]
>>> mismatches({**original, "table": b"x,y\n1,3\n"})
['table']

```

This is an original, synthetic exercise. The [pinned public entry point](https://github.com/ActiveInferenceInstitute/aii-visualize/blob/ca218e3a2160955c3c9bd07b132f4b7ac8453231/README.md) supplies project context for the method. Execute a native path separately if a claim depends on that path.
