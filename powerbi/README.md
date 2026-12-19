# Native Power BI report

Open [Olist Commerce.pbip](Olist%20Commerce.pbip) in a recent Power BI Desktop release. Keep both sibling project folders beside it. Choose **Home > Refresh** to populate the local model on first open. The partitions embed the public aggregate snapshot, so refresh requires no file path, credentials, or separate data download.

| Page | Interaction |
| --- | --- |
| Sales | Select a purchase year or a month on the line chart to update the cards. Item AOV divides aggregate item GMV by aggregate delivered orders over the current selection. |
| Delivery | Select a timing group in the slicer or bar chart to filter the cards. Hover over a bar to see its numerator and denominator. The combined rate divides total low reviews by total reviewed orders with known timing. |
| Repeat buyers | View the full-snapshot distinct-buyer counts. These counts use the cross-order customer identifier and cannot be derived by summing monthly distinct counts. |

## Refresh the published snapshot

Run the R pipeline from the repository root. Review and copy only its three aggregate CSVs into `results/`, then rebuild the native files.

```sh
Rscript R/build.R data/raw data/local-export
python powerbi/build_project.py
python -m pip install jsonschema
python powerbi/validate_project.py
```

The generator reads only `results/monthly.csv`, `results/repeat_buyers.csv` and `results/delivery_reviews.csv`. Close Desktop before regeneration and reopen and refresh afterward. The generator replaces the authored project definitions, so carry lasting Desktop edits back into the generator before rebuilding.

## Verify in Desktop

With slicers cleared, expect 96,478 delivered orders, BRL 13,221,498.11 item GMV, and 3.00% observed repeat buyers. Delivery should show 62.42% late and 9.27% on time. Select Late and check that the cards show 6,381 reviewed orders, 3,983 low reviews and 62.42%. Select 2017 on Sales and check that the cards show 43,428 delivered orders. Clear selections before comparing the full snapshot totals.

The validator checks project and report JSON against Microsoft's published schemas and checks field bindings and interactions against the semantic model definitions. A Desktop session is needed for engine refresh, visual rendering, and interaction smoke tests. [Microsoft PBIP documentation](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) ? [PBIR report reference](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report)

## Optional order-grain local model

For local analysis that requires state filters, build the local order CSV with R. In Power Query create the text parameter `ExportFolder` and set it to the absolute export directory. Create an `Orders` blank query, paste `Orders.pq` in Advanced Editor, then add the measures from `measures.dax` individually. The native project above uses the embedded aggregate snapshot.

The aggregate snapshot is derived from Olist and collaborators' original dataset and shared under CC BY-NC-SA 4.0. [Kaggle source](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) ? [License](https://creativecommons.org/licenses/by-nc-sa/4.0/)
