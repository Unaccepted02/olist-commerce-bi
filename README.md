# Olist Commerce BI

[Download the Power BI report](powerbi/Olist%20Commerce.pbix) · [Desktop checks and expected results](powerbi/QA.md)

An order-grain analytics pipeline for Brazilian marketplace sales, observed repeat purchases, and delivery-related customer feedback.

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

The local build reconciled 99,441 orders. The 96,478 delivered orders generated BRL 13.22 million in item GMV. Of 93,358 observed buyers, 2,801 placed at least two delivered orders (3.00%). Low ratings appeared on 62.42% of late orders with a review and known delivery timing (3,983 of 6,381), compared with 9.27% of on-time orders (8,289 of 89,443), a gap of 53.15 percentage points.

The [aggregate CSVs](results/) and [HTML preview](results/preview.html) use the real dataset and are shared under CC BY-NC-SA 4.0. Download and open the preview in a browser, or regenerate it from the export.

```sh
Rscript R/preview.R data/local-export results/preview.html
```

Open the [native Power BI project](powerbi/Olist%20Commerce.pbip) from a cloned checkout in Power BI Desktop. Its embedded aggregate snapshot supports Sales, Delivery, and Repeat Buyers pages. See the [Power BI guide](powerbi/README.md) for refresh, interactions, validation, and the optional local order model.
