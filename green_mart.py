
import os
import base64
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit.components.v1 as components

# ============================================================
# 1. PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Sales Model Dashboard",
    layout="wide"
)

# ============================================================
# 2. ORIGINAL DESIGN - CSS
# ============================================================

st.markdown("""
<style>
.stApp {
    background-color: #0CB344;
    color: white;
}

[data-testid="metric-container"] {
    background-color: #1F2937;
    border: 1px solid #374151;
    padding: 15px;
    border-radius: 10px;
}

h1, h2, h3, h4 {
    color: red;
}

div.stDownloadButton > button {
    background: linear-gradient(135deg, #16a34a, #22c55e) !important;
    color: white !important;
    border-radius: 10px !important;
    padding: 10px 18px !important;
    font-weight: bold !important;
    border: none !important;
}

div.stDownloadButton > button:hover {
    background: linear-gradient(#EEAECA, #94BBE9) !important;
}
</style>
""", unsafe_allow_html=True)

# ============================================================
# 3. LOAD IMAGE - LOGO
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

logo_path = os.path.join(BASE_DIR, "1774412163722.png")

def get_base64(img_path):
    with open(img_path, "rb") as f:
        return base64.b64encode(f.read()).decode()

# HTML HEADER FIX
if os.path.exists(logo_path):

    img_base64 = get_base64(logo_path)

    components.html(
        f"""
        <div style="
            display:flex;
            align-items:center;
            justify-content:center;
            gap:15px;
            width:100%;
            padding:10px;
        ">
            <img
                src="data:image/png;base64,{img_base64}"
                style="width:80px;height:auto;"
            />

            <h1 style="
                color:#F5F5F5;
                margin:0;
                font-size:32px;
                font-weight:bold;
                font-family:Arial,sans-serif;
            ">
                GREEN MART super market
            </h1>
        </div>
        """,
        height=110
    )

else:

    st.markdown("""
    <h1 style="
        color:#F5F5F5;
        text-align:center;
    ">
        GREEN MART super market
    </h1>
    """, unsafe_allow_html=True)

# ============================================================
# 4. LOAD CSV
# ============================================================

csv_path = os.path.join(BASE_DIR, "supermarket_sales.csv")

if os.path.exists(csv_path):

    data = pd.read_csv(csv_path)

else:

    st.sidebar.header("Upload supermarket_sales.csv")

    uploaded_file = st.sidebar.file_uploader(
        "Upload supermarket_sales.csv",
        type=["csv"]
    )

    if uploaded_file is None:
        st.info("Upload supermarket_sales.csv to view dashboard")
        st.stop()

    data = pd.read_csv(uploaded_file)

# ============================================================
# 5. DATA VALIDATION
# ============================================================

required_cols = [
    "Date",
    "Product line",
    "Total",
    "Quantity",
    "City",
    "Payment",
    "Rating",
    "Gender"
]

missing_cols = [
    col for col in required_cols
    if col not in data.columns
]

if missing_cols:
    st.error(f"CSV is missing columns: {missing_cols}")
    st.stop()

# ============================================================
# 6. DATA PREPARATION
# ============================================================

data["Date"] = pd.to_datetime(
    data["Date"],
    errors="coerce"
)

data["Total"] = pd.to_numeric(
    data["Total"],
    errors="coerce"
)

data["Quantity"] = pd.to_numeric(
    data["Quantity"],
    errors="coerce"
)

data["Rating"] = pd.to_numeric(
    data["Rating"],
    errors="coerce"
)

data = data.dropna(
    subset=["Date", "Total", "Quantity"]
).copy()

data["month"] = data["Date"].dt.to_period("M").astype(str)

if data.empty:
    st.error("No valid data available in CSV.")
    st.stop()

# ============================================================
# 7. TOP FILTERS
# ============================================================

st.header("Filters")

col1, col2 = st.columns(2)

with col1:

    city = st.selectbox(
        "Select City",
        ["All"] + sorted(
            data["City"].dropna().unique().tolist()
        )
    )

with col2:

    product = st.selectbox(
        "Select Product",
        ["All"] + sorted(
            data["Product line"].dropna().unique().tolist()
        )
    )

# ============================================================
# 8. FILTER DATA
# ============================================================

filtered = data.copy()

if city != "All":
    filtered = filtered[filtered["City"] == city]

if product != "All":
    filtered = filtered[
        filtered["Product line"] == product
    ]

# ============================================================
# 9. KPI CARDS
# ============================================================

def gradient_kpi(title, value, gradient):

    st.markdown(f"""
    <div style="
        background: {gradient};
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
        font-family: Arial, sans-serif;
        margin-bottom: 10px;
    ">
        <h3 style="margin:0">{title}</h3>
        <h2 style="margin:0">{value}</h2>
    </div>
    """, unsafe_allow_html=True)

total_sales = filtered["Total"].sum()

total_quantity = filtered["Quantity"].sum()

avg_rating = filtered["Rating"].mean()

transactions = filtered.shape[0]

kpi1, kpi2, kpi3, kpi4 = st.columns(4)

with kpi1:
    gradient_kpi(
        "Total Sales",
        f"₹{total_sales:,.0f}",
        "linear-gradient(135deg, #667eea, #764ba2)"
    )

with kpi2:
    gradient_kpi(
        "Total Quantity",
        f"{int(total_quantity):,}",
        "linear-gradient(135deg, #f7971e, #ffd200)"
    )

with kpi3:

    rating_value = (
        f"{avg_rating:.2f}"
        if pd.notna(avg_rating)
        else "N/A"
    )

    gradient_kpi(
        "Avg Rating",
        rating_value,
        "linear-gradient(135deg, #43cea2, #185a9d)"
    )

with kpi4:
    gradient_kpi(
        "Transactions",
        f"{transactions:,}",
        "linear-gradient(135deg, #ff416c, #ff4b2b)"
    )

# ============================================================
# 10. GAUGE FUNCTION
# ============================================================

def gauge(title, value, color):

    value = max(0, min(float(value), 100))

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": color}
            },
            title={"text": title}
        )
    )

    fig.update_layout(
        height=220,
        margin=dict(l=10, r=10, t=40, b=10)
    )

    return fig

# ============================================================
# 11. GAUGE VALUES
# ============================================================

sales_score = min(total_sales / 1000, 100)

quantity_score = min(total_quantity / 10, 100)

rating_score = (
    avg_rating * 20
    if pd.notna(avg_rating)
    else 0
)

transaction_score = min(transactions / 10, 100)

g1, g2, g3, g4 = st.columns(4)

g1.plotly_chart(
    gauge("Sales", sales_score, "green"),
    use_container_width=True
)

g2.plotly_chart(
    gauge("Quantity", quantity_score, "blue"),
    use_container_width=True
)

g3.plotly_chart(
    gauge("Rating", rating_score, "orange"),
    use_container_width=True
)

g4.plotly_chart(
    gauge("Transactions", transaction_score, "red"),
    use_container_width=True
)

# ============================================================
# 12. BAR CHART - CITY SALES
# ============================================================

st.subheader("City-wise Sales")

city_sales = (
    filtered.groupby("City")["Total"]
    .sum()
    .reset_index()
)

bar_fig = px.bar(
    city_sales,
    x="City",
    y="Total",
    text_auto=True
)

bar_fig.update_layout(
    yaxis_tickprefix="₹",
    yaxis_tickformat=",",
    title="Total Sales by City",
    xaxis_title="City",
    yaxis_title="Sales (₹)"
)

st.plotly_chart(
    bar_fig,
    use_container_width=True
)

# ============================================================
# 13. LINE CHART - MONTHLY SALES
# ============================================================

st.subheader("Monthly Sales Trend")

monthly_sales = (
    filtered.groupby("month")["Total"]
    .sum()
    .reset_index()
)

monthly_sales["Total_label"] = monthly_sales["Total"].apply(
    lambda x: f"₹{x:,.0f}"
)

line_fig = px.line(
    monthly_sales,
    x="month",
    y="Total",
    markers=True,
    text="Total_label"
)

line_fig.update_traces(
    textposition="top center"
)

line_fig.update_layout(
    yaxis_tickprefix="₹",
    yaxis_tickformat=",",
    title="Monthly Sales Trend",
    xaxis_title="Month",
    yaxis_title="Sales (₹)"
)

st.plotly_chart(
    line_fig,
    use_container_width=True
)

# ============================================================
# 14. STACKED BAR - PRODUCT SALES BY MONTH
# ============================================================

st.subheader("Product Sales by Month")

prod_month = (
    filtered.groupby(
        ["month", "Product line"]
    )["Total"]
    .sum()
    .reset_index()
)

prod_month["Total_label"] = prod_month["Total"].apply(
    lambda x: f"₹{x:,.0f}"
)

stack_fig = px.bar(
    prod_month,
    x="month",
    y="Total",
    color="Product line",
    text="Total_label"
)

stack_fig.update_traces(
    textposition="outside"
)

stack_fig.update_layout(
    yaxis_tickprefix="₹",
    yaxis_tickformat=",",
    title="Product Sales by Month",
    xaxis_title="Month",
    yaxis_title="Sales (₹)"
)

st.plotly_chart(
    stack_fig,
    use_container_width=True
)

# ============================================================
# 15. PIE CHART - GENDER-WISE SALES
# ============================================================

st.subheader("Gender-wise Sales")

gender_sales = (
    filtered.groupby("Gender")["Total"]
    .sum()
    .reset_index()
)

gender_fig = px.pie(
    gender_sales,
    names="Gender",
    values="Total"
)

st.plotly_chart(
    gender_fig,
    use_container_width=True
)

# ============================================================
# 16. DATA TABLE
# ============================================================

st.subheader("Sales Data Table")

st.dataframe(
    filtered,
    use_container_width=True
)

# ============================================================
# 17. DOWNLOAD OPTION
# ============================================================

st.download_button(
    "Download Filtered Data",
    filtered.to_csv(index=False).encode("utf-8"),
    "filtered_sales_data.csv",
    "text/csv"
)
