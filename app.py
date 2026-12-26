"""E-commerce analytics dashboard using the repository's existing order dataset."""
from pathlib import Path
from datetime import date
import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="CommerceLens | Sales Intelligence", page_icon="📊", layout="wide")
ROOT = Path(__file__).resolve().parent
REQUIRED = {"order_id","order_date","product_category","region","revenue","unit_price","customer_rating","delivery_days"}

st.markdown("""
<style>
.stApp {background: #f2f5f9; color: #12253b;}
[data-testid="stSidebar"] {background: #0d2035; color:#ebf4fb;}
[data-testid="stSidebar"] p,[data-testid="stSidebar"] label,[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3{color:#e5edf6!important}
[data-testid="stSidebar"] [data-baseweb="select"] p,[data-testid="stSidebar"] input {color:#142b41!important}
[data-testid="stSidebar"] [data-baseweb="tag"] p{color:#fff!important}
[data-testid="stMainBlockContainer"]{max-width:1380px;padding-top:2rem;padding-bottom:3rem}
[data-testid="stHeader"]{background:transparent}
[data-testid="stMetric"]{background:#fff;border:1px solid #dce5ed;border-radius:17px;padding:17px 18px;min-height:112px;box-shadow:0 3px 14px #18314c09;}
[data-testid="stMetricLabel"],[data-testid="stMetricValue"]{color:#12253b!important}
[data-testid="stMetricLabel"]{font-weight:620}
[data-testid="stMetricValue"],[data-testid="stMetricValue"]>div{font-size:clamp(1.1rem,1.8vw,1.55rem)!important;white-space:normal!important;overflow-wrap:anywhere;text-overflow:clip!important;}
[data-testid="stSidebar"] button p{color:#142b41!important}
[data-testid="stSidebar"] [data-baseweb="tag"]{background:#137b80!important}
[data-testid="stSidebar"] [data-baseweb="tag"] p{color:white!important}
[data-baseweb="tab-highlight"]{background:#137b80!important}
[data-baseweb="tab"][aria-selected="true"]{color:#137b80!important}
.hero{border:1px solid #1d4b64;border-radius:23px;padding:27px 30px 29px;background:radial-gradient(ellipse at 88% 0%,#235f67 0%,#102d43 47%,#112339 90%);color:#f3f8ff;margin-bottom:20px;position:relative;overflow:hidden}
.kicker{font-size:11px;letter-spacing:2px;text-transform:uppercase;color:#7fe1bd;font-weight:750;display:flex;align-items:center;gap:8px}
.dot{width:8px;height:8px;background:#4de1ad;border-radius:50%;display:inline-block;box-shadow:0 0 12px #4de1ad70}
.hero h1{color:#fff!important;margin:12px 0 3px;font-weight:800;letter-spacing:-1.1px;font-size:clamp(26px,3.3vw,42px);line-height:1.16}
.hero p{margin:7px 0 0;color:#c4d8ea;max-width:650px;line-height:1.55;font-size:1rem}
.hero-tag{float:right;color:#d4e8f8;font-size:11px;font-weight:650;border:1px solid #6e9eac80;border-radius:30px;padding:6px 12px;letter-spacing:.35px;margin-bottom:6px}
.section-eyebrow{color:#39747b;font-weight:750;font-size:11px;letter-spacing:1.4px;text-transform:uppercase;margin-top:12px}
.brand{color:#fff;font-size:23px;line-height:1.15;letter-spacing:-.4px;font-weight:780;padding:11px 0}
.brand span{color:#56e0bf}
.sidebar-caption{color:#a9c6dc;font-size:11px;letter-spacing:.7px;margin-bottom:12px}
.stApp h1,.stApp h2,.stApp h3{color:#13283f}
[data-testid="stCaptionContainer"]{color:#576c80}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"]{color:#b4cce0!important}
[data-testid="stDataFrame"]{border:1px solid #dce5ed;border-radius:14px}
@media(max-width:640px){.hero{padding:20px}.hero-tag{float:none;display:inline-block}.stApp [data-testid="stMainBlockContainer"]{padding-left:1rem;padding-right:1rem}}
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def load_data():
    path=ROOT/"cleaned_orders.csv"
    if not path.is_file():
        raise FileNotFoundError("cleaned_orders.csv was not found beside app.py.")
    df=pd.read_csv(path)
    missing=REQUIRED-set(df.columns)
    if missing:
        raise ValueError("Missing required dataset columns: "+", ".join(sorted(missing)))
    df["order_date"]=pd.to_datetime(df["order_date"],errors="coerce")
    if df["order_date"].isna().any():
        raise ValueError("Dataset contains invalid order dates.")
    for col in ("revenue","unit_price","customer_rating","delivery_days"):
        values=pd.to_numeric(df[col],errors="coerce")
        if values.isna().any():
            raise ValueError(f"Dataset contains missing or invalid {col} values.")
        df[col]=values
    if df.empty:
        raise ValueError("Dataset contains no orders.")
    return df


try:
    df=load_data()
except (FileNotFoundError,ValueError,OSError,pd.errors.ParserError) as exc:
    st.title("CommerceLens | Sales Intelligence")
    st.error(f"Unable to load the order dataset: {exc}")
    st.info("Keep cleaned_orders.csv alongside app.py in the GitHub repository. Check the CSV columns before rerunning.")
    st.stop()

categories=sorted(df["product_category"].dropna().unique().tolist())
regions=sorted(df["region"].dropna().unique().tolist())
min_date=df["order_date"].min().date()
max_date=df["order_date"].max().date()

with st.sidebar:
    st.markdown('<div class="brand">Commerce<span>Lens</span></div><div class="sidebar-caption">ANALYTICS WORKSPACE</div>', unsafe_allow_html=True)
    st.caption("Filter and explore the supplied order dataset.")
    selected_category=st.selectbox("Product category",["All"]+categories,key="category")
    selected_regions=st.multiselect("Regions",regions,default=regions,key="regions")
    selected_dates=st.date_input("Order date range",(min_date,max_date),min_value=min_date,max_value=max_date,key="dates")
    if st.button("Reset filters",width='stretch'):
        for key,value in {"category":"All","regions":regions,"dates":(min_date,max_date)}.items():
            st.session_state.pop(key,None)
        st.rerun()
    st.divider()
    st.caption("SOURCE")
    st.write("cleaned_orders.csv")
    st.caption(f"{len(df):,} supplied records • no external services")
    st.caption("Figures describe this dataset, not current market conditions.")

st.markdown("""<section class="hero"><span class="hero-tag">DATASET ANALYTICS</span><div class="kicker"><i class="dot"></i> Commerce intelligence</div><h1>Sales performance, in focus.</h1><p>Explore revenue patterns, product demand and customer experience from the supplied e-commerce order records.</p></section>""",unsafe_allow_html=True)
if not isinstance(selected_dates,(tuple,list)) or len(selected_dates)!=2:
    st.info("Select a complete start and end date to explore the dashboard.")
    st.stop()

start,end=selected_dates
if start>end:
    st.warning("Choose a valid order date range.")
    st.stop()
filtered=df.loc[(df["order_date"].dt.date>=start)&(df["order_date"].dt.date<=end)]
if selected_category!="All":
    filtered=filtered.loc[filtered["product_category"]==selected_category]
filtered=filtered.loc[filtered["region"].isin(selected_regions)]
st.caption(f"Showing {len(filtered):,} of {len(df):,} records | {start:%d %b %Y} – {end:%d %b %Y}")
if filtered.empty:
    st.info("No orders match your filters. Broaden the date range, select more regions, or choose All categories.")
    st.stop()

metrics=st.columns(4)
metrics[0].metric("Total revenue",f"${filtered.revenue.sum():,.2f}")
metrics[1].metric("Total orders",f"{len(filtered):,}")
metrics[2].metric("Average rating",f"{filtered.customer_rating.mean():.2f} / 5")
metrics[3].metric("Average delivery",f"{filtered.delivery_days.mean():.1f} days")
# Source rows are unique orders in the supplied dataset. No projections are shown.
PALETTE=["#137b80","#5079c5","#c98b4c","#7964b2","#8aadad"]

def styled(chart):
    return chart.configure_view(strokeWidth=0).configure_axis(
        labelColor="#53697c", titleColor="#283f57", gridColor="#e4ebf1",
        domain=False,labelFontSize=11,titleFontSize=12
    ).configure_legend(labelColor="#53697c",titleColor="#283f57").properties(background="#ffffff")

def show(chart):
    st.altair_chart(styled(chart),width='stretch',theme=None)

st.markdown('<div class="section-eyebrow">Performance overview</div>',unsafe_allow_html=True)
overview,distribution,segments=st.tabs(["Revenue trends","Order distribution","Category & region"])
with overview:
    st.subheader("Revenue over time")
    st.caption("Monthly totals calculated from the selected order records. No forecast or real-time market data.")
    monthly=filtered.assign(month=filtered.order_date.dt.to_period("M").dt.to_timestamp()).groupby("month",as_index=False).agg(revenue=("revenue","sum"),orders=("order_id","size"))
    line=alt.Chart(monthly).mark_area(line={"color":"#137b80","strokeWidth":2.5},color=alt.Gradient(gradient="linear",stops=[alt.GradientStop(color="#b6e5da",offset=0),alt.GradientStop(color="#f3fbf9",offset=1)],x1=1,x2=1,y1=0,y2=1)).encode(
       x=alt.X("month:T",title="Order month"),y=alt.Y("revenue:Q",title="Revenue ($)",axis=alt.Axis(format="$,.0f")),
       tooltip=[alt.Tooltip("month:T",format="%b %Y"),alt.Tooltip("revenue:Q",format="$,.2f",title="Revenue"),alt.Tooltip("orders:Q",title="Orders")]
    ).properties(height=325).interactive()
    show(line)
    st.caption("Dates reflect the supplied course dataset, including dates later than today; this is not a live report.")
with distribution:
    a,b=st.columns(2)
    with a:
        st.subheader("Distribution of order revenue")
        histogram=alt.Chart(filtered).mark_bar(color="#137b80",opacity=.9).encode(
            x=alt.X("revenue:Q",bin=alt.Bin(maxbins=30),title="Revenue per order ($)"),y=alt.Y("count():Q",title="Orders"),
            tooltip=[alt.Tooltip("revenue:Q",bin=True,title="Revenue range"),alt.Tooltip("count():Q",title="Orders")]
        ).properties(height=285)
        show(histogram)
    with b:
        st.subheader("Orders by product category")
        counts=filtered.groupby("product_category",as_index=False).agg(orders=("order_id","size"))
        bars=alt.Chart(counts).mark_bar(cornerRadius=5,color="#5079c5").encode(
            y=alt.Y("product_category:N",sort="-x",title=None),x=alt.X("orders:Q",title="Orders"),
            tooltip=["product_category:N","orders:Q"]
        ).properties(height=285)
        show(bars)
    st.subheader("Unit price versus revenue")
    scatter=alt.Chart(filtered).mark_circle(size=35,opacity=.53).encode(
        x=alt.X("unit_price:Q",title="Unit price ($)"),y=alt.Y("revenue:Q",title="Order revenue ($)"),
        color=alt.Color("product_category:N",title="Category",scale=alt.Scale(range=PALETTE)),
        tooltip=[alt.Tooltip("product_category:N",title="Category"),alt.Tooltip("unit_price:Q",format="$,.2f"),alt.Tooltip("revenue:Q",format="$,.2f")]
    ).properties(height=340).interactive()
    show(scatter)
with segments:
    a,b=st.columns(2)
    category_summary=filtered.groupby("product_category",as_index=False).agg(revenue=("revenue","sum"),orders=("order_id","size"))
    region_summary=filtered.groupby("region",as_index=False).agg(revenue=("revenue","sum"),orders=("order_id","size"))
    with a:
        st.subheader("Revenue mix by category")
        show(alt.Chart(category_summary).mark_bar(cornerRadius=5,color="#137b80").encode(y=alt.Y("product_category:N",sort="-x",title=None),x=alt.X("revenue:Q",title="Revenue ($)",axis=alt.Axis(format="$,.0f")),tooltip=[alt.Tooltip("product_category:N"),alt.Tooltip("revenue:Q",format="$,.2f"),"orders:Q"]).properties(height=290))
    with b:
        st.subheader("Revenue by region")
        show(alt.Chart(region_summary).mark_bar(cornerRadius=5,color="#5079c5").encode(y=alt.Y("region:N",sort="-x",title=None),x=alt.X("revenue:Q",title="Revenue ($)",axis=alt.Axis(format="$,.0f")),tooltip=[alt.Tooltip("region:N"),alt.Tooltip("revenue:Q",format="$,.2f"),"orders:Q"]).properties(height=290))

st.markdown('<div class="section-eyebrow">Decision support</div>',unsafe_allow_html=True)
st.subheader("Segment performance")
summary=filtered.groupby(["product_category","region"],as_index=False).agg(Orders=("order_id","size"),Revenue=("revenue","sum"),Rating=("customer_rating","mean"),Delivery_days=("delivery_days","mean"))
summary=summary.rename(columns={"product_category":"Category","region":"Region","Delivery_days":"Avg delivery days"}).sort_values("Revenue",ascending=False)
st.dataframe(summary,hide_index=True,width='stretch',column_config={"Revenue":st.column_config.NumberColumn(format="$%.2f"),"Rating":st.column_config.NumberColumn(format="%.2f"),"Avg delivery days":st.column_config.NumberColumn(format="%.1f")})
st.download_button("Download segment summary (CSV)",summary.to_csv(index=False).encode("utf-8"),file_name="commerce_segment_summary.csv",mime="text/csv")
st.caption("CommerceLens • Calculations use the provided cleaned order records only; no external data or customer IDs are exported.")
