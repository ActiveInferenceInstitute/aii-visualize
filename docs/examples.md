# Two ways to check a scientific figure

## Reconstruct a variational bound

Consider two possible states and an observed event $o$. Set the two joint masses to $p(o,1)=3/8$ and $p(o,0)=1/8$. They give evidence $p(o)=1/2$ and posterior $p(1\mid o)=3/4$. Let $q(1)=b$ and $q(0)=1-b$. In natural logarithms the variational free energy for this fixed observation is

$$
F(b)=b\log\frac{b}{3/8}+(1-b)\log\frac{1-b}{1/8}.
$$

At the endpoints take a zero-mass term to be zero by continuity. Substituting $p(o,s)=p(s\mid o)p(o)$ gives

$$
F(b)=\log 2+D_{\mathrm{KL}}\left(q\,\|\,p(\cdot\mid o)\right).
$$

The divergence is nonnegative with equality at the exact posterior. The horizontal line is surprisal and the gap is the divergence. The example evaluates a fixed observation and makes no claim about expected or generalized free energy.

[Generate the input](../examples/generate_bound.py) on a grid of spacing 1/40. Check the result against the [retained CSV](../examples/bound.csv) before plotting. The test suite independently evaluates the posterior decomposition at each point.

```sh
sample="$(mktemp -d)/bound.csv"
python examples/generate_bound.py > "$sample"
cmp examples/bound.csv "$sample"
```

## Compare reporting channels

The [gnn-viz study](https://github.com/ActiveInferenceInstitute/gnn-viz/blob/0078109f950505fe9703608da1ab6ff5d66a4639/docs/verification.md#reproduce-a-decision-from-the-reporting-channel) compares two actions after an initial observation of zero. Action zero reports reliably. Under action one the device can drop readings independently or suppress only outcome two. An explicit erasure symbol in the second case reveals the missing outcome. This interpretation requires a recorded attempt.

Use the [retained CSV](https://github.com/ActiveInferenceInstitute/gnn-viz/blob/0078109f950505fe9703608da1ab6ff5d66a4639/docs/manuscript/erasure.csv) in an adjacent checkout. The specification pins the digest in the [source manifest](https://github.com/ActiveInferenceInstitute/gnn-viz/blob/0078109f950505fe9703608da1ab6ff5d66a4639/docs/manuscript/erasure-manifest.json).

```sh
report="$(mktemp -d)/channels"
csv=../gnn-viz/docs/manuscript/erasure.csv
uv run --frozen aii-visualize render examples/erasure.json "$csv" --out "$report"
uv run --frozen aii-visualize verify examples/erasure.json "$csv" --out "$report"
```

At 1/5 loss the independent channel gives about 0.171 nats, below the reliable reference of 0.188. The selective channel gives about 0.214 nats. Hence maximizing information alone favors different actions at exactly the same loss rate. This comparison uses the published rows directly. The upstream study supplies the channel model and tests of the information calculation.

## Read a small positive variational gap

In the binary example, try the belief 0.7499 alongside the posterior 0.75.
The exact identity in the first section gives a positive KL gap at the first
belief and equality at the second. Rounded to twelve decimal places, the
input values in nats are

| Belief | Variational free energy | Surprisal |
| ---: | ---: | ---: |
| 0.7499 | 0.693147207224 | 0.693147180560 |
| 0.7500 | 0.693147180560 | 0.693147180560 |

Ordinary six-digit formatting shows 0.693147 for both quantities on both
rows. Select 0.7499 as the focus and the figure instead prints 0.69314721
and 0.69314718. The marks can still coincide on paper. Use the accompanying
table for the supplied decimal values. For a closer comparison, draw the
difference in nats and state the uncertainty in the underlying measurements.
