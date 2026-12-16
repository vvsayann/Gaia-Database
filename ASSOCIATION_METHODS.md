# Association screening methods · 16 December 2026

This is a blinded feasibility exercise. The shortlist is for follow-up. No position angle, outer direction, comparison, or alignment statistic enters the filter.

## Candidate validation

Start from all 103 resolved links after applying the optical veto and 168 previously screened wider links. Require a unique unordered ID pair. Recheck the archive model and separation on both sides of both resolved tables. Where companion coordinates are available, verify the separation against Gaia source coordinates within 50 mas. Retain the original geometric selection. The wide sample is already filtered, so its pass fraction provides no independent measure of success.

Compare the host orbital solution with companion single-star astrometry. Require a G measurement, parallax above 1 mas, error below 2 mas and below 20% of parallax. Require parallax agreement within six combined standard errors below 4 arcsec and three otherwise. Use the projected proper-motion envelope of [El-Badry, Rix & Heintz (2021), equations 2–6](https://arxiv.org/pdf/2101.05282). The screen uses independent component errors. A failure triggers review, since close-source astrometry can be biased.

For linear pairs only, compare the single-star motion to the pair solution. If the host is primary, add secondary-minus-primary motion to primary motion. Otherwise take primary motion directly. Record only the magnitude of the difference in mas/yr. This is a consistency check using related Gaia measurements. Fixed, acceleration and jerk models still require separate treatment.

## Background model

Shift each Gold host by half a degree in declination with a deterministic sign from its ID. Query a radius corresponding to 3,000 au. For the aggregate check, multiply angular distances by 700/3,000 to give the area of about 18.37 primary searches per host. Apply the same inner cut and scalar criteria. This tests a uniform background approximation. It does not reproduce blending, actual binary incidence or the resolved-pair selection function.

For each kinematically passing primary candidate, pool the nearest 50 shifted fields by angular distance. Recheck those stars against the actual host astrometry. Estimate the expected number of unrelated passes between 2 arcsec and the candidate separation. In each band (2–4 and 4–candidate, truncated as needed), use the most permissive proper-motion envelope at the inner edge and scale the passing count by the ratio of annular area to pooled field area. Convert expected count λ to probability 1−exp(−λ). Use a one-sided 95% Poisson upper limit, splitting the 5% error budget equally for two bands. These limits cover counting noise under a fixed homogeneous background only. They exclude density gradients, measurement systematics and model uncertainty.

The field_upper columns estimate the risk of finding an interloper in an aperture under this model. They do not give the posterior probability that a specific detected pair is unrelated. Evaluate 10, 25 and 100 fields as sensitivity checks. No final 1% association gate is certified by this calculation.

## Provisional review cuts

For prioritization only, require the 50-field upper estimate below 1%, companion RUWE reported and ≤1.4, and minimum total binding mass below 2 solar masses. The last two thresholds are exploratory choices. Minimum mass in solar masses equals projected separation in au times (projected speed in km/s divided by 42.1219) squared. Projected speed is 4.74047 times relative proper motion in mas/yr divided by orbital parallax in mas. This is a lower bound using central values. It cannot establish binding. Retain the nearest passing candidate per host and check connected components.

## Reproduction

After the first-counts steps, use Python with NumPy and assertions enabled. Run `py fetch_validation.py` and `py check_missing.py` to refresh ESA data. Offset batches reuse existing files for the original source order. Run `py association.py` and `py -m unittest` offline. Read identifiers as text. The audit preserves failures, with blank entries for unavailable or inapplicable diagnostics.
