"""CommerceLens - a focused business intelligence workspace over the supplied dataset."""
from pathlib import Path
from html import escape
import altair as alt
import pandas as pd
import streamlit as st

from commerce_analytics import (
    read_orders, select_orders, metrics, mix, trend, payment_by_region, customer_bands, segment_summary,
)

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="CommerceLens | Sales Intelligence", page_icon="📊", layout="wide")

st.markdown("""
<style>
:root{--ink:#14283e;--muted:#587084;--accent:#107d83;--line:#e0e7ee;--surface:#fff}
.stApp{background:#f4f7fb;color:var(--ink)}
[data-testid="stMainBlockContainer"]{max-width:1440px;padding:1.55rem 2.5rem 3rem}
[data-testid="stHeader"]{background:transparent}
[data-testid="stSidebar"]{background:linear-gradient(165deg,#101f36 0%,#101c30 70%,#132d40 100%);color:#e8f2fb}
[data-testid="stSidebar"] p,[data-testid="stSidebar"] label,[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3{color:#dce7ef!important}
[data-testid="stSidebar"] [data-baseweb="select"] p,[data-testid="stSidebar"] input,[data-testid="stSidebar"] button p{color:#1d3445!important}
[data-testid="stSidebar"] [data-baseweb="tag"]{background:#137d83!important}
[data-testid="stSidebar"] [data-baseweb="tag"] p{color:white!important}
[data-testid="stMultiSelectTagsContainer"] > span > span{background:#147c82!important;color:#fff!important}
[data-testid="stMultiSelectTagsContainer"] > span > span span{color:#fff!important}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"]{color:#b5c7db!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{font-size:.87rem}
.stApp h1,.stApp h2,.stApp h3{color:var(--ink);letter-spacing:-.02em}
[data-testid="stCaptionContainer"]{color:var(--muted)}
[data-testid="stMetric"]{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:15px 17px;min-height:103px;box-shadow:0 6px 18px #122b4010}
[data-testid="stMetricLabel"]{font-weight:650;font-size:.84rem;color:#50687e!important}
[data-testid="stMetricValue"],[data-testid="stMetricValue"]>div{font-size:clamp(1.15rem,2vw,1.6rem)!important;color:var(--ink)!important;white-space:normal!important;overflow-wrap:anywhere;text-overflow:clip!important;font-weight:720;letter-spacing:-.04em}
[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stVerticalBlock"] [data-testid="stVerticalBlock"][height]{border-color:var(--line)}
[data-testid="stVerticalBlockBorderWrapper"]{background:#fff;border-radius:16px;box-shadow:0 4px 14px #11263c08}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:12px}
[data-testid="stTabs"]{margin-top:.15rem}
[data-baseweb="tab-list"]{gap:.25rem;border-bottom:1px solid var(--line)!important}
[data-baseweb="tab"]{font-weight:700;padding-left:14px!important;padding-right:14px!important;color:#4b6073}
[data-baseweb="tab"][aria-selected="true"]{color:#107d83!important}
[data-baseweb="tab-highlight"]{background:#107d83!important}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] p{color:#107d83!important;font-weight:700}
[data-testid="stTabs"] .react-aria-SelectionIndicator{background:#107d83!important}
[class*="st-key-cl_panel"]{background:#fff!important;border-radius:14px;box-shadow:0 3px 13px #19394e0b;border-color:#dfe7ee!important}
[data-testid="stButton"] button,[data-testid="stDownloadButton"] button{border-radius:10px;font-weight:650}
.brand{display:flex;gap:11px;align-items:center;padding:11px 0 15px;color:#fff}
.brand-icon{display:grid;place-items:center;flex:none;width:40px;height:40px;border:1px solid #54d8c24a;border-radius:12px;background:#174053}
.brand-name{font-size:21px;line-height:1.15;letter-spacing:-.6px;font-weight:780}
.brand-name span{color:#7fe6d1}
.brand-sub{font-size:10px;letter-spacing:1.2px;color:#b0c7d7;font-weight:600;margin-top:4px}
.sidebar-label{font-size:10px;color:#88a9c3;font-weight:760;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:2px}
.hero{position:relative;display:flex;align-items:center;justify-content:space-between;gap:24px;padding:22px 28px 23px;border-radius:20px;overflow:hidden;background:radial-gradient(ellipse at 94% 2%,#225967 0%,#16374c 45%,#14253b 85%);box-shadow:0 8px 20px #18334919;color:#e8f4fb;border:1px solid #225465}
.hero-main{min-width:0}
.hero .kicker{color:#8cebd4;font-size:.67rem;letter-spacing:1.85px;font-weight:750;text-transform:uppercase;display:flex;gap:7px;align-items:center;margin-bottom:8px}
.hero .dot{width:7px;height:7px;border-radius:50%;background:#6ee0c3;box-shadow:0 0 12px #6ee0c370;flex:none}
.hero h1{color:#fff!important;font-size:clamp(25px,2.75vw,37px);font-weight:780;letter-spacing:-1.25px;line-height:1.12;margin:0 0 9px;padding:0}
.hero p{color:#c3d6e6;margin:0;line-height:1.5;max-width:570px;font-size:.95rem}
.hero-meta{flex:none;border-left:1px solid #82a9b64c;padding-left:20px;display:flex;flex-direction:column;gap:5px}
.hero-badge{display:inline-flex;align-items:center;gap:7px;font-size:10px;letter-spacing:.9px;font-weight:760;color:#b4eee2;background:#1c4756;padding:7px 11px;border:1px solid #63b2ac45;border-radius:7px}
.hero-meta strong{color:#fff;font-size:20px;font-weight:720}
.hero-meta small{color:#bfd3e3;font-size:.79rem}
.scope{display:flex;justify-content:space-between;align-items:center;gap:10px;color:#5a7085;font-size:.81rem;line-height:1.45;margin:4px 0 0}
.scope b{color:#254a5c}
.scope span:last-child{border-radius:6px;background:#e7f1f1;color:#266e71;padding:4px 9px;font-size:.73rem;font-weight:650;white-space:nowrap}
.section{font-size:10px;letter-spacing:1.4px;font-weight:760;text-transform:uppercase;color:#447c84;margin:8px 0 0}
.panel-title{font-weight:740;color:#1b3449;font-size:1.09rem;letter-spacing:-.025em;margin-bottom:4px}
.panel-copy{color:#687d90;font-size:.81rem;line-height:1.4}
.legend-row{display:flex;align-items:center;gap:9px;border-bottom:1px solid #edf0f4;padding:6px 0;font-size:.83rem;color:#37516a;line-height:1.35}
.legend-row:last-child{border-bottom:0}
.legend-swatch{width:9px;height:9px;border-radius:3px;flex:none}
.legend-name{flex:1;min-width:0;overflow-wrap:anywhere}
.legend-row strong{color:#1a344c;font-weight:750;white-space:nowrap}
.insight{display:flex;align-items:start;gap:11px;border:1px solid #dce8ed;background:#f7fbfc;border-radius:12px;padding:13px 16px;color:#38566d;font-size:.84rem;line-height:1.5}
.insight-bullet{display:grid;place-items:center;border-radius:9px;width:31px;height:31px;background:#e2f2f0;color:#147b7e;font-weight:800;flex:none}
.insight strong{color:#173c50}
.note{border-top:1px solid #dfe6ed;color:#63788b;margin:10px 0 0;padding:15px 0 0;font-size:.79rem;line-height:1.5}
@media(max-width:780px){
[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] > [data-testid="stMetric"]){display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr))!important;gap:10px!important;align-items:stretch}
[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] > [data-testid="stMetric"]) > [data-testid="stColumn"]{width:100%!important;min-width:0!important}
[data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"] > [data-testid="stMetric"]) > [data-testid="stColumn"]:last-child:nth-child(odd){grid-column:1/-1}
[data-testid="stMetric"]{padding:12px!important;min-height:96px}
[data-testid="stMainBlockContainer"]{padding:1rem 1rem 2rem}.hero{padding:20px;display:block}.hero-meta{border-left:0;border-top:1px solid #82a9b64c;margin-top:15px;padding:12px 0 0;display:grid;grid-template-columns:auto 1fr;align-items:center}.hero-meta small{grid-column:1/3}.scope{flex-wrap:wrap}.scope span:last-child{white-space:normal}.hero-meta strong{font-size:17px}.legend-row{font-size:.85rem}}
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def load_data():
    return read_orders(ROOT / "cleaned_orders.csv")


try:
    df = load_data()
except (FileNotFoundError, ValueError, OSError, pd.errors.ParserError) as exc:
    st.title("CommerceLens | Sales Intelligence")
    st.error(f"Unable to load the order dataset: {exc}")
    st.info("Keep cleaned_orders.csv alongside app.py. Verify the CSV columns.")
    st.stop()

categories = sorted(df.product_category.unique().tolist())
regions = sorted(df.region.unique().tolist())
payments = sorted(df.payment_method.unique().tolist())
min_date, max_date = df.order_date.min().date(), df.order_date.max().date()


def reset_filters():
    st.session_state.category = "All"
    st.session_state.regions = regions
    st.session_state.payments = payments
    st.session_state.dates = (min_date, max_date)


with st.sidebar:
    st.markdown("""
    <div class="brand"><div class="brand-icon">
    <svg width="23" height="23" viewBox="0 0 24 24" fill="none" aria-hidden="true">
    <path d="M3 19V11M9 19V6M15 19V13M21 19V3" stroke="#92e8d7" stroke-width="3" stroke-linecap="round"/>
    </svg></div><div><div class="brand-name">Commerce<span>Lens</span></div>
    <div class="brand-sub">BUSINESS INTELLIGENCE</div></div></div>
    """, unsafe_allow_html=True)
    st.markdown('<div class="sidebar-label">Report filters</div>', unsafe_allow_html=True)
    selected_category = st.selectbox("Product category", ["All"] + categories, key="category")
    selected_regions = st.multiselect("Regions", regions, default=regions, key="regions")
    selected_payments = st.multiselect("Payment methods", payments, default=payments, key="payments")
    selected_dates = st.date_input("Order date range", (min_date, max_date), min_value=min_date,
                                   max_value=max_date, key="dates")
    st.button("Reset filters", width="stretch", on_click=reset_filters)
    st.divider()
    st.markdown('<div class="sidebar-label">Dataset information</div>', unsafe_allow_html=True)
    st.write("cleaned_orders.csv")
    st.caption(f"{len(df):,} supplied order records • no external services")
    st.caption("Course dataset only. Includes future-dated rows and is not a live business report.")


def money(value):
    return f"${value:,.2f}"


def compact_money(value):
    return f"${value/1_000_000:,.2f}M" if abs(value) >= 1_000_000 else money(value)


def percent(value):
    return f"{value:.1%}"


def chart_title(title, copy=None):
    st.markdown(f'<div class="panel-title">{escape(title)}</div>' +
                (f'<div class="panel-copy">{escape(copy)}</div>' if copy else ''), unsafe_allow_html=True)


def section(title):
    st.markdown(f'<div class="section">{escape(title)}</div>', unsafe_allow_html=True)


def insight(msg):
    st.markdown(f'<div class="insight"><span class="insight-bullet">i</span><span>{msg}</span></div>',
                unsafe_allow_html=True)


st.markdown(f"""
<section class="hero"><div class="hero-main">
<div class="kicker"><span class="dot"></span> Commerce intelligence / performance workspace</div>
<h1>Understand the numbers.<br>See what drives them.</h1>
<p>Explore sales, product demand, payment mix and delivery experience in one analytical workspace.</p>
</div><div class="hero-meta"><span class="hero-badge">DATASET REPORT</span>
<strong>{len(df):,} orders</strong><small>{len(categories)} product categories · {len(regions)} regions</small></div></section>
""", unsafe_allow_html=True)

if not isinstance(selected_dates, (tuple, list)) or len(selected_dates) != 2:
    st.info("Select a complete start and end date to explore the dashboard.")
    st.stop()
start, end = selected_dates
if start > end:
    st.warning("Choose a valid order date range.")
    st.stop()

filtered = select_orders(df, selected_category, selected_regions, selected_payments, start, end)
st.markdown(f'<div class="scope"><div><b>{len(filtered):,}</b> of {len(df):,} orders · {start:%d %b %Y} – {end:%d %b %Y}</div>'
            f'<span>{len(filtered)/len(df):.1%} of supplied orders</span></div>', unsafe_allow_html=True)
if filtered.empty:
    st.info("No orders match your filters. Broaden the dates or select more regions or payment methods.")
    st.stop()

m = metrics(filtered)
section("Key performance indicators")
kpi = st.columns(4)
kpi[0].metric("Total revenue", compact_money(m["revenue"]), help=f"Exact filtered total: {money(m['revenue'])}")
kpi[1].metric("Total orders", f"{m['orders']:,}")
kpi[2].metric("Average order value", money(m["average_order"]))
kpi[3].metric("Units sold", f"{m['units']:,}")

PALETTE = ["#117f85", "#4569b0", "#d79751", "#8b79ba", "#8ca8b5", "#d2b77d"]
CATEGORY_COLORS = {x: PALETTE[i % len(PALETTE)] for i, x in enumerate(categories)}
REGION_COLORS = {x: PALETTE[i % len(PALETTE)] for i, x in enumerate(regions)}
PAYMENT_COLORS = {x: PALETTE[i % len(PALETTE)] for i, x in enumerate(payments)}


def colors_for(mapping):
    return alt.Scale(domain=list(mapping), range=list(mapping.values()))


def show(chart):
    styled = chart.configure_view(strokeWidth=0).configure_axis(
        labelColor="#597083", titleColor="#375269", gridColor="#e8edf2",
        domain=False, labelFontSize=11, titleFontSize=11, tickColor="#dbe4eb",
    ).configure_legend(labelColor="#4f687d", titleColor="#324b61",
                       labelFontSize=11, titleFontSize=11).properties(background="transparent")
    st.altair_chart(styled, width="stretch", theme=None)


def revenue_tooltip(key):
    return [alt.Tooltip(f"{key}:N", title=key.replace("_", " ").title()),
            alt.Tooltip("revenue:Q", title="Revenue", format="$,.2f"),
            alt.Tooltip("revenue_share:Q", title="Share of selected revenue", format=".1%"),
            alt.Tooltip("orders:Q", title="Orders"),
            alt.Tooltip("order_share:Q", title="Share of selected orders", format=".1%")]


def share_legend(data, key, share, mapping):
    rows = []
    for _, row in data.sort_values(share, ascending=False).iterrows():
        label = str(row[key])
        val = float(row[share])
        rows.append(f'<div class="legend-row"><span class="legend-swatch" style="background:{mapping[label]}"></span>'
                    f'<span class="legend-name">{escape(label)}</span><strong>{percent(val)}</strong></div>')
    st.markdown("".join(rows), unsafe_allow_html=True)


def donut(data, key, share, mapping, center, caption, tooltip):
    arc = alt.Chart(data).mark_arc(innerRadius=65, outerRadius=97, cornerRadius=4,
                                  stroke="#fff", strokeWidth=2).encode(
        theta=alt.Theta(f"{share}:Q", stack=True),
        color=alt.Color(f"{key}:N", scale=colors_for(mapping), legend=None),
        tooltip=tooltip, order=alt.Order(f"{share}:Q", sort="descending"),
    )
    labels = pd.DataFrame({"center":[center], "sub":[caption]})
    middle = alt.Chart(labels).mark_text(fontSize=22, fontWeight=700, color="#1d374c", dy=-5).encode(text="center:N")
    sub = alt.Chart(labels).mark_text(fontSize=10, color="#61778a", dy=17).encode(text="sub:N")
    show((arc + middle + sub).properties(height=212))


cat = mix(filtered, "product_category")
reg = mix(filtered, "region")
pay = mix(filtered, "payment_method")
overview, sales, operations, detail = st.tabs(
    ["Overview", "Sales & products", "Customer & delivery", "Data & export"]
)
with overview:
    left, right = st.columns([1.68, 1], gap="medium")
    with left:
        with st.container(border=True, key="cl_panel_1"):
            title_col, control_col = st.columns([2.05,1])
            with title_col:
                chart_title("Revenue trend", "Period totals for the filtered records")
            with control_col:
                gran = st.selectbox("Trend interval", ["Monthly", "Quarterly", "Yearly"], index=1,
                                    label_visibility="collapsed", key="trend_granularity")
            monthly = trend(filtered, gran)
            date_format = "%Y" if gran == "Yearly" else "%b %y"
            base = alt.Chart(monthly).encode(
                x=alt.X("period:T", title=None, axis=alt.Axis(format=date_format, tickCount=7, labelOverlap=True)),
                y=alt.Y("revenue:Q", title=None, axis=alt.Axis(format="$.2s"), scale=alt.Scale(zero=True)),
                tooltip=[alt.Tooltip("period:T", format="%b %Y", title="Period starting"),
                         alt.Tooltip("revenue:Q", title="Revenue", format="$,.2f"),
                         alt.Tooltip("orders:Q", title="Orders")])
            area = base.mark_area(color=alt.Gradient(gradient="linear", x1=0,y1=0,x2=0,y2=1,
                stops=[alt.GradientStop(color="#c6e8e5",offset=0),alt.GradientStop(color="#f5fbfa",offset=1)]))
            line = base.mark_line(color="#107d83", strokeWidth=2.8, point=alt.OverlayMarkDef(filled=True,size=30))
            show((area+line).properties(height=282))
            st.caption("Orders may cover part of a period. No forecasts or live market data.")
    with right:
        with st.container(border=True, key="cl_panel_2"):
            chart_title("Revenue composition", "Share of selected revenue by category")
            if m["revenue"] > 0:
                donut(cat, "product_category", "revenue_share", CATEGORY_COLORS,
                      compact_money(m["revenue"]), "total revenue", revenue_tooltip("product_category"))
                share_legend(cat, "product_category", "revenue_share", CATEGORY_COLORS)
            else:
                st.info("No positive revenue in the selected rows.")
    # Secondary analytics and operational indicators on the landing page.
    section("Portfolio signals")
    a,b,c = st.columns(3)
    a.metric("Average customer rating", f"{m['rating']:.2f} / 5")
    b.metric("Average delivery", f"{m['delivery']:.1f} days")
    c.metric("Average order discount", percent(m["avg_discount"]), help="Simple mean of per-order discounts; not weighted by revenue.")
    left,right = st.columns([1.1,1], gap="medium")
    with left:
        with st.container(border=True, key="cl_panel_3"):
            chart_title("Regional revenue mix", "Share of selected revenue")
            bars = alt.Chart(reg).mark_bar(cornerRadiusEnd=5,size=18).encode(
                y=alt.Y("region:N",title=None,sort="-x"), x=alt.X("revenue_share:Q",title=None,axis=alt.Axis(format=".0%"),scale=alt.Scale(domain=[0,1])),
                color=alt.Color("region:N",scale=colors_for(REGION_COLORS),legend=None),tooltip=revenue_tooltip("region")
            )
            labels = alt.Chart(reg).mark_text(align="left",dx=6,color="#304f62",fontSize=12).encode(
                y=alt.Y("region:N",sort="-x"),x=alt.X("revenue_share:Q"),text=alt.Text("revenue_share:Q",format=".1%"))
            # Label text remains within chart region when a single region is selected.
            show((bars+labels).properties(height=168, padding={"right":40}))
    with right:
        with st.container(border=True, key="cl_panel_4"):
            chart_title("How customers pay", "Share of selected orders by payment method")
            donut(pay, "payment_method", "order_share", PAYMENT_COLORS, f"{m['orders']:,}", "orders",
                  [alt.Tooltip("payment_method:N",title="Payment method"),alt.Tooltip("orders:Q",title="Orders"),
                   alt.Tooltip("order_share:Q",format=".1%",title="Share of selected orders")])
            share_legend(pay, "payment_method", "order_share", PAYMENT_COLORS)
    top_cat = cat.iloc[0]
    top_reg = reg.iloc[0]
    insight(f'<strong>At a glance:</strong> {escape(str(top_cat.product_category))} accounts for '
            f'{percent(top_cat.revenue_share)} of selected revenue; {escape(str(top_reg.region))} is the highest-revenue region. '
            'All figures reflect the selected course records.')

with sales:
    a,b = st.columns(2, gap="medium")
    with a:
        with st.container(border=True, key="cl_panel_5"):
            chart_title("Category performance", "Revenue and order volume by product category")
            show(alt.Chart(cat).mark_bar(cornerRadiusEnd=5,size=22).encode(
                y=alt.Y("product_category:N",title=None,sort="-x"),
                x=alt.X("revenue:Q",title="Revenue ($)",axis=alt.Axis(format="$.2s")),
                color=alt.Color("product_category:N",scale=colors_for(CATEGORY_COLORS),legend=None),
                tooltip=revenue_tooltip("product_category")).properties(height=255))
    with b:
        with st.container(border=True, key="cl_panel_6"):
            chart_title("Demand by category", "Share of selected orders")
            show(alt.Chart(cat).mark_bar(cornerRadiusEnd=5,size=22).encode(
                y=alt.Y("product_category:N",title=None,sort="-x"),x=alt.X("order_share:Q",title="Order share",axis=alt.Axis(format=".0%"),scale=alt.Scale(domain=[0,1])),
                color=alt.Color("product_category:N",scale=colors_for(CATEGORY_COLORS),legend=None),
                tooltip=revenue_tooltip("product_category")).properties(height=255))
    with st.container(border=True, key="cl_panel_7"):
        chart_title("Regional payment mix", "100% stacked breakdown: percentages are within each region")
        region_pay = payment_by_region(filtered)
        stacked = alt.Chart(region_pay).mark_bar(size=25,cornerRadiusEnd=3).encode(
            y=alt.Y("region:N",title=None,sort=regions),
            x=alt.X("share:Q",title="Share of orders within region",stack="zero",axis=alt.Axis(format=".0%"),scale=alt.Scale(domain=[0,1])),
            color=alt.Color("payment_method:N",title="Method",scale=colors_for(PAYMENT_COLORS),legend=alt.Legend(orient="bottom")),
            order=alt.Order("payment_method:N"),
            tooltip=[alt.Tooltip("region:N",title="Region"),alt.Tooltip("payment_method:N",title="Payment method"),
                     alt.Tooltip("orders:Q",title="Orders"),alt.Tooltip("share:Q",format=".1%",title="Within-region share")]
        )
        show(stacked.properties(height=215))
    a,b = st.columns(2,gap="medium")
    with a:
        with st.container(border=True, key="cl_panel_8"):
            chart_title("Order revenue distribution", "Frequency of order-level revenue")
            show(alt.Chart(filtered[["revenue"]]).mark_bar(color="#137f85",cornerRadiusTopLeft=2,cornerRadiusTopRight=2).encode(
                x=alt.X("revenue:Q",bin=alt.Bin(maxbins=25),title="Revenue per order ($)"),
                y=alt.Y("count():Q",title="Orders"),
                tooltip=[alt.Tooltip("revenue:Q",bin=True,title="Revenue interval"),alt.Tooltip("count():Q",title="Orders")]).properties(height=252))
    with b:
        with st.container(border=True, key="cl_panel_9"):
            chart_title("Unit price & order revenue", "Each point represents a selected order, with no customer IDs")
            show(alt.Chart(filtered[["unit_price","revenue","product_category"]]).mark_circle(size=32,opacity=.48).encode(
                x=alt.X("unit_price:Q",title="Unit price ($)"),y=alt.Y("revenue:Q",title="Order revenue ($)"),
                color=alt.Color("product_category:N",title=None,scale=colors_for(CATEGORY_COLORS),legend=alt.Legend(orient="bottom")),
                tooltip=[alt.Tooltip("product_category:N",title="Category"),alt.Tooltip("unit_price:Q",format="$,.2f"),
                         alt.Tooltip("revenue:Q",format="$,.2f")]).properties(height=252).interactive())

with operations:
    op = st.columns(4)
    op[0].metric("Avg. rating", f"{m['rating']:.2f} / 5")
    op[1].metric("Rated 4.0+", percent(m["high_rating"]))
    op[2].metric("Avg. delivery days", f"{m['delivery']:.1f}")
    op[3].metric("Delivered in ≤3 days", percent(m["fast_delivery"]))
    a,b = st.columns(2,gap="medium")
    for col, field, title, copy, mapping in [
        (a,"rating","Rating distribution","Share of selected orders by rating range",
         {"Below 3.0":"#d79751","3.0–3.9":"#4569b0","4.0–5.0":"#117f85"}),
        (b,"delivery","Delivery speed","Share of selected orders by delivery days",
         {"1–3 days":"#117f85","4–7 days":"#4569b0","8+ days":"#d79751"}),
    ]:
        with col:
            with st.container(border=True, key=f"cl_panel_{field}"):
                chart_title(title,copy)
                bands=customer_bands(filtered,field)
                donut(bands,"band","share",mapping,f"{len(filtered):,}","orders",
                    [alt.Tooltip("band:N",title="Range"),alt.Tooltip("orders:Q",title="Orders"),
                     alt.Tooltip("share:Q",format=".1%",title="Share of selected orders")])
                share_legend(bands,"band","share",mapping)
    insight("<strong>Interpretation:</strong> delivery ranges are descriptive, not a promised service level. "
            "Ratings describe the supplied orders, not predicted customer satisfaction.")

with detail:
    with st.container(border=True, key="cl_panel_11"):
        chart_title("Segment performance", "Category × region • aggregated records only")
        summary = segment_summary(filtered)
        st.dataframe(summary,hide_index=True,width="stretch",
            column_config={"Revenue":st.column_config.NumberColumn(format="$%.2f"),
                           "Avg order value":st.column_config.NumberColumn(format="$%.2f"),
                           "Revenue share (%)":st.column_config.NumberColumn(format="%.1f%%"),
                           "Rating":st.column_config.NumberColumn(format="%.2f"),
                           "Avg delivery days":st.column_config.NumberColumn(format="%.1f")})
        st.download_button("Download segment summary (CSV)",summary.to_csv(index=False).encode("utf-8"),
                           file_name="commerce_segment_summary.csv",mime="text/csv",width="stretch")
        st.caption("The export contains category/region aggregates, not order or customer IDs.")
    with st.expander("Calculation notes and dataset limitations"):
        st.markdown("""
        - **Revenue:** Sum of the supplied revenue field; this is not profit.
        - **Orders:** Number of selected rows; the file has one unique order per row.
        - **Average order value:** Revenue divided by selected orders.
        - **Revenue share:** A category or region's revenue divided by selected total revenue.
        - **Order share:** Orders in a group divided by selected total orders, except the regional payment chart, which divides by orders within each region.
        - **Ratings and delivery:** Simple per-order averages; the 4.0+ and ≤3 day indicators count qualifying selected orders.
        - **Discount:** Mean of the existing per-order discount fractions; not revenue-weighted.
        - **Source:** The original supplied course dataset contains future dates. It is not live sales, a market forecast, a profitability analysis or verified business transactions.
        """)

st.markdown('<div class="note">CommerceLens · Source: cleaned_orders.csv · Filtered course records, including future dates. '
            'No external data, forecasting or real-time market claims.</div>', unsafe_allow_html=True)
