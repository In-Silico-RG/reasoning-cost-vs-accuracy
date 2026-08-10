# Reasoning cost separates difficulty where accuracy saturates

A small, fully verified pilot: two chemistry enumeration problems of matched form but
different symmetry, run eight times each against a frontier reasoning model with exact
grading and no LLM judge.

**Both scored 8/8. Accuracy separated nothing. The length of the reasoning trace separated
them by a factor of 3.7.**

| Problem | Group | Exact match | Median reasoning | Range |
|---|---|---|---|---|
| Linear stereosequence | C₂ (chain reversal), order 2 | 8/8 | 2 857 words | 2 011 – 7 849 |
| Cyclic stereochemistry | D₈ (dihedral), order 16 | 8/8 | 10 500 words | 7 386 – 13 062 |

Ranges overlap on individual runs — the most expensive linear run (7 849) exceeds the
cheapest cyclic one (7 386) — but the ordering is systematic: 63 of the 64 possible pairs
run in the expected direction. Exact Mann–Whitney by enumerating all 12 870 partitions gives
**p = 0.00016**, one-sided.

Reproduce with `python3 analysis.py` (standard library only).

## Why this might matter

Reasoning benchmarks are normally scored pass/fail. That measure goes blind the moment a
model clears the bar: two problems solved 8/8 look identical however far apart they are. With
current reasoning models sitting above the bar on a lot of material, a growing share of any
such benchmark carries no information.

The reasoning trace is already produced by the same run. Its length is a continuous quantity
that still separates the two problems here after accuracy has saturated, and it costs nothing
extra to record.

## The two problems

Both concern counting configurations of a stereoregular oligomer up to the symmetry that
makes them indistinguishable, resolved by the number of `mm` contacts rather than reported as
a single total. The chemistry vocabulary — meso and racemic dyads, configurational n-ads — is
standard polymer NMR (IUPAC, *Pure Appl. Chem.* **1981**, 53(3), 733–752).

- **Linear**, `verification/verify_linear_C2.py` — 9 dyads in an open chain; the chain has no
  direction, so the group is C₂. Answer `(51, 65, 66, 43, 28, 11, 6, 1, 1)`, total 272, which
  is the value at n = 10 of [OEIS A005418](https://oeis.org/A005418).
- **Cyclic**, `verification/verify_cyclic_D8.py` — 8 dyads around a ring; no distinguished
  starting unit and either face may be viewed, so the group is the full dihedral D₈. Answer
  `(8, 5, 7, 3, 4, 1, 1, 0, 1)`, total 30, the value at n = 8 of
  [OEIS A000029](https://oeis.org/A000029) (binary bracelets). The rotation-only count would
  be 36, [A000031](https://oeis.org/A000031).

The cyclic problem is harder for a structural reason rather than a size one: with an even
number of positions, D₈ has **two conjugacy classes of reflections** with different
fixed-point behaviour. Axes through two opposite positions fix 32 words and admit only even
contact counts; axes through two opposite bond midpoints fix 16 and admit odd ones. Treating
all eight reflections alike gives a clean, plausible, wrong answer.

Each golden answer was verified by three independent routes before any model saw it:
exhaustive enumeration with orbits by canonical form, Burnside's lemma applied bin by bin, and
closed-form combinatorics. Run either script to reproduce; both are standard library only and
assert agreement between the routes.

## What is not in this repository, and why

**The verbatim prompts and the raw model transcripts are withheld.** The problems are in
active use for evaluation, and publishing the exact wording would both contaminate them and
hand over a held-out set. The mathematics is fully specified by the verification scripts —
anyone can regenerate the golden answers independently, which is the part that has to be
checkable. Prompts and transcripts are available on request for peer review.

## Limitations

Read these before citing anything here.

- **One model, one provider**, with no cap on reasoning length. Nothing here generalises to
  other families without measuring them.
- **Reasoning-trace length is a proxy**, and a coarse one. It counts emitted tokens, not
  computation, and it is not comparable across providers without normalisation.
- **n = 8 per problem, two problems.** This is a pilot. The p-value describes this comparison,
  not a general law.
- **It is not shown that the cyclic problem fails under a constrained reasoning budget.** That
  is the natural hypothesis — a problem needing ~10 500 words of serial reasoning ought to
  break when the budget is cut — but it has not been measured here and should not be claimed.

## What would test it properly

1. Sweep the reasoning budget on the same pair. Falsifiable prediction: cyclic accuracy
   degrades before linear accuracy, and the breakpoint tracks the cost measured when
   unconstrained.
2. Repeat across model families, to separate what belongs to the problem from what belongs to
   the provider.
3. Scale the group (C₂ → D₈ → D₁₂ → groups with more conjugacy classes) and test whether cost
   grows with the number of conjugacy classes rather than with group order.

## Data dictionary

`data/dataset.csv`, one row per run. Column names are in Spanish, matching the working
pipeline; the code comments are in Spanish too.

| Column | Meaning |
|---|---|
| `item` | Problem identifier |
| `descripcion` | Problem description |
| `grupo`, `orden_grupo` | Symmetry group and its order |
| `modelo` | Model identifier |
| `run` | Run number |
| `vector` | The nine integers the model returned |
| `correcta` | Exact match against the golden answer |
| `suma`, `suma_golden` | Returned total and correct total |
| `palabras_razonamiento`, `caracteres_razonamiento` | Reasoning-trace length, words and characters |
| `palabras_respuesta` | Length of the final answer |

## Citation

See `CITATION.cff`. Aldo F. Combariza, Universidad de Sucre —
[ORCID 0000-0003-4837-7723](https://orcid.org/0000-0003-4837-7723).
