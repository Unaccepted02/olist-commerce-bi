# Olist Commerce BI

[Download the Power BI report](powerbi/Olist%20Commerce.pbix) · [Desktop checks and expected results](powerbi/QA.md)

An order-grain analytics project for Brazilian marketplace sales, observed repeat purchases, and delivery-related customer feedback. It combines R, SQLite, and a three-page interactive Power BI report.

![Olist Power BI delivery page comparing low review rates of 62.42% for late orders and 9.27% for on-time orders](docs/powerbi-delivery.png)

*Power BI Desktop · Delivery.* Among 95,824 reviewed orders with known delivery timing, the low review rate differed by 53.15 percentage points. Select **Late** in the report to inspect the 3,983 low reviews among 6,381 late orders.

<details>
<summary>View the Sales and Repeat buyers pages</summary>

### Sales

![Power BI sales page with 96,478 delivered orders and the monthly item GMV trend](docs/powerbi-sales.png)

Select **2018** to see the 52,783 delivered orders purchased from January through August. The snapshot covers only part of that year.

### Repeat buyers

![Power BI repeat buyers page showing 2,801 repeat buyers among 93,358 buyers](docs/powerbi-repeat-buyers.png)

The 3.00% rate describes repeat purchases observed during the available period. Buyers who first purchased near the end had less time to return.

</details>

| Question | Historical finding |
| --- | --- |
| How much merchandise was sold? | 96,478 delivered orders accounted for BRL 13.22 million in item GMV. |
| How many buyers came back? | 2,801 of 93,358 observed buyers placed at least two delivered orders (3.00%). |
| How did ratings differ by delivery timing? | Among orders with a valid review and known timing, 62.42% of late orders received a low rating, compared with 9.27% of on-time orders. |

Start with the delivery segments that contribute the most late orders, then test an intervention with a concurrent comparison group. For retention, calculate an equal-follow-up cohort baseline before testing outreach. [Business recommendations](docs/business-recommendations.md) · [Interview walkthrough and technical Q&A](docs/interview-guide.md)

## Reproduce

From the repository root, install the R dependencies and run the synthetic integration test.

```sh
Rscript -e 'install.packages(c("DBI", "RSQLite"), repos="https://cloud.r-project.org")'
Rscript tests/run.R
```

Extract the Kaggle archive into a local folder and pass that folder to the build. Keep raw data and order-level exports local.

```sh
Rscript R/build.R data/raw data/local-export
```

R loads five source tables into SQLite, executes the order-grain model, checks counts and amount reconciliation, and exports four CSVs. The SQL queries in `sql/` can be extended independently. The fixture in `tests/run.R` is generated from scratch and has no Olist records.

## Metric definitions

| Metric | Definition |
| --- | --- |
| Delivered orders | One row per order with delivered status, grouped by purchase date. |
| Item GMV (BRL) | Sum of item prices on delivered orders. Excludes freight. |
| Item AOV (BRL) | Delivered item GMV divided by delivered orders. |
| Paid (BRL) | Sum of payment rows per order, including split payments. Missing payment rows remain blank. |
| Observed repeat rate | Buyers with at least two delivered orders divided by buyers with any delivered order in the selected window. Buyer identity is `customer_unique_id`. Short windows and end-of-snapshot censoring affect interpretation. |
| Late delivery | Delivered calendar date later than the estimated date. Both dates are required. |
| Low review rate | Latest valid review score of 1 or 2 divided by reviewed orders with known delivery timing, separately by lateness. Latest is selected by answer timestamp, then creation date and review ID. The comparison is observational. |

Items, payments and reviews are reduced separately before joining to orders. Purchase months at the boundaries of the snapshot may be partial.

## Source and license

Olist and collaborators published the anonymized Brazilian E-Commerce Public Dataset under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The pipeline transforms the original tables into order and aggregate metrics. [Original dataset on Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

## Real Olist results

The local build reconciled 99,441 source orders. The difference in low-rating rates was 53.15 percentage points (3,983 of 6,381 late orders versus 8,289 of 89,443 on-time orders in the eligible subset). Reviews and delivery timestamps can be missing, and factors such as destination and seller mix can affect the comparison. The repeat rate describes the observed snapshot, where buyers have different follow-up periods.

The [aggregate CSVs](results/) and [HTML preview](results/preview.html) use the real dataset and are shared under CC BY-NC-SA 4.0. Download and open the preview in a browser, or regenerate it from the export.

```sh
Rscript R/preview.R data/local-export results/preview.html
```

Open the [native Power BI project](powerbi/Olist%20Commerce.pbip) from a cloned checkout in Power BI Desktop. Its embedded aggregate snapshot supports Sales, Delivery, and Repeat Buyers pages. See the [Power BI guide](powerbi/README.md) for refresh, interactions, validation, and the optional local order model.

## Rebuild the web preview

The [web dashboard](docs/dashboard.html) and its [static preview](docs/dashboard.png) use the same published aggregates. The report images above come directly from Power BI Desktop via PDF export.

Run `python docs/build_dashboard.py` from the repository root with Python 3.10 or later. The script reads the published CSV files and writes a self-contained HTML dashboard. Open `docs/dashboard.html` locally at 1280 × 700 and capture the viewport as `docs/dashboard.png` after updating the data. Review the date range and annotations when extending the snapshot.
