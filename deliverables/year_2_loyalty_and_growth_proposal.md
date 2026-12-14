# Year 2 Multi-Pet Loyalty & Family Boarding Discount Proposal

* **Analytical Scope:** 2026 Paid Billing Ledger (`portfolio_service_billings.csv`, $n = 1,631$ paid invoices across 89 active households)
* **Database Governance View:** `vw_multi_pet_households` (`sql/06_service_billings_and_revenue_views.sql`)
* **Operational Integration:** Convertible PVC Run Dividers (`RUN-MD-01` / `RUN-LG-01`) & Chicago/Portage Park Retention Strategy

---

## 1. Statistical Hypothesis Testing: Multi-Pet vs. Single-Pet Households

To validate whether multi-pet households merit a dedicated Year 2 loyalty budget, parametric (**Welch's t-test**) and non-parametric (**Mann-Whitney U**) tests were executed alongside **Spearman rank correlation** on household pet count vs. annual booking frequency:

| Household Segment | Households ($n$) | Mean Annual Spend | Median Annual Spend | Revenue Share (%) | Statistical Test Result |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Single-Pet Household (1 Pet)** | 25 | $1,791.28 | $1,611.06 | 14.6% | Baseline Reference Cohort |
| **Multi-Pet Household (2+ Pets)** | 64 | **$4,104.00** | **$3,846.34** | **85.4%** | **2.29× LTV Lift** ($t = 9.481, p = 1.61e-14$; $U = 1496, p = 1.08e-10$) |

* **Booking Frequency Correlation:** Household pet count exhibits a strong positive monotonic correlation with annual visit frequency (**Spearman $\rho = 0.910, p = 5.38e-35$**), confirming multi-pet families anchor recurring baseline occupancy outside peak holiday weeks.

---

## 2. Year 2 Tiered Loyalty Structure & Budget Allocation

* **Gold Multi-Pet Tier (10% Shared-Run Boarding Discount):** Covers **4 households** with 2 distinct pets and `< $2,500` annual spend (Gross Rebate Budget: **$727.45**).
* **Platinum Family Tier (15% Multi-Pet Boarding Discount):** Covers **60 households** with 3+ distinct pets or `>= $2,500` annual spend (Gross Rebate Budget: **$30,288.02**).
* **Shared-Run Operational Labor Offset (-$8,793.60):** Utilizing removable PVC run dividers (`RUN-MD-01` / `RUN-LG-01`) for concurrent family stays (`27` concurrent multi-pet dates in Year 1) saves `~$8.00/night` in dual-enclosure sanitation labor, reducing net program cost to **$22,221.88**.

---

## 3. Retention Lift ROI Sensitivity Model

![Year 2 Loyalty ROI Model](../diagrams/15_year2_loyalty_roi_model.png)

| Retention & Visit Frequency Lift Scenario | Incremental Annual Revenue | Net Program Cost (After Labor Offset) | Net Financial Gain | Program ROI (%) |
| :--- | :---: | :---: | :---: | :---: |
| **Conservative (+5% Repeat Lift)** | +$13,132.80 | $22,221.88 | **+$-9,089.07** | **-41%** |
| **Base Case (+10% Repeat Lift)** | +$26,265.61 | $22,221.88 | **+$4,043.73** | **18%** |
| **Upside (+15% Repeat Lift)** | +$39,398.41 | $22,221.88 | **+$17,176.54** | **77%** |
