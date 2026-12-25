
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Retail Business Intelligence",
    page_icon="📊",
    layout="wide"
)

st.title("Retail Business Intelligence Dashboard")
st.caption("Retail Data Warehouse | Python ETL | SQL | Streamlit")

# Load cleaned CSV data from the GitHub project
@st.cache_data
def load_data():
    project_root = Path(__file__).resolve().parents[1]
    csv_path = project_root / "data" / "retail_sales_clean.csv"

    df = pd.read_csv(csv_path)
    df["order_date"] = pd.to_datetime(df["order_date"])
    return df

try:
    df = load_data()

    # Use completed orders for business performance
    completed = df[
        df["order_status"].str.lower() == "completed"
    ].copy()

    if completed.empty:
        st.warning("No completed sales records found.")
        st.stop()

    # KPI calculations
    total_revenue = completed["revenue"].sum()
    total_orders = completed["order_id"].nunique()
    total_customers = completed["customer_id"].nunique()
    total_products = completed["product_name"].nunique()

    st.subheader("Business Performance")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Revenue", f"₹{total_revenue:,.0f}")
    c2.metric("Completed Orders", f"{total_orders:,}")
    c3.metric("Total Customers", f"{total_customers:,}")
    c4.metric("Total Products", f"{total_products:,}")

    st.divider()

    # Monthly revenue
    st.subheader("Monthly Revenue Analysis")

    monthly = (
        completed.assign(
            month=completed["order_date"].dt.to_period("M").astype(str)
        )
        .groupby("month", as_index=False)["revenue"]
        .sum()
        .sort_values("month")
    )

    fig = px.bar(
        monthly,
        x="month",
        y="revenue",
        title="Monthly Completed-Order Revenue",
        labels={
            "month": "Month",
            "revenue": "Revenue (INR)"
        },
        text_auto=True
    )

    st.plotly_chart(fig, use_container_width=True)

    # Product performance
    st.subheader("Product Performance")

    top_products = (
        completed.groupby("product_name", as_index=False)
        .agg(quantity_sold=("quantity", "sum"))
        .sort_values("quantity_sold", ascending=False)
    )

    fig2 = px.bar(
        top_products,
        x="product_name",
        y="quantity_sold",
        title="Best-Selling Products",
        text_auto=True
    )

    st.plotly_chart(fig2, use_container_width=True)

    st.divider()

    # Customer analytics
    st.subheader("Customer Analytics")

    customer_segments = (
        completed.groupby(
            ["customer_id", "customer_name", "city"],
            as_index=False
        )
        .agg(
            total_orders=("order_id", "nunique"),
            total_spending=("revenue", "sum")
        )
    )

    customer_segments["customer_segment"] = customer_segments[
        "total_spending"
    ].apply(
        lambda x: "Premium" if x >= 50000
        else "Regular" if x >= 20000
        else "Standard"
    )

    fig3 = px.bar(
        customer_segments,
        x="customer_name",
        y="total_spending",
        color="customer_segment",
        title="Customer Spending by Segment",
        labels={
            "customer_name": "Customer",
            "total_spending": "Spending (INR)"
        },
        text_auto=True
    )

    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("Customer Segmentation Details")

    st.dataframe(
        customer_segments,
        use_container_width=True
    )

    st.divider()

    # Detailed sales records
    st.subheader("Sales Records")

    st.dataframe(
        completed.sort_values("order_date", ascending=False),
        use_container_width=True
    )

    st.caption(
        "Dashboard data source: cleaned retail_sales_clean.csv. "
        "Only completed orders are included in performance metrics."
    )

except Exception as error:
    st.error(f"Dashboard error: {error}")
