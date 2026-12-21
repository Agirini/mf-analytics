-- Q1. Top 5 funds by AUM
SELECT f.scheme_name, f.fund_house, p.aum_crore
FROM fact_performance p JOIN dim_fund f USING (amfi_code)
ORDER BY p.aum_crore DESC LIMIT 5;

-- Q2. Average NAV per month for SBI Bluechip Direct (119552)
SELECT d.year, d.month, ROUND(AVG(n.nav), 4) AS avg_nav
FROM fact_nav n JOIN dim_date d USING (date_id)
WHERE n.amfi_code = 119552 AND n.is_filled = 0
GROUP BY d.year, d.month ORDER BY d.year, d.month;

-- Q3. SIP inflow YoY growth (computed)
SELECT month, sip_inflow_crore,
       LAG(sip_inflow_crore, 12) OVER (ORDER BY month) AS inflow_year_ago,
       ROUND(100.0 * (sip_inflow_crore - LAG(sip_inflow_crore, 12) OVER (ORDER BY month))
             / LAG(sip_inflow_crore, 12) OVER (ORDER BY month), 2) AS yoy_growth_pct
FROM sip_inflows ORDER BY month;

-- Q4. Transactions by state
SELECT state, COUNT(*) AS txn_count, ROUND(SUM(amount_inr)) AS total_inr
FROM fact_transactions GROUP BY state ORDER BY total_inr DESC;

-- Q5. Funds with expense ratio < 1%
SELECT scheme_name, plan, expense_ratio_pct
FROM dim_fund WHERE expense_ratio_pct < 1 ORDER BY expense_ratio_pct;

-- Q6. Total amount by transaction type
SELECT transaction_type, COUNT(*) AS txns, ROUND(SUM(amount_inr)) AS total_inr,
       ROUND(AVG(amount_inr)) AS avg_inr
FROM fact_transactions GROUP BY transaction_type;

-- Q7. Average 3-year return by sub-category
SELECT f.sub_category, ROUND(AVG(p.return_3yr_pct), 2) AS avg_3yr_return, COUNT(*) AS funds
FROM fact_performance p JOIN dim_fund f USING (amfi_code)
GROUP BY f.sub_category ORDER BY avg_3yr_return DESC;

-- Q8. Latest NAV for every fund
SELECT f.scheme_name, d.full_date, n.nav
FROM fact_nav n JOIN dim_fund f USING (amfi_code) JOIN dim_date d USING (date_id)
WHERE n.date_id = (SELECT MAX(date_id) FROM fact_nav WHERE amfi_code = n.amfi_code)
ORDER BY f.scheme_name;

-- Q9. Net SIP amount by age group and city tier
SELECT age_group, city_tier, ROUND(SUM(amount_inr)) AS sip_inr
FROM fact_transactions WHERE transaction_type = 'SIP'
GROUP BY age_group, city_tier ORDER BY sip_inr DESC;

-- Q10. Top 5 funds by Sharpe ratio with 3-year alpha over benchmark
SELECT f.scheme_name, p.sharpe_ratio,
       ROUND(p.return_3yr_pct - p.benchmark_3yr_pct, 2) AS excess_3yr_pct
FROM fact_performance p JOIN dim_fund f USING (amfi_code)
ORDER BY p.sharpe_ratio DESC LIMIT 5;