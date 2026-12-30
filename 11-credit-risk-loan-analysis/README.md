# Project 11 — Credit Risk: Loan Book Expected Loss Analysis

## Overview
Models expected loss on a consumer loan book using the core credit-risk formula **Expected Loss = PD × LGD × EAD** (probability of default × loss given default × exposure at default) — the basis of IFRS 9 provisioning and risk-based pricing in banks and lenders.

> **Data note:** the loan book is **synthetic**, generated inside `analysis.py` with a fixed random seed (42). No real lending data is used.

## What it does
- Generates 8,000 synthetic loans across credit grades A–E (income, loan amount, term, debt-to-income, interest rate)
- Individual PD from grade base rate adjusted for debt-to-income and loan size; defaults simulated from PD
- Observed default rate by grade and by income band (model validation)
- Expected loss by grade at 45% LGD, compared with realised loss
- Risk-adjusted margin check: interest rate vs expected-loss rate by grade
- Lending-policy scenario: decline grade E and debt-to-income above 45%
- Saves charts to `charts/`

## Key findings (from running the script)
- Book value **£76.9m** across 8,000 loans; observed default rate **5.60%** (448 defaults)
- Default rate rises steeply with grade: **A 1.26% → B 3.13% → C 6.32% → D 12.03% → E 20.45%**, tracking modelled PD closely (good calibration)
- Income band alone barely separates risk (4.95%–6.36% across bands) — grade and debt-to-income carry the signal, a useful reminder that affordability ≠ creditworthiness
- Total expected loss **£2,014,660 (2.62% of book)**, covering **99.8%** of the £2,019,375 realised loss — the provision would have been adequate
- Grade D is the largest expected-loss contributor: **£552,542 (27.4% of total EL)** from just 12.9% of loans
- Every grade's interest rate covers its expected-loss rate (e.g. grade E: 24.9% rate vs 9.46% EL rate), so pricing is risk-compensating before funding/operating costs
- Policy scenario (decline grade E + DTI > 45%): declines 21.3% of loans but cuts expected loss **39.3%** (£2.01m → £1.22m) and the default rate to **4.22%**

## Lending policy recommendations
1. **Tighten the tail, not the whole book:** grade E + high-DTI lending drives a disproportionate share of expected loss; the scenario above removes 39% of EL while keeping 79% of volume.
2. **Price for risk, then verify:** keep grade-level margin-after-EL positive after funding and operating costs, not just against EL — recheck quarterly as PDs drift.
3. **Provision by grade:** IFRS 9-style provisions should follow the EL-by-grade profile (D and C dominate), not a flat % of book.
4. **Monitor calibration:** compare observed vs modelled PD by grade monthly; a widening gap is an early warning of portfolio deterioration.
5. **Don't underwrite on income alone:** income band showed weak separation — combine grade, DTI and affordability checks.

## How to run
```bash
pip install pandas numpy matplotlib
python analysis.py
```
Charts are saved to `charts/credit_risk_by_grade.png` and `charts/default_by_income.png`.

## Skills demonstrated
- Credit risk modelling (PD / LGD / EAD, expected loss)
- Portfolio segmentation and concentration analysis
- Model calibration checking (observed vs predicted default)
- Risk-based pricing and margin analysis
- Policy scenario / sensitivity analysis
