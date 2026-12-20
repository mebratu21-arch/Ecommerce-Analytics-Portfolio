# GlobalShop Online — Executive EDA & Business Insights Report

> **SYNTHETIC DATA NOTICE:** Generated from the 100% synthetic `GlobalShop Online` dataset (`data/csv_cleaned/`, FY2024–FY2025).

## 1. Headline Growth & Profitability
- **FY2024 Net Merchandise Revenue:** $3,148,571.68 (8,481 non-cancelled orders)
- **FY2025 Net Merchandise Revenue:** $3,854,989.48 (10,206 non-cancelled orders)
- **YoY Growth:** **+22.4% revenue** | **+20.3% orders**
- **Peak Month:** `2025-11` ($571,085.58, 1,450 orders)
- **Slowest Month:** `2024-02` ($180,029.26, 509 orders)
- **Blended Gross Margin:** **48.0%**
- **Net Collected Cash:** $7,542,775.24 (after $966,346.61 total refunds)

## 2. Category Performance & Return Risk
| category | line_items | units_sold | returned_items | net_revenue_usd | gross_profit_usd | return_rate_pct | margin_pct |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Electronics | 7,859 | 11,614 | 472 | $2,750,524.13 | $1,041,863.49 | 6.01% | 37.88% |
| Apparel & Fashion | 9,383 | 13,861 | 1,148 | $1,170,598.04 | $689,579.03 | 12.23% | 58.91% |
| Sports & Outdoors | 5,999 | 8,835 | 343 | $1,075,929.86 | $528,537.66 | 5.72% | 49.12% |
| Home & Kitchen | 7,775 | 11,557 | 417 | $922,527.75 | $453,033.39 | 5.36% | 49.11% |
| Beauty & Personal Care | 5,423 | 8,060 | 195 | $411,407.92 | $279,367.55 | 3.60% | 67.91% |
| Toys & Games | 4,072 | 5,999 | 123 | $345,300.38 | $186,143.58 | 3.02% | 53.91% |
| Pet Supplies | 3,226 | 4,782 | 113 | $220,894.32 | $126,722.07 | 3.50% | 57.37% |
| Books & Stationery | 3,625 | 5,289 | 77 | $106,378.76 | $59,017.75 | 2.12% | 55.48% |

**Key Finding:** `Electronics` drives the largest top-line revenue ($2,750,524.13), while `Apparel & Fashion` carries the highest return rate (**12.23%**).

## 3. Top 10 Markets by Net Collected Cash
| country_code | country_name | region | orders | net_collected_usd | refunds_usd | cancelled | cancel_rate_pct |
| --- | --- | --- | --- | --- | --- | --- | --- |
| US | United States | North America | 5,044 | $1,776,249.33 | $250,980.45 | 351 | 6.96% |
| GB | United Kingdom | Europe | 2,130 | $863,097.95 | $93,345.34 | 142 | 6.67% |
| DE | Germany | Europe | 1,458 | $581,686.47 | $65,226.78 | 106 | 7.27% |
| CA | Canada | North America | 1,423 | $532,434.15 | $77,165.48 | 95 | 6.68% |
| FR | France | Europe | 1,055 | $413,655.98 | $54,443.47 | 78 | 7.39% |
| AU | Australia | Asia-Pacific | 1,131 | $405,080.79 | $45,926.80 | 63 | 5.57% |
| JP | Japan | Asia-Pacific | 785 | $278,989.68 | $42,306.23 | 52 | 6.62% |
| NL | Netherlands | Europe | 651 | $263,844.48 | $32,002.33 | 44 | 6.76% |
| IT | Italy | Europe | 605 | $248,677.64 | $36,945.68 | 44 | 7.27% |
| IN | India | Asia-Pacific | 661 | $245,240.47 | $32,449.93 | 46 | 6.96% |

## 4. Customer Segments & Lifetime Value (RFM)
| customer_segment | customers | avg_orders | avg_ltv_usd | total_ltv_usd |
| --- | --- | --- | --- | --- |
| VIP | 968 | 11.16 | $4,406.66 | $4,265,650.40 |
| Regular | 1,327 | 3.29 | $1,385.51 | $1,838,575.47 |
| At-Risk | 746 | 2.50 | $1,024.37 | $764,179.79 |
| Occasional | 449 | 2.72 | $1,121.51 | $503,557.65 |
| New | 431 | 1.00 | $396.32 | $170,811.93 |
| Prospect | 1,079 | 0.00 | $0.00 | $0.00 |

## 5. Marketing Channel Efficiency (240 Campaigns)
| channel | campaigns | spend_usd | impressions | clicks | conversions | attributed_rev_usd | ctr_pct | cpc_usd | cpa_usd | roas |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Email CRM | 32 | $40,816.89 | 5,330,153 | 279,763 | 18,208 | $380,269.38 | 5.25% | $0.15 | $2.24 | 9.32 |
| Affiliate | 30 | $132,916.81 | 6,687,545 | 199,192 | 8,841 | $757,070.23 | 2.98% | $0.67 | $15.03 | 5.70 |
| Paid Search | 28 | $125,696.50 | 3,334,550 | 124,706 | 5,452 | $532,953.59 | 3.74% | $1.01 | $23.06 | 4.24 |
| Influencer | 28 | $129,442.47 | 5,524,132 | 147,368 | 4,848 | $505,210.28 | 2.67% | $0.88 | $26.70 | 3.90 |
| Paid Social - Meta | 30 | $119,544.90 | 10,062,508 | 162,366 | 4,299 | $402,592.58 | 1.61% | $0.74 | $27.81 | 3.37 |
| Display Retargeting | 28 | $123,115.40 | 48,881,123 | 301,693 | 7,080 | $343,255.79 | 0.62% | $0.41 | $17.39 | 2.79 |
| Paid Social - TikTok | 32 | $126,781.11 | 15,230,008 | 227,034 | 4,704 | $335,516.33 | 1.49% | $0.56 | $26.95 | 2.65 |
| YouTube Video | 32 | $137,675.72 | 30,034,155 | 258,119 | 3,724 | $328,052.99 | 0.86% | $0.53 | $36.97 | 2.38 |

**Key Finding:** `Email CRM` delivers the highest ROAS (**9.32x**, CPA $2.24), while `YouTube Video` has the lowest (**2.38x**, CPA $36.97).

## 6. Payment Method Mix & Gateway Fees
| payment_method | txns | charged_usd | refunds_usd | net_collected_usd | fees_usd | effective_fee_pct |
| --- | --- | --- | --- | --- | --- | --- |
| Credit Card - Visa | 6,263 | $2,687,515.45 | $308,947.23 | $2,378,568.22 | $79,786.46 | 2.97% |
| Credit Card - Mastercard | 4,638 | $1,982,703.20 | $211,088.08 | $1,771,615.12 | $58,865.36 | 2.97% |
| PayPal | 3,175 | $1,336,830.94 | $148,730.58 | $1,188,100.36 | $46,971.73 | 3.51% |
| Apple Pay | 1,817 | $768,407.88 | $83,183.48 | $685,224.40 | $20,420.83 | 2.66% |
| Debit Card | 1,383 | $590,257.46 | $79,903.08 | $510,354.38 | $10,893.68 | 1.85% |
| Google Pay | 1,123 | $480,195.14 | $60,510.77 | $419,684.37 | $12,759.94 | 2.66% |
| Buy Now Pay Later (Klarna) | 1,004 | $419,698.00 | $45,738.07 | $373,959.93 | $17,133.16 | 4.08% |
| Bank Transfer | 597 | $243,513.78 | $28,245.32 | $215,268.46 | $1,948.09 | 0.80% |

## 7. Return Reasons & Recovery ($521,813.49 in Product Refunds)
| return_reason | return_count | refund_usd | restockable_count | restockable_pct |
| --- | --- | --- | --- | --- |
| Size/Fit Issue | 884 | $157,685.07 | 759 | 85.90% |
| Defective/Damaged | 599 | $108,715.10 | 95 | 15.90% |
| Item Not as Described | 419 | $79,030.95 | 359 | 85.70% |
| Changed Mind | 403 | $70,188.13 | 403 | 100.00% |
| Arrived Too Late | 214 | $42,995.77 | 185 | 86.40% |
| Wrong Item Sent | 172 | $31,745.06 | 140 | 81.40% |
| Found Better Price | 197 | $31,453.41 | 197 | 100.00% |

## 8. Inventory Health Snapshot (`2025-12-31`)
- **Total Inventory Valuation:** $4,194,147.23 across 3 fulfillment centers (`WH-NA`, `WH-EU`, `WH-APAC`)
- **Replenishment Urgency:** **258 warehouse-SKU rows** are `Low Stock` or `Out of Stock`
- **Working Capital Opportunity:** **171 warehouse-SKU rows** are `Overstock`

## 9. Actionable Recommendations
1. **Cut Apparel return leakage:** Add interactive sizing guides and post-purchase fit feedback prompts — `Size/Fit Issue` is the leading return driver.
2. **Reallocate paid media toward high-ROAS channels:** Shift 10–15% of budget from lowest-ROAS video/display campaigns into `Email CRM` and high-intent search/affiliate retargeting.
3. **Prioritize warehouse rebalancing:** Trigger PO replenishment for the 258 `Low Stock` / `Out of Stock` rows before peak Q1/spring promos, and discount slow-moving `Overstock` SKUs.
4. **Optimize payment gateway mix:** Promote lower-fee debit/digital wallets over high-fee BNPL where margins are thinner.
5. **Target At-Risk & Occasional cohorts:** Deploy win-back email flows to re-engage high-AOV customers before churn exceeds 365 days.

*(All underlying summary tables saved to `analysis/outputs/*.csv`.)*
