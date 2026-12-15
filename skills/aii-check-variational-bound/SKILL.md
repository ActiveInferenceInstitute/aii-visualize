---
name: aii-check-variational-bound
description: "Evaluate the discrete variational free-energy identity on fixed observations and test the gap above marginal surprisal."
---


# Check a variational bound

Evaluate the discrete variational free-energy identity on fixed observations and test the gap above marginal surprisal.

## Procedure

1. Normalize the joint masses across states to obtain the exact posterior. Record their sum as the marginal observation probability.
2. Calculate negative log marginal probability, free energy as the expectation of log q minus log joint mass, and KL from q to the exact posterior.
3. Use a numerical tolerance suited to the arithmetic. Compare the residual of the identity and verify that the posterior assignment attains the bound.

## Stop condition

If q assigns positive mass where the joint is zero, report an infinite free energy and divergence. A zero marginal probability makes this posterior undefined.

## Worked case

Use the [worked case](references/worked-case.md) to check a known input and see how the result changes under the negative control.

## Inputs

- Joint masses for the fixed observation
- A normalized variational probability vector with explicit support

## Expected outputs

- Free energy, marginal surprisal, divergence and the identity residual in one log base
- Support mismatch diagnostic

## Sources

- <https://github.com/ActiveInferenceInstitute/aii-visualize/blob/ca218e3a2160955c3c9bd07b132f4b7ac8453231/README.md>
