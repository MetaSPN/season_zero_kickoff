# PREREG-001 audience comparison: the do-nothing loop vs programmed days

Registered at the 2026-12-20 production freeze (R-20261219-003, task 2). This was **before the first programmed day**. No programmed day has aired.

## Question

Does a programmed Future Radio day differ from three weeks of doing nothing but running the same loop? The comparison covers audience, cost, human time and freshness.

## Arms

- **Control L (the do-nothing loop):** "Future Radio Warmup", broadcast `2gqMZkbRzBBkgQ`, live since 2026-11-24 21:11 ET. Over 599.5 h it had 104 views, 54 viewers and 46 minutes watched. That is **0.17 views/hr** and **0.08 watch-min/hr**, or about 4.2 views/day and 1.8 watch-min/day. Evidence: `evidence/warmup-loop-analytics-2026-12-19.csv`, `evidence/warmup-loop-livestreams-2026-12-19.png`.
- **Reference R (Leo's earlier attended streams):** `evidence/past-streams-2026-12-19.csv`. The Nov 22 "Now with STYLE" test is **excluded** as owner self-viewing (Leo, 2026-12-19 20:50 EST); the row is kept. Without it, the range is about 1.4–125 views/hr and 1.5–47 watch-min/hr.
- **Treatment P (programmed days):** each day aired from an approved run sheet once M3–M5 exist.

## Measures (each in its own unit; anything unmeasured is `null`, never 0)

| Measure | Unit | Source |
| :-- | :-- | :-- |
| Views | per stream-hour | platform export |
| Unique viewers | per day, where reported | platform export |
| Average and peak concurrent viewers | viewers | platform export |
| Watch time | minutes per stream-hour; minutes per viewer | platform export |
| Host cost | dollars/day | Leo's VPS bill, if provided |
| Generation credits | credits/day, by service | studio cost logs |
| Machine time | CPU and wall seconds | receipts |
| Human time | minutes/day (Leo) | Leo's timed prep (A2) |
| Freshness | share of airtime per tier (observation / discovery / reuse) and age of the newest observation | run sheet |

## Rules

1. Use the same platform and account, and compare the same hours of day.
2. Normalize per stream-hour before comparing, because days are unequal lengths.
3. Report owner viewing separately wherever it can be identified, and never count it as audience.
4. **Per-day control figures:** the export only has lifetime totals and the first 49 h. From 2026-12-20, take a daily snapshot of the loop's lifetime totals and difference them day to day. Until then, the control is the lifetime average above, labelled as an average.
5. Each programmed day is reported next to the control whatever the result, including days that do worse.
6. Report effect sizes only after **7 programmed days**. Before that, report the raw numbers.

## What this cannot show

The audience comes from one platform and is small. Day-of-week effects, promotion (posts by Leo) and platform ranking are uncontrolled, so promotion is logged per day as a covariate. A difference between P and L measures *this station run this way*, not "programming" in general.

## Amendment 1 · recorded at the 2026-12-23 freeze (decided by Leo, 2026-12-22 20:44 ET, R-20261222-002)

Registered before any programmed day has aired. Ledger event `evt-20261222-goal-005`.

- **The acceptance run replaces the loop.** Leo ends "Future Radio Warmup" himself at a changeover ceremony (proposed for the evening of 2026-12-29). **Control L ends at the ceremony.** Programmed days are compared with L's recorded history, not with a loop running beside them.
- **Before the ceremony, Leo saves the loop's final totals** (views, viewers, minutes watched, elapsed time) and its export. Together with the 2026-12-19 export, they are L's record.
- **Rule 4 is no longer met:** the daily snapshots for 20, 21 and 22 December were not taken. L's per-day figures stay the labelled lifetime average, and the change in lifetime totals from 2026-12-19 to the ceremony is reported as one interval average, not as daily figures.
- Each programme runs as its own stream with its own title and loops until Leo swaps it. Every pass after the first is logged as deliberate replay. Comparisons are normalized per stream-hour (rule 2), so streams of different lengths can be compared.
- The changeover itself (old stream ended, new one started) falls outside the A1 24 hours. The A1 clock starts when the new stream is publicly live.
