# Power BI Desktop setup

1. Run the R build and create a text parameter named `ExportFolder` with the absolute export directory.
2. In Power Query create a blank query named `Orders`. Paste the contents of `Orders.pq` in Advanced Editor. Close & Apply.
3. Add the measures in `measures.dax` individually. Format GMV and AOV in BRL and rates as percentages.
4. Use purchase date and state slicers. Add cards for Delivered Orders, Item GMV, Item AOV and Observed Repeat Rate.
5. Plot Item GMV by purchase year and month. Compare Low Review Rate by delivery timing, filter out blanks, and add Reviewed Orders With Delivery Timing as a tooltip. Include buyer and repeat-buyer counts next to the repeat rate.

With all data selected, compare the cards and chart totals with the three summary CSVs from the R build. The preview is a standalone HTML rendering of these same aggregate outputs. Power BI setup uses the local order-level export.
