// ============================================================================
// GlobalShop Online — Power Query (M) CSV Import Snippets
// File   : 05_PowerBI/power_query_import.m
// Usage  : Create a parameter `DataFolder` pointing to your local folder:
//          c:\Users\mebra\OneDrive\Desktop\data analysis projects\e-commerce project\Ecommerce-Analytics-Portfolio\01_Dataset\cleaned\
//          Then paste each query block into Power BI Desktop -> Blank Query -> Advanced Editor.
// NOTE   : 100% synthetic dataset (GlobalShop Online, FY2024–FY2025, USD).
// ============================================================================

// --- Query: countries ---
let
    Source = Csv.Document(File.Contents(DataFolder & "countries.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"country_code", type text}, {"country_name", type text}, {"region", type text},
        {"sub_region", type text}, {"currency_code", type text}, {"vat_tax_rate", type number},
        {"shipping_zone", type text}, {"base_shipping_fee_usd", Currency.Type},
        {"avg_delivery_days", Int64.Type}, {"primary_warehouse", type text},
        {"market_tier", type text}, {"free_shipping_threshold_usd", Currency.Type},
        {"is_eu_member", type text}
    })
in
    Typed

// --- Query: customers ---
let
    Source = Csv.Document(File.Contents(DataFolder & "customers.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"customer_id", type text}, {"first_name", type text}, {"last_name", type text},
        {"full_name", type text}, {"email", type text}, {"phone", type text},
        {"gender", type text}, {"date_of_birth", type date}, {"age_group", type text},
        {"country_code", type text}, {"city", type text}, {"postal_code", type text},
        {"signup_date", type date}, {"acquisition_channel", type text},
        {"customer_segment", type text}, {"loyalty_tier", type text},
        {"marketing_opt_in", type text}, {"is_active", type text}
    })
in
    Typed

// --- Query: products ---
let
    Source = Csv.Document(File.Contents(DataFolder & "products.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"product_id", type text}, {"sku", type text}, {"product_name", type text},
        {"category", type text}, {"sub_category", type text}, {"brand", type text},
        {"unit_cost_usd", Currency.Type}, {"unit_price_usd", Currency.Type},
        {"gross_margin_pct", type number}, {"weight_kg", type number},
        {"rating_avg", type number}, {"review_count", Int64.Type},
        {"launch_date", type date}, {"is_discontinued", type text},
        {"supplier_name", type text}
    })
in
    Typed

// --- Query: orders ---
let
    Source = Csv.Document(File.Contents(DataFolder & "orders.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"order_id", type text}, {"customer_id", type text}, {"order_date", type date},
        {"order_timestamp", type datetime}, {"ship_date", type date}, {"delivery_date", type date},
        {"country_code", type text}, {"shipping_city", type text}, {"sales_channel", type text},
        {"campaign_id", type text}, {"promo_code", type text}, {"order_status", type text},
        {"cancellation_reason", type text}, {"item_count", Int64.Type},
        {"gross_subtotal_usd", Currency.Type}, {"discount_amount_usd", Currency.Type},
        {"net_subtotal_usd", Currency.Type}, {"shipping_fee_usd", Currency.Type},
        {"tax_amount_usd", Currency.Type}, {"order_total_usd", Currency.Type},
        {"cogs_total_usd", Currency.Type}, {"gross_profit_usd", Currency.Type},
        {"warehouse_code", type text}
    })
in
    Typed

// --- Query: order_items ---
let
    Source = Csv.Document(File.Contents(DataFolder & "order_items.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"order_item_id", type text}, {"order_id", type text}, {"product_id", type text},
        {"quantity", Int64.Type}, {"unit_price_usd", Currency.Type},
        {"unit_cost_usd", Currency.Type}, {"discount_pct", type number},
        {"gross_line_amount_usd", Currency.Type}, {"discount_amount_usd", Currency.Type},
        {"line_total_usd", Currency.Type}, {"line_cost_usd", Currency.Type},
        {"line_profit_usd", Currency.Type}, {"is_returned", type text}
    })
in
    Typed
