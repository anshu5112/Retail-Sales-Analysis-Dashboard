// Power Query M script to load the cleaned Superstore dataset in Power BI Desktop
let
    Source = Csv.Document(
        File.Contents("C:\Users\AbhishekSingh\Documents\project\retail-sales-analysis-dashboard\data\cleaned\superstore_cleaned.csv"),
        [Delimiter=",", Columns=20, Encoding=65001, QuoteStyle=QuoteStyle.None]
    ),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(
        PromotedHeaders,
        {
            {"Order ID", type text},
            {"Order Date", type date},
            {"Ship Date", type date},
            {"Ship Mode", type text},
            {"Customer ID", type text},
            {"Segment", type text},
            {"Region", type text},
            {"State", type text},
            {"Category", type text},
            {"Sub-Category", type text},
            {"Sales", type number},
            {"Quantity", Int64.Type},
            {"Discount", type number},
            {"Profit", type number},
            {"Order Year", Int64.Type},
            {"Order Month", type text},
            {"Order Quarter", type text},
            {"Ship Days", Int64.Type},
            {"Profit Margin %", type number},
            {"Discount Level", type text}
        }
    )
in
    ChangedTypes
