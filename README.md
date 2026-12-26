# CommerceLens | E-commerce Sales Analytics

An interactive Streamlit workspace for exploring revenue, product demand and customer experience using the supplied cleaned order dataset.

[Open the Streamlit app](https://ecom-store.streamlit.app/) · [Repository](https://github.com/malikshehryarali40/Ecommerec-Store-dataset)

## Features
- Revenue, orders, rating and delivery KPIs from the selected rows.
- Product category, region and date filters with one-click reset.
- Interactive monthly revenue trend, order revenue distribution, category orders, unit-price/revenue scatter and category/region comparisons.
- Segment-level summary and CSV export without customer IDs.
- Friendly missing-data and empty-filter handling. The app loads its own CSV by path; it does not require Colab, Localtunnel or an external IP lookup.

The 5,000 supplied records are a course dataset, including dates later than today. They are not live sales, market predictions, or real-time business results. The original CSV was not modified.

## Run locally
Install Python 3.12, then run:

```sh
pip install -r requirements.txt
streamlit run app.py
```

Deploy the repository root app.py with cleaned_orders.csv alongside it. The current update was tested on Streamlit 1.69.0 with actual CSV data, category/region filters, reset, desktop and mobile layouts.
