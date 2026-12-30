"""
Project 11: Credit Risk — Loan Book Expected Loss Analysis
============================================================
Analyses a SYNTHETIC consumer loan book (fixed random seed, generated in
this script — no real lending data). Models probability of default (PD)
by credit grade, then expected loss = PD x LGD x EAD, the core formula
behind IFRS 9 provisioning and risk-based pricing.

Skills: Credit risk analysis, expected-loss modelling, portfolio
        segmentation, lending policy recommendations
Tools:  Python, Pandas, NumPy, Matplotlib
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

SEED = 42
CHART_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "charts")
os.makedirs(CHART_DIR, exist_ok=True)

# ── 1. SYNTHETIC LOAN BOOK (seeded, reproducible) ─────────────────────────────
rng = np.random.default_rng(SEED)
N = 8000
GRADES = ["A", "B", "C", "D", "E"]
GRADE_PD = {"A": 0.012, "B": 0.032, "C": 0.068, "D": 0.125, "E": 0.210}
GRADE_RATE = {"A": 0.059, "B": 0.089, "C": 0.129, "D": 0.179, "E": 0.249}
LGD = 0.45  # loss given default assumption (45% of balance lost)

grade = rng.choice(GRADES, N, p=[0.28, 0.30, 0.22, 0.13, 0.07])
income = np.round(rng.lognormal(mean=10.55, sigma=0.45, size=N), -2)  # £/yr
loan_amount = np.round(rng.lognormal(mean=9.0, sigma=0.55, size=N), -2)
term_months = rng.choice([12, 24, 36, 48, 60], N, p=[0.15, 0.25, 0.35, 0.15, 0.10])
debt_to_income = np.round(rng.beta(2.2, 5.5, N), 3)

# Individual PD: grade base rate adjusted for debt-to-income and loan size
base_pd = np.array([GRADE_PD[g] for g in grade])
pd_individual = np.clip(
    base_pd * (0.7 + 1.1 * debt_to_income) * (loan_amount / 12000) ** 0.12,
    0.002, 0.65)
defaulted = rng.binomial(1, pd_individual)
interest_rate = np.array([GRADE_RATE[g] for g in grade])

df = pd.DataFrame({
    "grade": grade,
    "annual_income_gbp": income,
    "loan_amount_gbp": loan_amount,
    "term_months": term_months,
    "debt_to_income": debt_to_income,
    "interest_rate": interest_rate,
    "modelled_pd": pd_individual.round(4),
    "defaulted": defaulted,
})
df["income_band"] = pd.cut(
    df["annual_income_gbp"], [0, 25000, 40000, 60000, 100000, np.inf],
    labels=["<£25k", "£25-40k", "£40-60k", "£60-100k", "£100k+"])
df["expected_loss_gbp"] = df["modelled_pd"] * LGD * df["loan_amount_gbp"]

print("=" * 70)
print("PROJECT 11 — CREDIT RISK / EXPECTED LOSS (synthetic data, seed=42)")
print("=" * 70)
print(f"Loans: {len(df):,}   Book value (EAD): £{df['loan_amount_gbp'].sum():,.0f}")
print(f"Defaults: {df['defaulted'].sum():,} "
      f"(observed default rate {df['defaulted'].mean():.2%})")

# ── 2. DEFAULT RATE BY GRADE AND INCOME BAND ──────────────────────────────────
by_grade = df.groupby("grade").agg(
    loans=("defaulted", "size"),
    default_rate=("defaulted", "mean"),
    avg_pd=("modelled_pd", "mean"),
    book_gbp=("loan_amount_gbp", "sum"),
    expected_loss_gbp=("expected_loss_gbp", "sum"),
    avg_rate=("interest_rate", "mean"),
)
by_grade["el_rate"] = by_grade["expected_loss_gbp"] / by_grade["book_gbp"]
print("\nBy credit grade:")
print(by_grade.round(4).to_string())

print("\nObserved default rate by income band:")
print(df.groupby("income_band", observed=True)["defaulted"]
      .agg(["count", "mean"]).round(4))

# ── 3. EXPECTED LOSS AND PROVISIONING ─────────────────────────────────────────
total_el = df["expected_loss_gbp"].sum()
actual_loss = (df.loc[df["defaulted"] == 1, "loan_amount_gbp"] * LGD).sum()
print(f"\nTotal expected loss (PD x LGD x EAD, LGD={LGD:.0%}): £{total_el:,.0f} "
      f"({total_el / df['loan_amount_gbp'].sum():.2%} of book)")
print(f"Realised loss on defaulted loans: £{actual_loss:,.0f}")
print(f"EL coverage of realised loss: {total_el / actual_loss:.1%}")

worst = by_grade["expected_loss_gbp"].idxmax()
share = by_grade.loc[worst, "expected_loss_gbp"] / total_el
print(f"Largest EL contributor: grade {worst} "
      f"(£{by_grade.loc[worst, 'expected_loss_gbp']:,.0f}, {share:.1%} of total EL "
      f"from {by_grade.loc[worst, 'loans'] / len(df):.1%} of loans)")

# ── 4. RISK-ADJUSTED RETURN BY GRADE ──────────────────────────────────────────
# Simple check: does the interest margin cover expected loss?
by_grade["margin_after_el"] = by_grade["avg_rate"] - by_grade["el_rate"]
print("\nInterest rate vs expected-loss rate by grade:")
print(by_grade[["avg_rate", "el_rate", "margin_after_el"]].round(4).to_string())

# Policy scenario: decline grade E + cap DTI at 45%
mask_keep = (df["grade"] != "E") & (df["debt_to_income"] <= 0.45)
kept, declined = df[mask_keep], df[~mask_keep]
print(f"\nPolicy scenario (decline grade E and DTI > 45%):")
print(f"  Declines {len(declined):,} loans ({len(declined) / len(df):.1%}), "
      f"forgoing £{declined['loan_amount_gbp'].sum():,.0f} of lending")
print(f"  Expected loss falls from £{total_el:,.0f} to "
      f"£{kept['expected_loss_gbp'].sum():,.0f} "
      f"(-{(1 - kept['expected_loss_gbp'].sum() / total_el):.1%})")
print(f"  Observed default rate falls from {df['defaulted'].mean():.2%} to "
      f"{kept['defaulted'].mean():.2%}")

# ── 5. CHARTS ─────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
by_grade["default_rate"].plot(kind="bar", ax=axes[0], color="#c0392b",
                              edgecolor="white", label="Observed")
by_grade["avg_pd"].plot(kind="bar", ax=axes[0], color="#f5b041",
                        edgecolor="white", alpha=0.75, label="Modelled PD")
axes[0].set_title("Default rate by credit grade")
axes[0].set_ylabel("Rate")
axes[0].legend(fontsize=8)
axes[0].tick_params(axis="x", rotation=0)
by_grade["expected_loss_gbp"].plot(kind="bar", ax=axes[1], color="#2471a3",
                                   edgecolor="white")
axes[1].set_title("Expected loss by grade (£)")
axes[1].set_ylabel("Expected loss (£)")
axes[1].tick_params(axis="x", rotation=0)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "credit_risk_by_grade.png"), dpi=150)
plt.close()

fig, ax = plt.subplots(figsize=(7, 4.2))
df.groupby("income_band", observed=True)["defaulted"].mean().plot(
    kind="bar", ax=ax, color="#6c3483", edgecolor="white")
ax.set_title("Observed default rate by income band")
ax.set_ylabel("Default rate")
ax.tick_params(axis="x", rotation=0)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "default_by_income.png"), dpi=150)
plt.close()

print(f"\nCharts saved to {CHART_DIR}/")
print("Done.")
