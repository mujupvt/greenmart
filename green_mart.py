import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
# PAGE CONFIG

st.set_page_config(page_title="Sales Model Dashboard", layout="wide")

# DARK THEME
st.markdown("""
<style>
.stApp {
    background-color: #0CB344;
    color: white;
}
[data-testid="metric-container"]{
     background-color:#1F2937;
     border: 1px solid #374151;
     padding: 15px;
     border-radius:10px;
}
h1 , h2, h3, h4 {
     color:red;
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
# Load image
import streamlit as st
import base64

#convert image to base64
def get_base64(img_path):
    with open(img_path,"rb") as f:
        return base64.b64encode(f.read()).decode()

img_base64 = get_base64("1774412163722.png")

st.markdown(f"""
<div style="display:flex; align-items:center; justify-content:center; gap:15px;">
     <img src="data:image/png;base64,{img_base64}" width="80">
     <h1 style="color:#F5F5F5; margin:0;">
         GREEN MART super market
    </h1>
</div>
""",unsafe_allow_html=True)

#LOAD CSV
#Try auto load from repo first
if"supermarket_sales.csv" in os.listdir():
    data = pd.read_csv("supermarket_sales.csv")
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
# DATA VALIDATION

required_cols = ["Date","Product line","Total","Quantity","City","Payment","Rating","Gender"]
if not all(col in data.columns for col in required_cols):
    st.error(f"CSV must contain columns: {required_cols}")
    st.stop()

# TOP  FILTERS FOR MOBILE
st.header("Filters")
col1,col2 = st.columns(2)
with col1:
    city=st.selectbox("Select City",["All"] + list(data["City"].unique()))
with col2:
    product =st.selectbox("Select Product",["All"] + list(data["Product line"].unique()))

filtered = data.copy()
if city !="All":
    filtered =filtered [filtered["City"] == city]
if product !="All":
    filtered =filtered[filtered["Product line"] == product]

# DATA PREPARATION
data["Date"] = pd.to_datetime(data["Date"])
data["month"] = data["Date"].dt.to_period("M").astype(str)

# FILTERING
filtered = data.copy()

if city != "All":
    filtered = filtered[filtered["City"] == city]

if product != "All":
    filtered = filtered[filtered["Product line"] == product]
# KPI CARDS

# Custom KPI card with gradient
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

# Example usage
kpi1, kpi2, kpi3, kpi4 = st.columns(4)

with kpi1:
    gradient_kpi("Total Sales", f"₹{filtered['Total'].sum():,.0f}", "linear-gradient(135deg, #667eea, #764ba2)")
with kpi2:
    gradient_kpi("Total Quantity", f"{int(filtered['Quantity'].sum()):,}", "linear-gradient(135deg, #f7971e, #ffd200)")
with kpi3:
    gradient_kpi("Avg Rating", f"{filtered['Rating'].mean():.2f}", "linear-gradient(135deg, #43cea2, #185a9d)")
with kpi4:
    gradient_kpi("Transactions", f"{filtered.shape[0]:,}", "linear-gradient(135deg, #ff416c, #ff4b2b)")
# GAUGE FUNCTION

def gauge(title, value, color):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        gauge={"axis": {"range": [0, 100]}, "bar": {"color": color}},
        title={"text": title}
    ))
    fig.update_layout(height=220, margin=dict(l=10, r=10, t=40, b=10))
    return fig

# GAUGE VALUES
sales_score = min(filtered["Total"].sum()/1000, 100)
quantity_score = min(filtered["Quantity"].sum()/10, 100)
rating_score = filtered["Rating"].mean() * 20
transaction_score = min(filtered.shape[0]/10, 100)

g1, g2, g3, g4 = st.columns(4)
g1.plotly_chart(gauge("Sales", sales_score, "green"), use_container_width=True)
g2.plotly_chart(gauge("Quantity", quantity_score, "blue"), use_container_width=True)
g3.plotly_chart(gauge("Rating", rating_score, "orange"), use_container_width=True)
g4.plotly_chart(gauge("Transactions", transaction_score, "red"), use_container_width=True)


# BAR CHART - CITY SALES

st.subheader("City-wise Sales")
city_sales = filtered.groupby("City")["Total"].sum().reset_index()
bar_fig = px.bar(city_sales, x="City", y="Total", text_auto=True)
bar_fig.update_layout(
    yaxis_tickprefix="₹",
    yaxis_tickformat=",",
    title="Total Sales by City",
    xaxis_title="City",
    yaxis_title="Sales (₹)"
)
st.plotly_chart(bar_fig, use_container_width=True)


# LINE CHART - MONTHLY SALES

st.subheader("Monthly Sales Trend")

# Aggregate total sales by month
monthly_sales = filtered.groupby("month")["Total"].sum().reset_index()

# Create a formatted label for each point in ₹
monthly_sales["Total_label"] = monthly_sales["Total"].apply(lambda x: f"₹{x:,.0f}")

# Create line chart with markers and data labels
line_fig = px.line(
    monthly_sales,
    x="month",
    y="Total",
    markers=True,
    text="Total_label"  # This adds data labels
)

# Position data labels on top of markers
line_fig.update_traces(textposition="top center")

# Format axes and titles
line_fig.update_layout(
    yaxis_tickprefix="₹",   # Adds rupee symbol
    yaxis_tickformat=",",   # Thousand separators
    title="Monthly Sales Trend",
    xaxis_title="Month",
    yaxis_title="Sales (₹)"
)

# Show chart
st.plotly_chart(line_fig, use_container_width=True)

# STACKED BAR - PRODUCT SALES BY MONTH

st.subheader("Product Sales by Month")
prod_month = filtered.groupby(["month","Product line"])["Total"].sum().reset_index()
prod_month["Total_label"] = prod_month["Total"].apply(lambda x: f"₹{x:,.0f}")

stack_fig = px.bar(
    prod_month,
    x="month",
    y="Total",
    color="Product line",
    text="Total_label"
)
stack_fig.update_traces(textposition="outside")
stack_fig.update_layout(
    yaxis_tickprefix="₹",
    yaxis_tickformat=",",
    title="Product Sales by Month",
    xaxis_title="Month",
    yaxis_title="Sales (₹)"
)
st.plotly_chart(stack_fig, use_container_width=True)


# PIE CHART Gender-wise
st.subheader("Gender-wise Sales")

# Aggregate sales by gender
gender_sales = (
    filtered
    .groupby("Gender")["Total"]
    .sum()
    .reset_index()  # <- fixed
)

# Create pie chart
gender_fig = px.pie(
    gender_sales,
    names="Gender",
    values="Total",
)

# Display chart full width
st.plotly_chart(gender_fig, use_container_width=True)

# DATA TABLE
st.subheader("Sales Data Table")
st.dataframe(filtered)


# DOWNLOAD OPTION
st.download_button(
    "Download Filtered Data",
    filtered.to_csv(index=False),
    "filtered_sales_data.csv",
    "text/csv"
)