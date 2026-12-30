"""
Project 9: Customer Churn Prediction
=====================================
Predicts which subscription customers are likely to churn, using a
clearly-labelled SYNTHETIC telecom-style dataset generated in this script
(fixed random seed, so results are reproducible). No real customer data
is used and no real-world claims are made.

Skills: Machine learning classification, EDA, model evaluation,
        feature importance, retention / revenue-at-risk analysis
Tools:  Python, Pandas, NumPy, Matplotlib, scikit-learn
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SEED = 42
CHART_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "charts")
os.makedirs(CHART_DIR, exist_ok=True)

# ── 1. SYNTHETIC DATA (seeded, reproducible) ─────────────────────────────────
# Churn probability is driven by tenure, contract type, monthly charges,
# support tickets and payment method — the usual telecom churn signals.

rng = np.random.default_rng(SEED)
N = 5000

tenure = rng.integers(1, 73, N)                       # months
contract = rng.choice(["Month-to-month", "One year", "Two year"], N,
                      p=[0.55, 0.25, 0.20])
monthly_charges = np.round(rng.normal(65, 25, N).clip(18, 120), 2)
support_tickets = rng.poisson(1.2, N)
payment = rng.choice(["Direct debit", "Card", "Bank transfer"], N,
                     p=[0.5, 0.35, 0.15])
senior = rng.binomial(1, 0.16, N)
partner = rng.binomial(1, 0.48, N)
internet = rng.choice(["Fibre", "DSL", "None"], N, p=[0.45, 0.40, 0.15])

logit = (
    -0.9
    - 0.045 * tenure
    + np.where(contract == "Month-to-month", 1.15,
               np.where(contract == "One year", 0.15, -0.55))
    + 0.018 * (monthly_charges - 65)
    + 0.42 * support_tickets
    + np.where(payment == "Direct debit", -0.35, 0.25)
    + 0.25 * senior
    - 0.30 * partner
    + np.where(internet == "Fibre", 0.20, 0.0)
)
churn_prob = 1 / (1 + np.exp(-logit))
churn = rng.binomial(1, churn_prob)

df = pd.DataFrame({
    "tenure_months": tenure,
    "contract": contract,
    "monthly_charges_gbp": monthly_charges,
    "support_tickets_6m": support_tickets,
    "payment_method": payment,
    "senior_citizen": senior,
    "has_partner": partner,
    "internet_service": internet,
    "churned": churn,
})

print("=" * 70)
print("PROJECT 9 — CUSTOMER CHURN PREDICTION (synthetic data, seed=42)")
print("=" * 70)
print(f"Customers: {len(df):,}   Churned: {df['churned'].sum():,} "
      f"({df['churned'].mean():.1%})")
print("\nChurn rate by contract:")
print(df.groupby("contract")["churned"].agg(["count", "mean"]).round(3))
print("\nChurn rate by tenure band:")
df["tenure_band"] = pd.cut(df["tenure_months"], [0, 6, 12, 24, 48, 72],
                           labels=["0-6m", "7-12m", "13-24m", "25-48m", "49m+"])
print(df.groupby("tenure_band", observed=True)["churned"].mean().round(3))

# ── 2. MODELLING ──────────────────────────────────────────────────────────────
X = pd.get_dummies(df.drop(columns=["churned", "tenure_band"]), drop_first=True)
y = df["churned"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=SEED, stratify=y)

models = {
    "Logistic Regression": make_pipeline(
        StandardScaler(), LogisticRegression(max_iter=1000)),
    "Random Forest": RandomForestClassifier(
        n_estimators=300, random_state=SEED, n_jobs=-1),
}

results = {}
for name, model in models.items():
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    proba = model.predict_proba(X_test)[:, 1]
    results[name] = {
        "model": model, "pred": pred, "proba": proba,
        "accuracy": accuracy_score(y_test, pred),
        "precision": precision_score(y_test, pred),
        "recall": recall_score(y_test, pred),
        "roc_auc": roc_auc_score(y_test, proba),
    }
    print(f"\n{name}: accuracy={results[name]['accuracy']:.3f}  "
          f"precision={results[name]['precision']:.3f}  "
          f"recall={results[name]['recall']:.3f}  "
          f"ROC-AUC={results[name]['roc_auc']:.3f}")
    print("Confusion matrix [[TN, FP], [FN, TP]]:")
    print(confusion_matrix(y_test, pred))

best_name = max(results, key=lambda k: results[k]["roc_auc"])
best = results[best_name]
print(f"\nBest model by ROC-AUC: {best_name} ({best['roc_auc']:.3f})")

rf = results["Random Forest"]["model"]
importance = (pd.Series(rf.feature_importances_, index=X.columns)
              .sort_values(ascending=False))
print("\nTop feature importances (Random Forest):")
print(importance.head(8).round(3))

# ── 3. BUSINESS IMPACT: REVENUE AT RISK ──────────────────────────────────────
# Score the full base with the best model; flag high-risk customers and
# value the monthly recurring revenue (MRR) they represent.
df["churn_risk_score"] = best["model"].predict_proba(X)[:, 1]
high_risk = df[df["churn_risk_score"] >= 0.5]
mrr_total = df["monthly_charges_gbp"].sum()
mrr_at_risk = high_risk["monthly_charges_gbp"].sum()
print(f"\nHigh-risk customers (score >= 0.50): {len(high_risk):,} "
      f"({len(high_risk) / len(df):.1%} of base)")
print(f"Total MRR: £{mrr_total:,.0f}   MRR at risk: £{mrr_at_risk:,.0f} "
      f"({mrr_at_risk / mrr_total:.1%})")
print(f"Annualised revenue at risk: £{mrr_at_risk * 12:,.0f}")
# Illustrative retention scenario: save 25% of high-risk MRR with a
# targeted offer costing £5/customer/month.
saved = mrr_at_risk * 0.25
offer_cost = len(high_risk) * 5
print(f"Retention scenario (save 25% of at-risk MRR, £5/customer offer): "
      f"saves £{saved:,.0f}/month for £{offer_cost:,.0f}/month cost "
      f"= net £{saved - offer_cost:,.0f}/month")

# ── 4. CHARTS ─────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
df.groupby("contract")["churned"].mean().plot(
    kind="bar", ax=axes[0], color="#c0392b", edgecolor="white")
axes[0].set_title("Churn rate by contract type")
axes[0].set_ylabel("Churn rate")
axes[0].tick_params(axis="x", rotation=15)
df.groupby("tenure_band", observed=True)["churned"].mean().plot(
    kind="bar", ax=axes[1], color="#2471a3", edgecolor="white")
axes[1].set_title("Churn rate by tenure band")
axes[1].set_ylabel("Churn rate")
axes[1].tick_params(axis="x", rotation=0)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "churn_rates.png"), dpi=150)
plt.close()

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
for name, res in results.items():
    fpr, tpr, _ = roc_curve(y_test, res["proba"])
    axes[0].plot(fpr, tpr, label=f"{name} (AUC={res['roc_auc']:.3f})")
axes[0].plot([0, 1], [0, 1], "--", color="grey")
axes[0].set_xlabel("False positive rate")
axes[0].set_ylabel("True positive rate")
axes[0].set_title("ROC curves (test set)")
axes[0].legend(fontsize=8)
importance.head(8).iloc[::-1].plot(
    kind="barh", ax=axes[1], color="#1e8449", edgecolor="white")
axes[1].set_title("Top churn drivers (Random Forest)")
axes[1].set_xlabel("Feature importance")
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "model_performance.png"), dpi=150)
plt.close()

print(f"\nCharts saved to {CHART_DIR}/")
print("Done.")
