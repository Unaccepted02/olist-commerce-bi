# Interview guide

## 60–90 second walkthrough

“I built Olist Commerce BI to answer three questions about a Brazilian marketplace. How much merchandise did it sell, how often did buyers come back, and how did ratings differ when deliveries arrived late?

The trickiest part was getting to one row per order. An order can have several products, payments, and reviews. Joining those tables directly can multiply the same amounts, so I rolled up items and payments separately and picked one valid review per order. Then I used R and SQLite to reconcile the order counts and monetary totals before publishing the metrics.

The snapshot had about 96,000 delivered orders and 13.2 million reais in merchandise value. About 3% of observed buyers placed at least two delivered orders. The strongest operational signal was delivery: about 62% of reviewed late orders received a low rating, versus 9% for reviewed on-time orders. I'd use that gap to prioritize investigation and test whether proactive shipment follow-up actually improves delivery and customer outcomes.

I built a Power BI report that lets someone explore the monthly sales trend and delivery comparison. It uses aggregate data, so reviewers can open the report without downloading the raw orders.”

## Technical follow-ups

**How did you prevent double counting?**

I set the fact grain to one order. I summed item prices and freight at that grain, summed split payments in a separate aggregation, and ranked valid reviews by answer timestamp, creation date, review ID, and score. Then I joined those reductions to orders. The fixture includes an order with two items, two payments, and multiple reviews. It checks that the order still counts once and that its amounts and selected score are correct. [SQL](../sql/orders.sql) · [Fixture](../tests/run.R)

**Why is the repeat rate 3%? What would you calculate next?**

I grouped delivered orders by `customer_unique_id`, which identifies a buyer across orders, and divided buyers with at least two delivered orders by all buyers with a delivered order. That yields 2,801 out of 93,358 for the snapshot. For a retention question, I'd switch to a fixed 90-day window and restrict the analysis to buyers with enough observation time. I would call the first purchase “first observed” because the dataset may miss earlier orders. [Repeat calculation](../sql/repeat.sql)

**What does Power BI do when a filter changes?**

The Sales page sums item GMV and delivered orders within the selection, then divides those totals for AOV. Delivery does the same for low-review and reviewed-order counts. For example, the combined rate is 12,272 divided by 95,824, or 12.81%. The Repeat Buyers page uses full-snapshot distinct-buyer counts because adding per-month distinct counts would count some buyers more than once. [Desktop acceptance checks](../powerbi/QA.md)

**Can you conclude that late delivery caused the low ratings?**

The report compares an observational subset with known delivery dates and valid ratings. Review participation, product mix, seller, destination, and season may differ across groups. I'd inspect coverage and compare like-for-like segments, then pilot a delivery intervention with a concurrent comparison group and pre-agreed metrics. [Business recommendations](business-recommendations.md)

**How did you verify the release?**

I used a synthetic fixture for join edge cases and reconciled the historical export to source counts and monetary totals. The project validator checks Microsoft's JSON report schemas, model field bindings, and interaction references. The Desktop QA checklist gives exact expected values for filter selections and the release evidence records the runtime checks. [Validation script](../powerbi/validate_project.py) · [Desktop QA](../powerbi/QA.md)
