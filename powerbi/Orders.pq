let
    Source = Csv.Document(
        File.Contents(ExportFolder & "/orders.csv"),
        [Delimiter = ",", Columns = 11, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
    Typed = Table.TransformColumnTypes(Nulls, {
        {"order_id", type text}, {"buyer_id", type text}, {"state", type text},
        {"purchase_date", type date}, {"status", type text}, {"items", Int64.Type},
        {"item_gmv", Currency.Type}, {"freight", Currency.Type}, {"paid", Currency.Type},
        {"review_score", Int64.Type}, {"is_late", Int64.Type}
    }, "en-US"),
    Delivery = Table.AddColumn(Typed, "delivery_timing", each
        if [is_late] = null then null else if [is_late] = 1 then "Late" else "On time", type text)
in
    Delivery
