args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 2L) stop("Usage: Rscript R/preview.R <export-directory> <html-file>")
read_metric <- function(name) read.csv(file.path(args[[1]], paste0(name, ".csv")))
monthly <- read_metric("monthly")
buyers <- read_metric("repeat_buyers")
delivery <- read_metric("delivery_reviews")
count <- function(x) formatC(x, format = "f", digits = 0, big.mark = ",")
money <- function(x) formatC(x, format = "f", digits = 2, big.mark = ",")
pct <- function(x) sprintf("%.2f%%", x * 100)
orders <- sum(monthly$delivered_orders)
gmv <- sum(monthly$item_gmv)
stopifnot(orders > 0, identical(delivery$is_late, c(0L, 1L)))
cards <- sprintf("<article><small>%s</small><strong>%s</strong></article>",
  c("Delivered orders", "Item GMV (BRL)", "Item AOV (BRL)", "Observed repeat rate"),
  c(count(orders), money(gmv), money(gmv / orders), pct(buyers$repeat_rate)))
monthly_rows <- sprintf(
  '<tr><th scope="row">%s</th><td><meter max="%.2f" value="%.2f"></meter></td><td>%s</td></tr>',
  monthly$purchase_month, max(monthly$item_gmv), monthly$item_gmv, money(monthly$item_gmv))
delivery_rows <- sprintf(
  '<tr><th scope="row">%s</th><td><meter max="1" value="%.6f"></meter></td><td>%s</td><td>%s / %s</td></tr>',
  c("On time", "Late"), delivery$low_review_rate, pct(delivery$low_review_rate),
  count(delivery$low_reviews), count(delivery$reviewed_orders))
writeLines(c(
  '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
  '<title>Olist Commerce BI</title><style>',
  '*{box-sizing:border-box} body{margin:0;background:#f0f6f5;color:#142b2c;font:16px system-ui} main{max-width:1040px;margin:auto;padding:32px 18px}',
  'h1{font-size:clamp(2rem,6vw,4rem);margin:0} header p{color:#355654} .cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px}',
  'article,section.panel{background:white;border:1px solid #ccdeda;border-radius:12px;padding:16px;margin:12px 0} strong{display:block;font-size:1.6rem}',
  'table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums} th,td{text-align:left;padding:7px 4px;border-bottom:1px solid #e5efec}',
  'meter{width:100%;min-width:36px;height:13px;accent-color:#08776d} a{color:#07594f} footer{font-size:.85rem}',
  '</style><main><header><h1>Olist Commerce BI</h1><p>Brazilian marketplace | Real Olist dataset | Delivered orders</p></header>',
  '<section class="cards" aria-label="Summary metrics">', cards, '</section>',
  sprintf('<p>%s of %s observed buyers placed two or more delivered orders.</p>',
    count(buyers$repeat_buyers), count(buyers$buyers)),
  '<section class="panel"><h2>Low review rate by delivery timing</h2><table>',
  '<tr><th>Timing</th><td></td><th>Rate</th><th>Low / reviewed</th></tr>', delivery_rows,
  '</table><p>Scores of 1 or 2 among reviewed orders with known delivery timing. The comparison is observational.</p></section>',
  '<section class="panel"><h2>Monthly item GMV</h2><table>',
  '<tr><th>Purchase month</th><td></td><th>BRL</th></tr>', monthly_rows,
  '</table><p>Boundary months may be partial.</p></section>',
  '<footer>Aggregated from <a href="https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce">Olist and collaborators</a>. <a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>.</footer></main></html>'
), args[[2]])
