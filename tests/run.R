root <- tempfile("olist-test-")
dir.create(root)
fixture <- list(
  orders = data.frame(order_id = letters[1:4], customer_id = 1:4,
    order_purchase_timestamp = c("2018-01-01", "2018-02-01", "2018-02-02", "2018-02-03"),
    order_status = c("delivered", "delivered", "delivered", "canceled"),
    order_delivered_customer_date = c("2018-01-04 22:00:00", "2018-02-05", NA, NA),
    order_estimated_delivery_date = c("2018-01-04", "2018-02-04", "2018-02-07", NA)),
  customers = data.frame(customer_id = 1:4, customer_unique_id = c("x","x","y","y"),
                         customer_state = c("SP","SP","RJ","RJ")),
  order_items = data.frame(order_id = c("a","a","b","c"), price = c(10,20,40,50),
                           freight_value = c(1,2,4,5)),
  order_payments = data.frame(order_id = c("a","a","b","c"), payment_value = c(10,23,44,55)),
  order_reviews = data.frame(order_id = c("a","a","b","c"), review_id = 1:4,
    review_score = c(1,5,2,1), review_creation_date = rep("2018-02-06", 4),
    review_answer_timestamp = c("2018-02-06","2018-02-07","2018-02-07","2018-02-07"))
)
for (name in names(fixture)) {
  write.csv(fixture[[name]], file.path(root, paste0("olist_", name, "_dataset.csv")),
            row.names = FALSE, na = "")
}
rscript <- file.path(R.home("bin"), "Rscript")
stopifnot(system2(rscript, c("R/build.R", shQuote(root), shQuote(root))) == 0)
read_result <- function(name) read.csv(file.path(root, paste0(name, ".csv")))
orders <- read_result("orders")
stopifnot(nrow(orders) == 4L, orders$items[1] == 2L, orders$item_gmv[1] == 30,
          orders$paid[1] == 33, orders$review_score[1] == 5,
          identical(orders$is_late, c(0L, 1L, NA_integer_, NA_integer_)),
          identical(read_result("delivery_reviews")$low_review_rate, c(0L, 1L)),
          read_result("repeat_buyers")$repeat_rate == 0.5,
          sum(read_result("monthly")$delivered_orders) == 3L)
message("Olist integration checks passed")
