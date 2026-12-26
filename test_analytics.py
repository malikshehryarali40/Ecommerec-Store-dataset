"""Run with python -m unittest test_analytics."""
from datetime import date
from pathlib import Path
import tempfile
import unittest
import pandas as pd
from streamlit.testing.v1 import AppTest
from commerce_analytics import (
    read_orders, select_orders, metrics, mix, trend, payment_by_region, customer_bands, segment_summary,
)

ROOT = Path(__file__).resolve().parent

class TestAnalytics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.orders = read_orders(ROOT / "cleaned_orders.csv")

    def test_source_metrics(self):
        m = metrics(self.orders)
        self.assertEqual(m["orders"], 5000)
        self.assertAlmostEqual(m["revenue"], 5109775.74, places=2)
        self.assertEqual(m["units"], 20224)
        self.assertAlmostEqual(m["average_order"], 1021.955148)
        self.assertAlmostEqual(m["rating"], 2.97398)
        self.assertAlmostEqual(m["delivery"], 6.1188)
        self.assertAlmostEqual(m["avg_discount"], .179984)

    def test_filtered_intersection(self):
        f = select_orders(self.orders, "Electronics", ["West"], ["Card"], date(2023,1,1), date(2024,12,31))
        ref = self.orders.query("product_category == 'Electronics' and region == 'West' and payment_method == 'Card'")
        ref = ref.loc[ref.order_date.between("2023-01-01", "2024-12-31")]
        pd.testing.assert_frame_equal(f, ref)
        self.assertGreater(len(f), 0)

    def test_empty(self):
        f = select_orders(self.orders, "All", [], ["Card"], date(2022,1,1), date(2035,9,9))
        self.assertTrue(f.empty)
        self.assertEqual(metrics(f)["orders"], 0)
        self.assertEqual(metrics(f)["average_order"], 0)
        self.assertTrue(mix(f, "region").empty)

    def test_all_shares(self):
        for df in (self.orders, self.orders.iloc[:17], self.orders.iloc[:1]):
            for key in ("product_category", "region", "payment_method"):
                x = mix(df,key)
                self.assertAlmostEqual(x.revenue_share.sum(),1)
                self.assertAlmostEqual(x.order_share.sum(),1)
                self.assertEqual(x.orders.sum(),len(df))
                self.assertAlmostEqual(x.revenue.sum(),df.revenue.sum())

    def test_zero_revenue(self):
        df = self.orders.iloc[:3].assign(revenue=0)
        x = mix(df,"region")
        self.assertEqual(x.revenue_share.sum(),0)
        self.assertAlmostEqual(x.order_share.sum(),1)
        self.assertEqual(segment_summary(df)["Revenue share (%)"].sum(),0)

    def test_within_region_payment_shares(self):
        f = self.orders.iloc[:29]
        x = payment_by_region(f)
        self.assertTrue(x.groupby("region").share.sum().map(lambda n: abs(n-1)<1e-9).all())
        self.assertEqual(x.orders.sum(),len(f))

    def test_periods(self):
        for p in ("Monthly","Quarterly","Yearly"):
            t = trend(self.orders,p)
            self.assertEqual(t.orders.sum(),5000)
            self.assertAlmostEqual(t.revenue.sum(),self.orders.revenue.sum())
            self.assertTrue(t.period.is_monotonic_increasing)

    def test_bands(self):
        for field in ("rating","delivery"):
            x = customer_bands(self.orders,field)
            self.assertEqual(x.orders.sum(),len(self.orders))
            self.assertAlmostEqual(x.share.sum(),1)
        high = customer_bands(self.orders,"rating").query("band == '4.0–5.0'")["share"].iloc[0]
        fast = customer_bands(self.orders,"delivery").query("band == '1–3 days'")["share"].iloc[0]
        self.assertAlmostEqual(high,metrics(self.orders)["high_rating"])
        self.assertAlmostEqual(fast,metrics(self.orders)["fast_delivery"])

    def test_export(self):
        t = segment_summary(self.orders)
        self.assertEqual(t.Orders.sum(),5000)
        self.assertAlmostEqual(t.Revenue.sum(),self.orders.revenue.sum())
        self.assertAlmostEqual(t["Revenue share (%)"].sum(),100)
        self.assertNotIn("customer_id",t.columns)
        self.assertNotIn("order_id",t.columns)

    def test_bad_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad=Path(tmp)/"bad.csv"
            self.orders.iloc[:2].drop(columns="revenue").to_csv(bad,index=False)
            with self.assertRaisesRegex(ValueError,"Missing"):
                read_orders(bad)
            pd.concat([self.orders.iloc[:1]]*2).to_csv(bad,index=False)
            with self.assertRaisesRegex(ValueError,"unique order"):
                read_orders(bad)


class TestApp(unittest.TestCase):
    def test_filter_reset_and_empty(self):
        at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
        self.assertFalse(at.exception)
        self.assertEqual(at.metric[1].value,"5,000")
        self.assertEqual(len(at.tabs),4)
        at.selectbox(key="category").set_value("Electronics")
        at.multiselect(key="regions").set_value(["West"])
        at.multiselect(key="payments").set_value(["Card"])
        at.run()
        self.assertFalse(at.exception)
        original = read_orders(ROOT/"cleaned_orders.csv")
        ref = original.query("product_category == 'Electronics' and region == 'West' and payment_method == 'Card'")
        self.assertEqual(at.metric[1].value,f"{len(ref):,}")
        at.multiselect(key="regions").set_value([]).run()
        self.assertFalse(at.exception)
        self.assertTrue(any("No orders match" in m.value for m in at.info))
        next(b for b in at.button if b.label=="Reset filters").click().run()
        self.assertFalse(at.exception)
        self.assertEqual(at.metric[1].value,"5,000")


if __name__ == "__main__":
    unittest.main()
