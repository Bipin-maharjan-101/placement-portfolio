"""
Project 10: A/B Testing — Marketing Landing Page Analysis
===========================================================
Analyses a SYNTHETIC e-commerce A/B test (fixed random seed, generated in
this script — no real experiment data). A redesigned checkout page
(variant B) is tested against the current page (control A).

Skills: Hypothesis testing, confidence intervals, statistical power /
        sample-size calculation, revenue impact estimation
Tools:  Python, Pandas, NumPy, Matplotlib, SciPy
"""

import os
from math import ceil, sqrt

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

SEED = 42
CHART_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "charts")
os.makedirs(CHART_DIR, exist_ok=True)

# ── 1. SYNTHETIC EXPERIMENT DATA (seeded, reproducible) ──────────────────────
rng = np.random.default_rng(SEED)
N_PER_GROUP = 12_000
TRUE_RATE_A = 0.118   # control conversion rate used to simulate
TRUE_RATE_B = 0.132   # variant conversion rate used to simulate
AVG_ORDER_VALUE = 46.50  # £

conv_a = rng.binomial(1, TRUE_RATE_A, N_PER_GROUP)
conv_b = rng.binomial(1, TRUE_RATE_B, N_PER_GROUP)
x_a, x_b = conv_a.sum(), conv_b.sum()
n_a = n_b = N_PER_GROUP
p_a, p_b = x_a / n_a, x_b / n_b
lift = p_b - p_a
rel_lift = lift / p_a

print("=" * 70)
print("PROJECT 10 — A/B TEST ANALYSIS (synthetic data, seed=42)")
print("=" * 70)
print(f"Control A: {x_a:,} conversions / {n_a:,} visitors = {p_a:.2%}")
print(f"Variant B: {x_b:,} conversions / {n_b:,} visitors = {p_b:.2%}")
print(f"Absolute lift: {lift:+.2%}   Relative lift: {rel_lift:+.1%}")

# ── 2. TWO-PROPORTION Z-TEST ──────────────────────────────────────────────────
p_pool = (x_a + x_b) / (n_a + n_b)
se_pool = sqrt(p_pool * (1 - p_pool) * (1 / n_a + 1 / n_b))
z = lift / se_pool
p_value = 2 * (1 - stats.norm.cdf(abs(z)))          # two-sided
print(f"\nTwo-proportion z-test: z = {z:.3f}, p-value = {p_value:.4f}")
print("Result:", "STATISTICALLY SIGNIFICANT at 5% level"
      if p_value < 0.05 else "NOT significant at 5% level")

# ── 3. CONFIDENCE INTERVALS ───────────────────────────────────────────────────
def rate_ci(x, n, conf=0.95):
    p = x / n
    se = sqrt(p * (1 - p) / n)
    margin = stats.norm.ppf(1 - (1 - conf) / 2) * se
    return p - margin, p + margin

ci_a, ci_b = rate_ci(x_a, n_a), rate_ci(x_b, n_b)
se_diff = sqrt(p_a * (1 - p_a) / n_a + p_b * (1 - p_b) / n_b)
ci_lift = (lift - 1.96 * se_diff, lift + 1.96 * se_diff)
print(f"\n95% CI control rate: [{ci_a[0]:.2%}, {ci_a[1]:.2%}]")
print(f"95% CI variant rate: [{ci_b[0]:.2%}, {ci_b[1]:.2%}]")
print(f"95% CI for lift:     [{ci_lift[0]:+.2%}, {ci_lift[1]:+.2%}]")

# ── 4. POWER / SAMPLE SIZE ────────────────────────────────────────────────────
# Sample size per group needed to detect a minimum detectable effect (MDE)
# of 1 percentage point from the control rate, 80% power, 5% significance.
def required_n(p1, mde, alpha=0.05, power=0.80):
    p2 = p1 + mde
    z_a = stats.norm.ppf(1 - alpha / 2)
    z_b = stats.norm.ppf(power)
    p_bar = (p1 + p2) / 2
    n = ((z_a * sqrt(2 * p_bar * (1 - p_bar))
          + z_b * sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2) / mde ** 2
    return ceil(n)

for mde in (0.005, 0.01, 0.015):
    print(f"Sample size per group to detect {mde:.1%} lift "
          f"(80% power): {required_n(p_a, mde):,}")

# Achieved power for the observed effect at the actual sample size
se_alt = sqrt(p_a * (1 - p_a) / n_a + p_b * (1 - p_b) / n_b)
achieved_power = stats.norm.cdf(abs(lift) / se_alt - 1.96)
print(f"Achieved power for observed lift at n={n_a:,}/group: "
      f"{achieved_power:.1%}")

# ── 5. REVENUE IMPACT ─────────────────────────────────────────────────────────
MONTHLY_VISITORS = 180_000
extra_orders = MONTHLY_VISITORS * lift
extra_revenue = extra_orders * AVG_ORDER_VALUE
ci_revenue = (MONTHLY_VISITORS * ci_lift[0] * AVG_ORDER_VALUE,
              MONTHLY_VISITORS * ci_lift[1] * AVG_ORDER_VALUE)
print(f"\nAt {MONTHLY_VISITORS:,} visitors/month and £{AVG_ORDER_VALUE:.2f} "
      f"average order value:")
print(f"Extra orders/month: {extra_orders:,.0f}")
print(f"Extra revenue/month: £{extra_revenue:,.0f} "
      f"(95% CI £{ci_revenue[0]:,.0f} to £{ci_revenue[1]:,.0f})")
print(f"Extra revenue/year:  £{extra_revenue * 12:,.0f}")

# ── 6. CHARTS ─────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
rates = [p_a * 100, p_b * 100]
errors = [(p_a - ci_a[0]) * 100, (p_b - ci_b[0]) * 100]
axes[0].bar(["Control A", "Variant B"], rates, yerr=errors, capsize=6,
            color=["#7f8c8d", "#1e8449"], edgecolor="white")
axes[0].set_ylabel("Conversion rate (%)")
axes[0].set_title("Conversion rate with 95% CI")
for i, r in enumerate(rates):
    axes[0].text(i, r + errors[i] + 0.15, f"{r:.2f}%", ha="center")

# Simulated cumulative conversion over the test (14 days) — shows the
# variant pulling ahead and stabilising, a standard experiment sanity check.
days = np.arange(1, 15)
cum_a = np.cumsum(rng.binomial(n_a // 14, TRUE_RATE_A, 14)) / (days * (n_a // 14))
cum_b = np.cumsum(rng.binomial(n_b // 14, TRUE_RATE_B, 14)) / (days * (n_b // 14))
axes[1].plot(days, cum_a * 100, marker="o", label="Control A", color="#7f8c8d")
axes[1].plot(days, cum_b * 100, marker="o", label="Variant B", color="#1e8449")
axes[1].set_xlabel("Day of test")
axes[1].set_ylabel("Cumulative conversion rate (%)")
axes[1].set_title("Cumulative conversion over 14 days (simulated)")
axes[1].legend(fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "ab_test_results.png"), dpi=150)
plt.close()

print(f"\nCharts saved to {CHART_DIR}/")
print("Done.")
