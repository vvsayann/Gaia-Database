# Gaia DR4 orbit alignment · Progress report

16 December 2026 · Data validation and association screening · Blinded

**81 hosts remain on the provisional shortlist. Of those, 60 pass all four background estimates.** The decision on scientific feasibility remains open. The number of confirmed physical associations and the effective sample size are both unknown.

| Primary selection stage | Pairs | Hosts |
|---|---:|---:|
| Original separation screen | 126 | 123 |
| Quality, parallax and motion agreement | 113 | 111 |
| Also require companion RUWE ≤1.4 and minimum binding mass below 2 solar masses | 85 | 85 |
| Also pass the 50-field background screen | 81 | 81 |
| Pass every field-size variant | 60 | 60 |

### What changed

The combined audit covers 271 candidate pairs through 3,000 au. Of these, 253 around 247 hosts meet the preliminary kinematic criteria. The wide search had already applied those criteria. Within the primary geometry, 72 resolved and 41 wider pairs pass. Twelve resolved candidates fail one or more checks and one lacks a single-star parallax. Keep them available for re-evaluation with pair astrometry.

The new cuts prioritize follow-up. The RUWE threshold and 2-solar-mass ceiling are exploratory. The latter is a screen on the minimum total mass needed to bind the measured projected motion. It does not use measured masses for both stars. Varying that ceiling to 1, 2 and 3 solar masses retains 104, 112 and 113 of the 113 kinematic matches before other cuts.

### How reliable is the background screen?

- **Offset fields.** Across 1,800 displaced sky positions, 16,287 background sources fell in the rescaled primary annuli. Of those, 678 passed quality, 16 also passed parallax, and one also passed motion. This simulated interloper passed the background threshold even when its own control field was excluded. Its 50-field upper estimate was 0.045%.
- **Optical controls.** Two of 57 catalogued optical pairs passed kinematics. Both are tighter than 2 arcsec and have RUWE above 1.4. None of the 53 optical pairs within the primary geometry passed. All optical links remain excluded.
- **Sensitivity.** Of 113 kinematic matches, 80, 99, 108 and 111 pass the 1% aperture-risk screen when pooling 10, 25, 50 and 100 fields respectively, before RUWE and mass cuts. The 50th field is typically 18.6 degrees away. Spatial variation and sparse counts limit the model. Of the 81 shortlisted hosts, all 52 resolved and only 8 of 29 wider candidates survive every variant.

**The project’s 1% chance-association requirement remains unverified.** The background model estimates the probability of a field star entering a search aperture. Determining whether a specific detected pair is unrelated also requires the relative frequency and selection of real companions. The 60 survivors cannot yet be counted toward the requirement for 60 physically associated systems.

### Motion validation and next steps

For 34 primary kinematic matches with a linear pair solution, companion proper motions from the pair and single-star fits differ by a median 0.042 mas/yr and a maximum 0.553 mas/yr. These fits share Gaia measurements. Four shortlisted linear-only pairs differ by more than 0.25 mas/yr. Investigate those residuals, three fixed-motion pairs, one ambiguous linear/acceleration solution and the acceleration or jerk models before computing reliability.

Next, calibrate association probabilities against matched local fields and a physical-pair population, including the two detection channels separately. Validate residuals and reconstructed motions with joint uncertainties and injections. The 1,986 matched stellar controls clear the numerical control requirement. No orbital directions have been compared. The pre-analysis draft remains unfrozen.

### Reproducible outputs

[Methods and assumptions](ASSOCIATION_METHODS.md) · [Full audit](counts/association_audit.csv) · [81-host shortlist](counts/association_shortlist.csv) · [60-host sensitivity subset](counts/association_stable.csv) · [Validation log](counts/validation_log.txt)

## Earlier catalogue construction and first counts

**83 Gold hosts have at least one resolved candidate passing the projected and angular separation cuts.** This is a close-pair screen. It cannot establish the number of physical systems or the effective sample size.

| Stage | Count |
|---|---:|
| Distinct Gold hosts, main + supplementary | 1,760 + 40 |
| Below 13 Jupiter masses | 566 |
| Hosts in nss_multiplicity | 162 |
| Hosts listing multiple neighbours | 18 |
| Unique links | 198 |
| Resolved links after optical veto | 103 across 100 hosts |
| Above 2 arcsec and below 700 au | 85 across 83 hosts |

## Validation

The live ESA TAP joins on source ID and solution type reproduce all 1,800 local Gold IDs exactly once. The queried fields agree with gold_master.csv, as do shared columns in the ZIP input. IDs stay as strings. All Gold rows pass the period, parallax, mass and probability checks.

Both component orders were searched. Of 198 links, 104 appear in the resolved tables and 57 in gaiadr4.optical_pair. One appears in both, leaving 38 in neither. The optical veto excludes the overlapping pair 212227944846830592 / 212227944850503552. Investigate the 38 missing links before assuming rejection by any specific filter.

Three pairs have different main and supplementary models. Both agree on geometric eligibility in each case. The screen uses the main separation when available and records both model names. Projected au equals separation in mas divided by host orbital parallax in mas. No model choice for motion inference has been made. Three passing pairs use fixed motion and 45 have only DiverseJerk or DiverseAcceleration models. Motion validation is essential.

All 1,800 correlation vectors have 136 entries and mask 262143. Four contain values outside [-1,1], confirmed by a second archive query in flagged*.csv. None is in the multiplicity list. Hold these vectors out of inference pending investigation. Confirm the parameter mapping and matrix validity before sampling any orbit.

## Control and decision

A broad query using 120–240 Jupiter masses, p_dark ≥ 0.9 and c_bright < 0.1 yields 8,003 distinct sources. Restricting to G9–M1.5, orbital parallax ≥ 5 mas and 300–3,000 days leaves 3,173, or 3,147 with strict_sample. The initial count differs from the plan's 4,163. The follow-up below resolves this difference.

Next, validate relative motions and calibrate chance associations against field pairs. Only then select the nearest qualifying companion per host and group connected systems. The 60 physical hosts, effective sample size, simulated power and competing-paper check remain outstanding. No outer signs or alignment statistic were computed.

## Follow-up on 16 December

The figure on page 12 of the supplied aa63449-26 DR4.pdf restricts the parent population to the strict, metallicity-conditioned G9–M1.5 sample. Adding both archive flags reproduces 4,163 unique K1A0 controls. All join to the orbit extracts. Requiring orbital parallax ≥5 mas and periods of 300–3,000 days leaves 1,986 distinct control hosts. This clears the numerical 500-host requirement before any wide companion selection. See counts/control_matched.csv.

Direct source lookup recovered 37 of 38 unclassified neighbours. Source 4571943831343513216 was absent. Three pass preliminary kinematic cuts. Two lie below 2 arcsec. The third has separation 5.334 arcsec and projected distance 573 au and is eligible through the wider search. Keep this diagnostic list separate to avoid double counting. The archive lookup does not establish why any pair is missing.

## Reproduction

Run from the project directory with standard Python, with assertions enabled. For an offline audit run steps 3 and 6 with NumPy installed. Steps 1, 2 and 4 refresh the stored ESA extracts. Step 5 reuses existing cone batches for the original Gold catalogue order. Stop if either fails.

1. `py gaia_first_counts.py`
2. `py gaia_pairs.py`
3. `py audit_counts.py`
4. `py gaia_missing.py`
5. `py cones.py`
6. `py screen_wide.py`
7. `py -m unittest`

The screen.csv file contains all 198 links. Import host and other as text to preserve precision. Geometry flags are provisional. Raw extracts and schema metadata are in counts/.


## Wider search and combined screen

**126 distinct candidate pairs around 123 hosts** pass the primary geometry after combining 85 resolved pairs and 41 wider candidates. See counts/primary_candidates.csv. No flagged host from the correlation check appears in this list. The two channels have different selection stages. The effective count is unknown.

All 1,800 hosts were searched to 3,000 projected au using orbital coordinates and orbital parallax. All 1,603 hosts with a published single-star parallax were recovered as self matches and removed. The search requires a non-null neighbour parallax and excludes already resolved or optical links. It does not cover the planned outer bin beyond 3,000 au.

For separations ≥4 arcsec the screen adapts [El-Badry, Rix & Heintz (2021), section 2](https://arxiv.org/pdf/2101.05282). Of 15,999 neighbours, 925 meet the G magnitude availability and parallax quality requirements, 188 also agree in parallax within three combined standard errors, and 168 also pass the scalar relative proper motion cut using the host orbital solution. The latter allows a circular 5 solar mass envelope plus twice the propagated uncertainty, treating component errors as independent. It is a loose preselection. Of those 168, 15 have no RUWE and 12 exceed 1.4. No RUWE veto was imposed. The 168 candidates cover 163 hosts, including 40 inside 700 au. The combined list across both channels contains 263 distinct hosts through 3,000 au.

Physical association below the 1% chance threshold, motion reconstruction, joint reliability, injection tests, selection simulation and blinding implementation are pending. No sky position angles or signs were used in the screen.