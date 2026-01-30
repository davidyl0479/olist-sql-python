# Olist Strategic Audit — 2017–2018 (Internal Strategic Brief)

## Executive Overview

- Total GMV: R\$ 15,375,875.44 | Total Orders: 96,211 | Avg. Ticket (AOV): R\$ 159.81
- Total freight spend: R\$ 2,192,092.88 (≈ 14.3% of GMV).
- Cumulative growth since start: ~672% (growth index = 6.726); average monthly growth ~15%.

The business scaled rapidly, proving demand aggregation at scale. However, unit economics and customer lifecycle signals indicate a model that currently depends on continuous acquisition rather than systematic retention and LTV expansion.

---

## Geography & Market Concentration

- São Paulo dominates the customer base: 40,302 customers, followed by Rio de Janeiro (12,384) and Minas Gerais (11,259). The top three states clearly form the operational core.

![Customer Distribution Map](output/00_customers_map.png)

- Within São Paulo, revenue is heavily concentrated in the São Paulo intermediate region (R\$ 3,446,368.68) and Campinas (R\$ 874,539.46). This creates a high-density corridor where logistics and unit economics are favorable.

![Revenue by SP Intermediate Region](output/00_revenue_by_iregion_boundaries_map.png)

Strategic implication: the Southeast (SP/RJ/MG) is the profit and experience core; expansions beyond that corridor face higher cost-to-serve and weaker conversion unless logistics change.

---

## Revenue Dynamics

1) Monthly Trend and Spike Events

- The monthly series shows steady growth through 2017 with a pronounced inflection in November 2017 (Black Friday / seasonal spike: R\$ 1,153,528.05).
- After the Q4 2017 spike, revenue stabilizes in 2018 at a higher baseline, with modest monthly volatility.

![Monthly Revenue Trend](output/01_monthly_revenue.png)

2) Rolling Average (3-month) — Stability Window

- The 3-month moving average confirms the business reached a new elevated baseline in early 2018, with peak rolling averages observed around Q1–Q2 2018.

![Monthly Revenue vs 3-Month Moving Average](output/02_rolling_revenue.png)

Interpretation: the acquisition engine successfully scaled demand and achieved a higher revenue baseline post-Black Friday 2017, but the later months show signs of stabilization rather than continued supralinear acceleration. Combined with observed shifts in product mix, this suggests growth is increasingly volume-driven and at risk of margin compression.

---

## Customerbase Health (RFM and Cohorts)

1) RFM Segmentation — Behavior Counts

- Standard (everyone else): 65,779 users
- Churned (Recency > 365d): 27,291 users
- Loyal Active User (Recency < 90d & Frequency > 1): 287 users

![User Segments: Loyal vs Churned](output/04_rfm_segments.png)

2) Monetary Tertiles (Bronze / Silver / Gold)

- Bronze total revenue: R\$ 1,553,110.21
- Silver total revenue: R\$ 3,412,607.23
- Gold total revenue: R\$ 10,456,744.33

![Total Revenue by Monetary Segment](output/04_rfm_monetary_segments.png)

Interpretation: the Gold monetary tertile captures the lion's share of GMV despite equal customer counts on the tertile partitioning. This concentration implies the capability to extract high-value transactions exists, but the platform currently lacks scale in converting more users into this high-value cohort.

3) RFM Monetary Distribution by Behavior

- Loyal Active Users (n=287) have mean monetary ~R\$ 322.86 and contribute R\$ 92,661.68 in total.
- Churned users produce a mean monetary of ~R\$ 165.50 but still account for R\$ 4,516,670.11 of GMV due to volume.
- Standard segment mean monetary ~R\$ 164.39 with total revenue R\$ 10,813,129.98.

![Monetary Value Distribution by Segment](output/04_rfm_monetary_stats.png)

Implication: Loyal Active Users are small in absolute count but higher-value on average. The current business captures meaningful revenue from lower-loyalty cohorts (Standard and Churned), indicating a transactional rather than habitual relationship with most customers.

4) Cohort Retention — Acquisition vs Retention

- Cohort heatmap shows meaningful first-month acquisition volumes across 2017–2018, but retention beyond month 1 falls sharply for many cohorts.

![Cohort Analysis - User Retention](output/03_cohort_analysis.png)

- Early cohorts (2017 Q1–Q3) show slightly stronger retention curves than later mass-market cohorts. A subset of cohorts does maintain multi-month engagement, but the dominant signal is rapid drop-off after initial purchase.

Strategic diagnosis: acquisition is efficient at scale, but onboarding, fulfillment, and post-purchase experience are not converting new buyers into repeat customers at scale.

---

## Payments / Order Integrity

- Payment-discrepancy counts are small relative to volume but concentrated in the highest-volume channel:
  - Credit Card: 242 discrepancies vs 73,522 matches (Total 73,764)
  - Boleto: 0 discrepancies out of 19,614
  - Debit Card: 7 discrepancies out of 1,520
  - Combined payments (Credit Card + Voucher): 6 discrepancies out of 2,226

![Order vs Payment Discrepancy](output/00_ordervalue_and_payment.png)

Operational implication: discrepancies are concentrated in credit-card flows (natural given volume), but absolute discrepancy rates are low. Maintain monitoring and root-cause triage for credit flows and combined-payment orders; prioritize fixes that reduce manual reconciliation or failed settlement risk.

---

## Logistics & Regional Unit Economics

- Freight share (aggregate) is ~14.3% of GMV (R\$ 2.19M freight vs R\$ 15.38M GMV). That aggregate masks important regional differences.
- Customer penetration outside the Southeast is low (North and many Northeastern states show single- to low-thousand customer counts). Low density combined with longer routes will raise per-order freight percentages and delivery times.

Strategic geographic observation: core SP/Campinas corridor supports superior freight-to-value ratios and better service metrics by inference; peripheral states present a logistics cost and service-quality challenge that depresses lifetime value and reviews.

---

## Key Strategic Insights

1) Acquisition Engine — Strength
- The company has demonstrated the ability to scale GMV rapidly and aggregate supply/demand across many small sellers. The November 2017 inflection shows clear marketing and seasonal leverage.

2) Retention & LTV — Weakness
- The user base skews transactional. Loyal active users are extremely rare (287), while churned users number 27k+. Cohort retention beyond month 1 is low for many vintages.
- Gold monetary tier concentrates revenue, but the platform has not converted enough users into repeat, high-LTV behavior.

3) Logistics — Constraining Factor
- High geographic concentration (SP/RJ/MG) shows where the model works operationally. Outside that core, economics and expected delivery experience erode retention and reviews.
- Aggregate freight is material; per-region freight differentials are likely the primary driver of the 'leaky bucket'.

4) Payments — Low Immediate Risk, but Operational Attention Required
- Discrepancies exist almost entirely in credit-card flows (by volume). The issue is measurable but small; maintain automation and reconciliation focus to avoid scaling manual costs.

---

## Prioritized Recommendations

1) Stabilize and Convert Core Users
- Invest in retention experiments targeted at the Gold/High-value cohort and at high-propensity repeaters from recent cohorts (e.g., personalized incentives, post-purchase discounts for second purchase within 30 days).
- Build a 90-day reactivation program for the top decile of churned customers by historical monetary value.

2) Logistics-first Expansion Strategy
- Treat SP + Campinas + RJ + MG as the operational core for profitable growth. Prioritize improving vendor SLAs, last-mile partners, and consolidated shipments in this corridor to increase repeat purchase probability.
- For lower-density states, pilot hub-and-spoke consolidation or regional fulfillment partnerships before scaling acquisition spend. Track per-order freight-to-item-value KPIs and limit paid acquisition where freight > acceptable threshold.

3) Monetization & Product Mix
- Focus assortment and merchandising to grow the share of higher-AOV categories among existing customers (cross-sell complementary products to Gold and near-Gold customers).
- Test a small set of differentiated shipping options (faster paid delivery vs economy) to capture willingness to pay in dense regions and reduce cancel/churn due to long waits.

4) Operational Controls
- Automate reconciliation and chargeback workflows for credit-card transactions to reduce the small but material discrepancy exposure as volumes grow.
- Instrument detailed per-order freight and delivery-time telemetry to quantify the logistic leak by state and by seller.

---

## Conclusion

The marketplace has proven demand aggregation and can scale GMV quickly, but its long-term economics depend on converting transactional buyers into repeat customers within the high-density operational core. The immediate strategic focus should be on (1) retention programs targeted at converting more buyers into the Gold/high-LTV cohort, (2) hardening logistics and fulfillment in the Southeast where unit economics are favorable, and (3) controlling payment and freight operational costs so acquisition spend compounds into sustainable LTV growth rather than replacing churned users.

End of brief.