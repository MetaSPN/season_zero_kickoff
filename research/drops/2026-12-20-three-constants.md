# Drop analysis: "Three constants from one geometric structure" (2026-12-20)

Request: R-20261220-001. Analyzed at the 2026-12-20 production freeze by Claude (Future Radio studio).
Status throughout: **claimed, not verified.** The author, Walter Henrique Alves da Silva (@Faltz009), is named as a source only.

- Post: https://x.com/Faltz009/status/2134656103866630191 (2026-12-20 09:24 ET)
- Repository: https://github.com/faltz009/three-constants at `85de78d` (3 commits, first on 2026-12-19). Baseline: `research/watch-baselines/three-constants-2026-12-20.json`.
- Handling: cloned read-only to an isolated directory; nothing from it was built or run. All numbers below were recomputed independently from the formulas in `paper/three-constants.tex`, with CODATA 2022 values, at 40-digit precision.

## What is claimed

From the Hopf tower built from ℂ, ℍ and 𝕆, with no fitted parameters and no measured inputs:

| Constant | Post's formula | Post's precision |
| :-- | :-- | :-- |
| Fine-structure constant | 1/α ≈ 9π⁵/e³ | 0.5 parts per billion |
| Proton/electron mass ratio | m_p/m_e ≈ 6π⁵ + ζ(5)/30 | 0.25 parts per billion |
| Gravity | ln(m_Pl/m_e) ≈ (27/8)π⁵/e³ | G within its experimental uncertainty |

"Every integer is derived and checked in Lean 4."

## Findings

**1. The post's formulas are leading terms only.** As written, 9π⁵/e³ = 137.1224, which is 630 parts per *million* from 1/α, and (27/8)π⁵/e³ implies a G about 24% too large. The quoted precisions come from correction series given in the paper:
- 1/α = B − [ln(9/4) + 64α² + 88α³]/(3π), with B = 9π⁵/e³, solved self-consistently;
- ln(m_Pl/m_e) = (3/8)B + ζ(5)/10 + 61α² − 10α³.

Recomputed: 1/α = 137.035999109 (−0.50 ppb), and implied G is +0.51 ppm. Both reproduce the repository's own `results/constants.csv`. The mass ratio formula is complete as posted: 1836.152672970 (−0.25 ppb).

**2. Against the measurements, two of the three miss.**
- **1/α:** CODATA 2022 gives 137.035999177(21), a relative uncertainty of 0.15 ppb. The formula is **3.2 standard deviations** away.
- **m_p/m_e:** measured to 0.017 ppb. The formula is **14 standard deviations** away. "0.25 ppb" sounds close, but the measurement is fifteen times sharper than that.
- **G:** known only to about 22 ppm, so +0.51 ppm is well within its uncertainty. This is the easiest of the three tests to pass.

**3. The last integer in each series sets the precision.** Changing the α³ coefficient by one (88 → 87) moves 1/α by about 0.30 ppb. So once the leading terms are within reach, some integer in that slot will land within about 0.15 ppb of any target. In the gravity series, each unit of the α² coefficient moves G by about 106 ppm, and each unit of the α³ coefficient by about 0.8 ppm. The sub-ppb agreement therefore measures how persuasive the *story behind each integer* is (64 charge pairs, 88 = d(d+t), "gravity loses 10 oriented directions"), not the arithmetic. One point in the author's favour: 88 is not the best-fitting integer. 86 would match better (+0.11 ppb), so this coefficient was not tuned to the data after the fact.

**4. The mass formula is the strongest of the three.** 6π⁵ ≈ m_p/m_e is an old observation (Lenz, 1951; the paper says so). The new part is the correction ζ(5)/30. As a look-elsewhere check, I searched 41,020 simple candidates (p·K/q, with K from 14 common constants, p ≤ 40, q ≤ 120). None other than ζ(5)/30 itself lands within the same distance, and about 0.05 would be expected by chance. So this correction is a moderately rare hit for a search of that size. However, the size of the search the author actually ran is unknown, and the result is still 14σ from the measurement.

**5. What the Lean checks.** It uses Lean 4 core only, with no Mathlib: 4 files, 86 theorems, 1,247 lines. A text search found no `sorry`, `admit`, axioms, `native_decide` or external implementations. The studio did not build it.

It proves real statements about natural numbers and rationals. Examples: n(n−1)(n−2)(n+1) = 24 with n > 2 forces n = 3; the trefoil (2,3) is the only torus knot meeting a divisibility condition; anomaly cancellation forces the familiar hypercharges.

It does **not** contain π, e or ζ(5) as real numbers, the three formulas, or anything connecting these integers to α, m_p/m_e or G. "Every integer is derived" should be read this way: given the premises the paper chooses, the integers follow. Whether those premises describe physics is argued in prose, not checked.

**6. The public critique.** A reply on X (@MaxkwTet, source only) called it "geometric numerology" and said the derivations aren't shown rigorously. Findings 3 and 5 support the specific complaint: the physical mapping is not formally derived. Finding 4 is the best reply the author has.

## What would change this assessment

- A prediction of a constant that is **not yet measured** precisely, made before the measurement, using the same integers.
- The correction-series rules fixed in advance, so the coefficients cannot be chosen per constant.
- A Lean statement that connects the integer counts to the formulas, even with π and e as real numbers from Mathlib.

## Cost

$0 in paid services. Agent wall time ≈ 12 minutes. Recomputation took under 1 second of CPU. Tokens were not observable (null).
