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
