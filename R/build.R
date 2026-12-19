args <- commandArgs(trailingOnly = TRUE)
if (length(args) != 2L) stop("Usage: Rscript R/build.R <input-directory> <output-directory>")
input <- args[[1]]
output <- args[[2]]
con <- DBI::dbConnect(RSQLite::SQLite(), ":memory:")
tables <- c(orders = "orders", customers = "customers", items = "order_items",
            payments = "order_payments", reviews = "order_reviews")
for (name in names(tables)) {
  path <- file.path(input, paste0("olist_", tables[[name]], "_dataset.csv"))
  data <- read.csv(path, na.strings = c("", "NA"), fileEncoding = "UTF-8")
  DBI::dbWriteTable(con, name, data)
}
query <- function(name) {
  DBI::dbGetQuery(con, paste(readLines(file.path("sql", paste0(name, ".sql"))), collapse = "\n"))
}
fact <- query("orders")
stopifnot(
  nrow(fact) == DBI::dbGetQuery(con, "SELECT COUNT(*) AS n FROM orders")$n,
  !anyNA(fact$order_id), !anyDuplicated(fact$order_id),
  !anyNA(fact$buyer_id), !anyNA(fact$purchase_date),
  sum(fact$items) == DBI::dbGetQuery(con, "SELECT COUNT(*) AS n FROM items")$n,
  abs(sum(fact$item_gmv) - DBI::dbGetQuery(con, "SELECT SUM(price) AS n FROM items")$n) < 0.01,
  abs(sum(fact$freight) - DBI::dbGetQuery(con, "SELECT SUM(freight_value) AS n FROM items")$n) < 0.01,
  abs(sum(fact$paid, na.rm = TRUE) -
      DBI::dbGetQuery(con, "SELECT SUM(payment_value) AS n FROM payments")$n) < 0.01
)
DBI::dbWriteTable(con, "fact", fact)
results <- list(orders = fact, monthly = query("monthly"),
                repeat_buyers = query("repeat"), delivery_reviews = query("delivery"))
DBI::dbDisconnect(con)
dir.create(output, showWarnings = FALSE, recursive = TRUE)
for (name in names(results)) {
  write.csv(results[[name]], file.path(output, paste0(name, ".csv")), row.names = FALSE, na = "")
}
