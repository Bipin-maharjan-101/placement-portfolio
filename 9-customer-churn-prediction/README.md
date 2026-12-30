# Project 9 — Customer Churn Prediction

## Overview
Predicts which subscription customers are likely to churn and values the revenue at risk, so retention spend can be targeted where it pays back. Demonstrates machine-learning classification and commercial interpretation — core skills for data analyst and business analyst roles.

> **Data note:** the dataset is **synthetic**, generated inside `analysis.py` with a fixed random seed (42) so every run reproduces the same numbers. No real customer data is used.

## What it does
- Generates 5,000 synthetic telecom-style customers (tenure, contract, monthly charges, support tickets, payment method, demographics)
- EDA: churn rate by contract type and tenure band
- Trains **Logistic Regression** and **Random Forest** classifiers (75/25 stratified split)
- Evaluates accuracy, precision, recall, ROC-AUC and confusion matrices
- Ranks churn drivers via Random Forest feature importance
- Scores the full base, flags high-risk customers and calculates monthly recurring revenue (MRR) at risk plus a retention-offer scenario
- Saves charts to `charts/`

## Key findings (from running the script)
- Overall churn rate **24.3%** (1,216 of 5,000 customers)
- Contract type is decisive: month-to-month churns at **31.8%** vs **11.5%** on two-year contracts
- Early tenure is the danger zone: **46.9%** churn in the first 6 months, falling to **9.1%** after 4 years
- Best model: **Logistic Regression, ROC-AUC 0.789** (accuracy 79.0%, precision 62.4%, recall 34.9%); Random Forest ROC-AUC 0.749
- Top churn drivers: **tenure** and **monthly charges** (~0.34 importance each), then support tickets (0.10)
- **711 high-risk customers (14.2% of base)** represent **£55,372 MRR at risk** — 17.2% of total MRR (£322,286), or £664,462 annualised
- Retention scenario: saving 25% of at-risk MRR with a £5/customer offer nets **+£10,288/month** after offer cost

## Business recommendations
1. **Onboarding focus:** first-6-months customers churn at ~5x the rate of long-tenure customers — invest in onboarding, early-life check-ins and first-bill support.
2. **Contract migration:** incentivise month-to-month customers onto 12/24-month terms; the churn gap (31.8% → 11.5%) dwarfs any discount cost.
3. **Targeted retention:** score customers monthly and aim save offers at the high-risk segment only, rather than blanket discounts.
4. **Service recovery:** support tickets are the third-strongest driver — a ticket should trigger a proactive retention touchpoint.
5. **Threshold tuning:** recall is modest (34.9%) at the default 0.5 threshold; lowering it catches more churners at the cost of more false alarms — set the threshold from offer cost vs customer value.

## How to run
```bash
pip install pandas numpy matplotlib scikit-learn
python analysis.py
```
Charts are saved to `charts/churn_rates.png` and `charts/model_performance.png`.

## Skills demonstrated
- Machine learning classification and model comparison (scikit-learn)
- Model evaluation: ROC-AUC, precision/recall trade-off, confusion matrices
- Feature importance and driver analysis
- Revenue-at-risk and retention ROI modelling
- Reproducible synthetic data generation
