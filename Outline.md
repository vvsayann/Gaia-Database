# Gaia DR4 orbit alignment: how it works

Based on the project plan dated 9 December 2026.

## 1. The question

Do cold giant planets and brown dwarfs (about 0.8 to 3.7 au) orbit in the same plane as their host star's wide companion star?

```
   host star  *---o   planet / brown dwarf     (inner orbit, a few au)
        |
        |  hundreds of au or more
        |
   companion  *                                 (outer orbit)
```

**Why it matters:** small transiting planets are aligned with binary companions inside about 700 au, hot Jupiters are not. Cold giants have not been tested.

## 2. The idea in four steps

1. **Inner orbit direction.** Gaia DR4 gives the inclination *i*. Below 90° the orbit turns anticlockwise on the sky; above 90°, clockwise.
2. **Outer orbit direction.** The outer orbit is too slow to trace. Use the companion's relative position (x, y) and relative motion (vx, vy): the sign of `h_z = x*vy - y*vx` gives its direction.
3. **Compare.** `f` = fraction of systems where both turn the same way.
4. **Read the result.**

| f | Ideal mean angle between orbits, 180°(1 - f) | Meaning |
|---|---|---|
| 0.50 | 90° | Random orientations |
| 0.75 | 45° | Partial alignment |
| 0.83 | 30° | Strong alignment |
| 1.00 | 0° | Ideal limit: every system turns the same way |

This gives an average for the whole sample, never the angle of one system. The angle also needs a selection correction (section 4).

## 3. Samples

| Sample | What it is | Used for |
|---|---|---|
| Gold (core) | 1,800 companions below 120 Jupiter masses; G9 to M1.5 dwarfs within 200 pc; periods 300 to 3,000 days | Main test |
| Stellar control | 4,163 dark companions of 120 to 240 Jupiter masses (before matching cuts) | Spotting pipeline errors |
| Wide companions | Resolved pairs below 4″, plus a comoving search beyond | Outer orbit |
| Matched field pairs | About ten per system | Calibrating errors |

**Main test:** wide companion inside 700 au (projected) and more than 2″ away. Success threshold: one-sided p < 0.00135 (3σ).

## 4. Problems and fixes

| Problem | Fix |
|---|---|
| Gaia detects some orientations more easily, which can exaggerate alignment | Selection simulation |
| A close neighbour star can create a false orbit | Artefact diagnostics, separation tiers, injection tests |
| Some directions are measured wrongly | Give each system its own reliability |
| Pair motion is distorted by the inner orbit | Rebuild the relative motion and validate it |
| Two stars that only look close | Chance-alignment cut below 1% |
| Tuning towards a wanted answer | Blind analysis: outer directions randomly flipped until cuts are frozen |

## 5. Expected strength

The plan forecasts 15 to 30 usable systems (not yet counted). Chance of a 3σ detection:

| Systems | True angle 30°, no errors | True angle 30°, 10% wrong comparisons |
|---|---|---|
| 15 | 26% | 10% |
| 30 | 78% | 43% |

A limit or an inconclusive result is a real possibility.

## 6. How to proceed

1. Run the archive queries (`gaia_first_counts.py`).
2. Check joins and duplicates; write and timestamp the pre-analysis note.
3. Build the samples and count usable systems.
4. Go/no-go:
   - 30 or more effective systems: full paper.
   - 15 to 29: "first measurement" paper.
   - Under 15: short paper only if the simulation shows it is informative; otherwise wait for DR5.
   - Also required: at least 60 gold systems with a wide companion, at least 500 control systems, and no competing paper.
5. Geometry: directions and reliabilities for each system.
6. Validation gate: simulation and injection tests must pass.
7. Blind analysis, then unblind.
8. Model the angle, check kinematics, write, get an outside review, submit.

## 7. Dates

| Stage | Plan | Suggested (about one week later, if nothing has started) |
|---|---|---|
| Counts and go/no-go | 13 Dec | 16 Dec |
| Validation gate | 20 Dec | 25 to 27 Dec |
| Frozen main result | 23 Dec | about 30 Dec |
| Submission | 1 Jan 2027 | about 8 Jan 2027 |

The suggested dates are estimates. Do not shorten validation to keep a date.
