# CommerceLens | E-commerce Sales Intelligence

An interactive Streamlit business-intelligence workspace for exploring the supplied order data. Filter the records once and all views, metrics, percentages and exports use exactly that selection.

[Open Streamlit app](https://ecom-store.streamlit.app/) · [GitHub repository](https://github.com/malikshehryarali40/Ecommerec-Store-dataset)

## Dashboard

- **Overview** — total revenue, orders, average order value and units; revenue trends by month, quarter or year; category revenue and payment-method composition; regional revenue share; average rating, delivery and discount.
- **Sales & products** — category revenue and order share, a 100% stacked regional payment mix, order revenue histogram, and unit price/revenue scatter.
- **Customer & delivery** — rating and delivery-range distributions with percentage breakdowns, including the proportion rated 4+ and delivered within three days.
- **Data & export** — category-region summary with units, revenue, share, average order value, average rating and delivery days. Download aggregate CSV; no customer or order IDs are exported.

Product, region, payment method and inclusive date filters can be reset in one click. The local dataset and computation require neither API keys nor an external IP service.

## Calculation notes

Revenue is the sum of the provided revenue field, not profit. Revenue share divides each group by total selected revenue; order share divides each group's order count by total selected orders. The regional payment chart instead divides by the total orders within each region. Order count is the number of unique order rows. Average order value = revenue / orders. Rating, delivery and discount use simple per-order means. Delivery bands are descriptive, not a contracted service-level target.

The **5,000 supplied course records** include dates later than today. Results are a descriptive exercise, not live sales, market forecasts or verified real-world transactions. The original dataset has not been changed.

## Local setup

Use Python 3.12:

```sh
pip install -r requirements.txt
streamlit run app.py
```

Deploy the repository root `app.py` on Streamlit Community Cloud. Keep `commerce_analytics.py` and `cleaned_orders.csv` alongside it. No secrets are needed.

## Verify

```sh
python -m unittest -v test_analytics
```

The tests cover actual dataset totals, filters and reset, empty results, all percentage denominators, trend totals, rating and delivery bands, aggregate export, and malformed data.
