---
name: aii-audit-figure-derivation
description: "Verify that a rendered figure, plotted table and specification are bound to the same trusted numerical inputs and generation manifest."
---


# Audit a figure derivation

Verify that a rendered figure, plotted table and specification are bound to the same trusted numerical inputs and generation manifest.

## Procedure

1. Bind source data, visual specification and renderer version to the declared manifest. Check its exact input and output digests.
2. Apply a representative unit and axis reading to the plotted table. Compare the named figure against the specified axis and labels.
3. Keep byte identity, numeric consistency and interpretation as separate report fields. Record the input chosen for any numeric witness.

## Stop condition

Stop scientific signoff when expected inputs, plotted quantities or the actual artifact cannot be bound to the same manifest.

## Worked case

Use the [worked case](references/worked-case.md) to check a known input and see how the result changes under the negative control.

## Inputs

- Figure, plotted values, figure specification and build manifest
- Original pinned input and declared units and axes

## Expected outputs

- Verification table for input, data, figure and specification identities
- An explicit numerical or interpretation check only for the quantities tested

## Sources

- <https://github.com/ActiveInferenceInstitute/aii-visualize/blob/ca218e3a2160955c3c9bd07b132f4b7ac8453231/README.md>
