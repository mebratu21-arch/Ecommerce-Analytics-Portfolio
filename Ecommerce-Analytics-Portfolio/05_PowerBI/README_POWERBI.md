# Power BI Dashboard Build Guide (`ecommerce_dashboard.pbix`)

> **Important Transparency Note:** `.pbix` is a proprietary, closed binary archive created exclusively by **Microsoft Power BI Desktop**. Rather than placing an invalid or corrupted placeholder `.pbix` file in this folder, this package includes the exact theme, DAX measures, and Star-Schema specification so you can assemble and save `ecommerce_dashboard.pbix` natively in Power BI Desktop in ~10 minutes.

## Steps to Build `ecommerce_dashboard.pbix`
1. Open **Power BI Desktop** (Windows).
2. Load all 9 cleaned CSVs from `../01_Dataset/cleaned/` via **Get Data → Text/CSV**.
3. Go to **View → Themes → Browse for themes** and select [`powerbi_theme.json`](powerbi_theme.json).
4. Create a `DateTable` using the DAX script in [`dax_measures.dax`](dax_measures.dax), mark it as the Date Table, and wire relationships:
   - `countries[country_code]` → `customers[country_code]` (1:*)
   - `countries[country_code]` → `orders[country_code]` (1:*)
   - `customers[customer_id]` → `orders[customer_id]` (1:*)
   - `products[product_id]` → `order_items[product_id]` (1:*)
   - `products[product_id]` → `inventory[product_id]` (1:*)
   - `orders[order_id]` → `order_items[order_id]` (1:*)
   - `orders[order_id]` → `payments[order_id]` (1:1)
   - `orders[order_id]` → `returns[order_id]` (1:*)
   - `marketing[campaign_id]` → `orders[campaign_id]` (1:*)
   - `DateTable[Date]` → `orders[order_date]` (1:*)
5. Paste the KPI measures from [`dax_measures.dax`](dax_measures.dax) into a dedicated `_Measures` table.
6. Build 4 pages: **Executive Overview**, **Products & Returns**, **Customers & Marketing**, and **Inventory & Payments**.
7. Save the file here as `05_PowerBI/ecommerce_dashboard.pbix`.
