import pandas as pd
import streamlit as st

st.set_page_config(page_title="Superstore Dashboard", layout="wide")
st.title("Superstore Executive Dashboard")

df = pd.read_csv("superstore.csv", encoding="latin1")
df["Order Date"] = pd.to_datetime(df["Order Date"], format="mixed")
df["Year"] = df["Order Date"].dt.year
first_year = df.groupby("Customer ID")["Year"].min()


st.sidebar.header("Filters")
year = st.sidebar.selectbox("Year", ["All"] + sorted(df["Year"].unique().tolist()))
regions = st.sidebar.multiselect("Region", sorted(df["Region"].unique()))
categories = st.sidebar.multiselect("Category", sorted(df["Category"].unique()))
spend = st.sidebar.number_input("Assumed marketing spend per year ($)",
                                min_value=0, value=20000, step=1000)

base = df.copy()
if regions:
    base = base[base["Region"].isin(regions)]
if categories:
    base = base[base["Category"].isin(categories)]
data = base if year == "All" else base[base["Year"] == year]

if data.empty:
    st.warning("No data for these filters.")
    st.stop()

# KPIs
revenue = data["Sales"].sum()
aov = revenue / data["Order ID"].nunique()


if year == "All":
    total_spend, new_customers = spend * df["Year"].nunique(), len(first_year)
else:
    total_spend, new_customers = spend, (first_year == year).sum()
cac = f"${total_spend / new_customers:,.2f}" if new_customers else "N/A"

# Churn: customers from the previous year who did not return
current = base["Year"].max() if year == "All" else year
previous_ids = set(base.loc[base["Year"] == current - 1, "Customer ID"])
current_ids = set(base.loc[base["Year"] == current, "Customer ID"])
churn = f"{len(previous_ids - current_ids) / len(previous_ids):.1%}" if previous_ids else "N/A"

c1, c2, c3, c4 = st.columns(4)
c1.metric("Revenue", f"${revenue:,.0f}", border=True)
c2.metric("Average Order Value", f"${aov:,.2f}", border=True)
c3.metric("CAC (assumed spend)", cac, border=True)
c4.metric(f"Churn Rate ({current})", churn, border=True)

st.caption("CAC uses an assumed marketing budget. Churn is the share of last year's "
           "customers who did not order again this year.")

import plotly.express as px

# Trend area chart
monthly = data.resample("MS", on="Order Date")["Sales"].sum().reset_index()
fig_trend = px.area(monthly, x="Order Date", y="Sales", title="Monthly Revenue Trend")

# Geographic heatmap
pairs = """Alabama AL,Alaska AK,Arizona AZ,Arkansas AR,California CA,Colorado CO,
Connecticut CT,Delaware DE,District of Columbia DC,Florida FL,Georgia GA,Hawaii HI,
Idaho ID,Illinois IL,Indiana IN,Iowa IA,Kansas KS,Kentucky KY,Louisiana LA,Maine ME,
Maryland MD,Massachusetts MA,Michigan MI,Minnesota MN,Mississippi MS,Missouri MO,
Montana MT,Nebraska NE,Nevada NV,New Hampshire NH,New Jersey NJ,New Mexico NM,
New York NY,North Carolina NC,North Dakota ND,Ohio OH,Oklahoma OK,Oregon OR,
Pennsylvania PA,Rhode Island RI,South Carolina SC,South Dakota SD,Tennessee TN,
Texas TX,Utah UT,Vermont VT,Virginia VA,Washington WA,West Virginia WV,
Wisconsin WI,Wyoming WY"""
codes = dict(p.strip().rsplit(" ", 1) for p in pairs.split(","))

states = data.groupby("State", as_index=False)["Sales"].sum()
states["Code"] = states["State"].map(codes)
fig_map = px.choropleth(states, locations="Code", locationmode="USA-states",
                        color="Sales", scope="usa", hover_name="State",
                        color_continuous_scale="Blues", title="Revenue by State")

fig_map.update_geos(bgcolor="rgba(0,0,0,0)")
fig_map.update_layout(height=500, margin=dict(l=0, r=0, t=50, b=0))

st.plotly_chart(fig_trend)
st.plotly_chart(fig_map)

# Drill-down
st.subheader("Drill Down")
left2, right2 = st.columns(2)

with left2:
    fig_tree = px.treemap(data, path=[px.Constant("All"), "Category", "Sub-Category", "Product Name"],
                          values="Sales", maxdepth=2, title="Sales by Category (click a box)")
    st.plotly_chart(fig_tree)

with right2:
    pick_year = st.selectbox("Drill into year", ["All years"] + sorted(data["Year"].unique().tolist()))
    if pick_year == "All years":
        period = data["Year"].astype(str)
        subset = data
    else:
        subset = data[data["Year"] == pick_year]
        pick_q = st.selectbox("Drill into quarter", ["All quarters", "Q1", "Q2", "Q3", "Q4"])
        quarter = "Q" + subset["Order Date"].dt.quarter.astype(str)
        if pick_q == "All quarters":
            period = quarter
        else:
            subset = subset[quarter == pick_q]
            period = subset["Order Date"].dt.strftime("%m-%b")

    totals = subset.groupby(period.rename("Period"))["Sales"].sum().reset_index()
    fig_time = px.bar(totals, x="Period", y="Sales", title="Sales Over Time")
    fig_time.update_xaxes(type="category")
    st.plotly_chart(fig_time)