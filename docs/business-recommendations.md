# Business recommendations

## Start with delivery reliability

Among delivered orders with a valid review and known timing, 3,983 of 6,381 late orders received a rating of 1 or 2 (62.42%). For on-time orders, that was 8,289 of 89,443 (9.27%). The late group accounts for 6.66% of the eligible orders and 32.46% of their low reviews. This makes it a focused group for investigation. The historical gap does not estimate how many reviews an intervention would improve. [Delivery counts](../results/delivery_reviews.csv)

| Owner | Action | How to measure it |
| --- | --- | --- |
| Fulfillment analytics | Join the local seller and order-item tables. Compare late volume, known-date order volume, and days past promise by purchase month and destination state. For seller comparisons, start with single-seller orders and report multi-seller orders separately. Prioritize segments with meaningful volume and persistent lateness. | Use late orders over delivered orders with both dates. Include the denominator, missing-date share, and review coverage. Compare within similar periods and destinations to reduce mix effects. |
| Fulfillment operations | On a high-volume segment, pilot a daily queue for orders at risk of missing their promised date. Give each alert an owner and a concrete action, such as checking carrier handoff or escalating a stalled shipment. Use a concurrent comparison group, randomized where feasible. | Measure on-time delivery, days past promise, cancellation rate and support contacts. Track low reviews and review response alongside them. Record original promises and monitor promised lead time so longer estimates alone cannot make the pilot look successful. |
| CRM and customer experience | Build a fixed-window second-purchase baseline before testing a campaign. Group buyers by month of first observed delivered purchase and limit the 90-day analysis to cohorts with 90 days of follow-up. In a live system, randomize eligible first-time buyers to outreach or a holdout after delivery and record eligibility and send dates. | Report the share with a second delivered order within the defined window using the same clock and follow-up rules for both groups. For the live pilot, record margin, incentive spend, and opt-outs alongside conversion. |

## Interpret the baselines carefully

- The 3.00% repeat rate is 2,801 of 93,358 buyers with delivered orders in the 2016–2018 snapshot. Earlier purchases may be missing, and recent buyers have less follow-up. A 90-day cohort rate needs a new calculation and its own baseline. [Buyer counts](../results/repeat_buyers.csv)
- The delivery comparison excludes orders with missing timing or a missing valid review. Track coverage by group, since review participation may differ. Product mix, seller, geography and season could explain part of the observed gap. Use the original estimate for lateness and keep late-day severity separate from the binary late flag. [Order-grain rules](../sql/orders.sql)
- The historical data supports prioritization and pilot design. Before rolling out a change, use current operating data, agree on a minimum detectable effect and guardrails, then review outcomes after the groups have had equal follow-up.
