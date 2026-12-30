# Project 10 — A/B Testing: Marketing Landing Page Analysis

## Overview
Analyses an e-commerce checkout-page A/B test end to end — significance testing, confidence intervals, power/sample-size calculations and revenue impact — and ends with a ship / don't-ship decision. Mirrors the experimentation analysis expected in marketing analytics and business analyst roles.

> **Data note:** the experiment data is **synthetic**, generated inside `analysis.py` with a fixed random seed (42). No real experiment data is used.

## What it does
- Simulates 12,000 visitors per group: control page A vs redesigned checkout B
- Conversion rates and absolute/relative lift
- **Two-proportion z-test** for statistical significance
- 95% confidence intervals for each rate and for the lift
- **Power analysis:** sample size per group needed to detect 0.5 / 1.0 / 1.5 percentage-point lifts at 80% power, plus achieved power
- Revenue impact at 180,000 visitors/month and £46.50 average order value, with confidence interval
- Saves charts to `charts/`

## Key findings (from running the script)
- Control A converted at **11.47%** (1,376/12,000); variant B at **13.28%** (1,593/12,000)
- **Absolute lift +1.81 percentage points (+15.8% relative)**
- Two-proportion z-test: **z = 4.254, p < 0.0001** — statistically significant at the 5% level
- 95% CI for the lift: **[+0.98%, +2.64%]** — the whole interval is positive
- Achieved power for the observed effect: **98.9%**
- Detecting a smaller 1.0-point lift would need **16,536 visitors per group**; a 0.5-point lift would need 64,950 per group
- Revenue impact: **+3,255 orders/month**, worth **£151,358/month** (95% CI £81,652–£221,063), or ~**£1.82m/year**

## Decision recommendation
**Ship variant B.** The lift is statistically significant, the confidence interval excludes zero by a wide margin, and even the pessimistic end of the revenue interval (£81,652/month) is material. Before full rollout:
1. Check guardrail metrics (average order value, refund rate, page load time) for regressions the conversion rate alone would hide.
2. Roll out progressively (e.g. 10% → 50% → 100%) while monitoring for novelty effects wearing off.
3. Pre-register the next test's minimum detectable effect and sample size using the power table in this project — a 0.5-point effect needs ~5x the traffic of this test.

## How to run
```bash
pip install numpy matplotlib scipy
python analysis.py
```
Charts are saved to `charts/ab_test_results.png`.

## Skills demonstrated
- Hypothesis testing (two-proportion z-test) and p-value interpretation
- Confidence intervals for rates and differences
- Statistical power and sample-size calculation
- Translating experiment results into revenue impact
- Evidence-based ship / don't-ship decision making
