# Power BI Desktop acceptance checks

## Desktop verification on 20 December 2026

Power BI Desktop 2.161.851.0 · source `644c6c3` · refreshed embedded snapshot

Sales showed 96,478 delivered orders and R$13,221,498.11 in merchandise value. Selecting 2018 returned 52,783 orders, R$7,218,125.12 and R$136.75 per order. Delivery changed from 12.81% low reviews to 62.42% for Late (3,983 of 6,381). Repeat buyers showed 2,801 of 93,358 (3.00%). Both slicers were cleared and Sales restored.

Saved as [Olist Commerce.pbix](Olist%20Commerce.pbix) after clearing selections. The standalone PBIX reopened in Desktop with the default data visible before any manual refresh. The archive passed its integrity check and contains a data model and 19 visual definitions.

SHA-256: `af02c3235b19f7915add1b288433f0e2b8bce567297359ff1158e90e96023052`

The remaining steps below are repeatable acceptance criteria. Only the observations above are recorded as tested.

## Open and refresh

1. Open `powerbi/Olist Commerce.pbip` from a checkout with both sibling project folders present.
2. Choose **Home > Refresh** and wait for completion. Expect Sales, Delivery, and Repeat buyers to populate from the embedded data without a file picker or credentials prompt.
3. Clear slicers and chart selections before testing each page. Amounts below are BRL. Card captions may abbreviate figures, so compare exact amounts in a tooltip or with display units set to None.

## Sales

| Desktop action | Delivered Orders | Item GMV | Item AOV | Expected chart |
| --- | ---: | ---: | ---: | --- |
| Clear Purchase year and chart selections | 96,478 | 13,221,498.11 | 137.04 | 23 purchase months in chronological order |
| Select 2017 in Purchase year | 43,428 | 5,962,902.01 | 137.31 | January through December 2017 |
| With 2017 selected, click November 2017 on the line | 7,289 | 987,765.37 | 135.51 | November is selected and all three cards update |
| Click blank space within the chart to clear the point, then select only 2018 | 52,783 | 7,218,125.12 | 136.75 | January through August 2018 |
| Clear Purchase year | 96,478 | 13,221,498.11 | 137.04 | Full series is restored |

AOV is selected GMV divided by selected delivered orders. The snapshot has 23 months with delivered orders, and the boundary months may be partial.

## Delivery

| Desktop action | Reviewed Orders | Low Reviews | Low Review Rate | Expected chart |
| --- | ---: | ---: | ---: | --- |
| Clear Delivery timing and bar selections | 95,824 | 12,272 | 12.81% | Both bars, with On time at 9.27% and Late at 62.42% |
| Select Late in Delivery timing | 6,381 | 3,983 | 62.42% | Late only |
| Select only On time in Delivery timing | 89,443 | 8,289 | 9.27% | On time only |
| Clear Delivery timing, then hover and click the Late bar | 6,381 | 3,983 | 62.42% | Tooltip shows 6,381 reviewed and 3,983 low reviews. The cards filter to Late. |
| Click blank space within the chart | 95,824 | 12,272 | 12.81% | Both groups are restored |

The combined rate is 12,272 divided by 95,824. The comparison uses only delivered orders with a valid review and known timing, and describes an association.

## Repeat buyers

Expect **93,358 observed buyers**, **2,801 repeat buyers**, and **3.00% observed repeat rate**. Confirm those figures stay the same when navigating here with Sales or Delivery filters selected. This page uses full-snapshot distinct buyer counts.

## Visual review

- Check Fit to page and actual size. Keep the three cards aligned, titles visible and explanatory copy clear of visual headers. Use a consistent type scale and left margin across pages.
- On Sales, keep months chronological and reduce label density if needed. Show exact BRL in the tooltip and make the partial-period note visible.
- On Delivery, use a zero-based percentage axis and visible category labels. Consider direct data labels for 9.27% and 62.42%. Keep counts in the tooltip and avoid relying on color alone.
- For monetary and percent cards, use two decimals. Use whole numbers for counts. If cards abbreviate values automatically, set display units to None where the full value fits.

## PBIX export

1. Clear selections and return to Sales. In Desktop, use **File > Save as** and select **Power BI Desktop file (.pbix)**. Save a separate copy.
2. Close the copy and reopen it directly. Check that all three pages render with the expected unfiltered totals.
3. Refresh the PBIX, then repeat the 2017 Sales slicer, November line-point selection, and Late Delivery bar selection. Verify the figures above.
4. Record Desktop version, refresh status, actual interaction values and PBIX location. If anything differs, record the specific step and observed result.

The PBIX is expected to contain the same public Olist aggregates as the PBIP. Source definitions and usage notes are in [the Power BI guide](README.md).
