# Pre-analysis note · Draft of 16 December 2026

The validation issues in FIRST_COUNTS.md remain open. This draft has no registration timestamp and is not frozen.

Use Gold hosts below 120 Jupiter masses with a physical companion above 2 arcsec and below 700 au projected. Require a calibrated chance-alignment probability below 1%. Choose the nearest eligible companion and count each connected system once. Document the tie-breaking rule for multiple Gold hosts before freezing.

Estimate the population fraction with the same projected orbital sense. Test excess over 0.5 using a one-sided likelihood ratio calibrated on isotropic simulations through the full selection and measurement pipeline. Require p < 0.00135. Report the population posterior separately. Treat all other tests as secondary. Infer a mean mutual angle only after validating the selection correction.

Before computing comparisons, implement independent hidden random sign flips for the outer directions. Keep the key separate. Validate joint reliability draws, motion reconstruction, selection simulations and injection recovery. Freeze the cuts, bins, controls, permutation scheme and simulation acceptance criteria with a timestamp before unblinding. Record any amendments and retain the blinded results.
