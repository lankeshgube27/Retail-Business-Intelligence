import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import text
from etl.db_connection import engine

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Retail Business Intelligence",
    page_icon="📊",
    layout="wide"
)

st.title("Retail Business Intelligence Dashboard")
st.caption("Enterprise Retail Data Warehouse | SQL + Python")


# FETCH DASHBOARD DATA
@st.cache_data(ttl=60)
def load_data():

    with engine.connect() as conn:

        # 1. Total Revenue
        revenue = pd.read_sql(text("""
            SELECT SUM(oi.quantity * oi.unit_price) AS revenue
            FROM orders o
            JOIN order_items oi ON o.order_id = oi.order_id
            WHERE o.order_status = 'Completed'
        """), conn)

        # 2. Completed Orders
        orders = pd.read_sql(text("""
            SELECT COUNT(*) AS total_orders
            FROM orders
            WHERE order_status = 'Completed'
        """), conn)

        # 3. Total Customers
        customers = pd.read_sql(text("""
            SELECT COUNT(*) AS total_customers
            FROM customers
        """), conn)

        # 4. Total Products
        products = pd.read_sql(text("""
            SELECT COUNT(*) AS total_products
            FROM products
        """), conn)

        # 5. Monthly Revenue
        monthly = pd.read_sql(text("""
            SELECT
                DATE_FORMAT(o.order_date, '%Y-%m') AS month,
                SUM(oi.quantity * oi.unit_price) AS revenue
            FROM orders o
            JOIN order_items oi ON o.order_id = oi.order_id
            WHERE o.order_status = 'Completed'
            GROUP BY DATE_FORMAT(o.order_date, '%Y-%m')
            ORDER BY month
        """), conn)

        # 6. Top Products
        top_products = pd.read_sql(text("""
            SELECT
                p.product_name,
                SUM(oi.quantity) AS quantity_sold
            FROM products p
            JOIN order_items oi ON p.product_id = oi.product_id
            JOIN orders o ON oi.order_id = o.order_id
            WHERE o.order_status = 'Completed'
            GROUP BY p.product_id, p.product_name
            ORDER BY quantity_sold DESC
        """), conn)

        # 7. Inventory Alerts
        inventory = pd.read_sql(text("""
            SELECT
                p.product_name,
                s.store_name,
                i.stock_quantity,
                i.reorder_level
            FROM inventory i
            JOIN products p ON i.product_id = p.product_id
            JOIN stores s ON i.store_id = s.store_id
            WHERE i.stock_quantity < i.reorder_level
        """), conn)

        # 8. Profit Analytics
        profit = pd.read_sql(text("""
            SELECT
                SUM(oi.quantity * oi.unit_price) AS revenue,
                SUM(oi.quantity * p.cost_price) AS total_cost,
                SUM(oi.quantity * (oi.unit_price - p.cost_price))
                    AS gross_profit,
                ROUND(
                    SUM(oi.quantity * (oi.unit_price - p.cost_price))
                    / NULLIF(SUM(oi.quantity * oi.unit_price), 0) * 100,
                    2
                ) AS profit_margin
            FROM orders o
            JOIN order_items oi ON o.order_id = oi.order_id
            JOIN products p ON oi.product_id = p.product_id
            WHERE o.order_status = 'Completed'
        """), conn)

        # 9. Customer Segmentation
        customer_segments = pd.read_sql(text("""
            WITH customer_sales AS (
                SELECT
                    c.customer_id,
                    c.customer_name,
                    c.city,
                    COUNT(DISTINCT o.order_id) AS total_orders,
                    SUM(oi.quantity * oi.unit_price) AS total_spending
                FROM customers c
                JOIN orders o ON c.customer_id = o.customer_id
                JOIN order_items oi ON o.order_id = oi.order_id
                WHERE o.order_status = 'Completed'
                GROUP BY c.customer_id, c.customer_name, c.city
            )
            SELECT *,
                CASE
                    WHEN total_spending >= 50000 THEN 'Premium'
                    WHEN total_spending >= 20000 THEN 'Regular'
                    ELSE 'Standard'
                END AS customer_segment
            FROM customer_sales
            ORDER BY total_spending DESC
        """), conn)

    # RETURN ALL DATA
    return (
        revenue, orders, customers, products,
        monthly, top_products, inventory,
        profit, customer_segments
    )


# DASHBOARD EXECUTION
try:

    (
        revenue, orders, customers, products,
        monthly, top_products, inventory,
        profit, customer_segments
    ) = load_data()

    # KPI CARDS
    st.subheader("Business Performance")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Revenue",
        f"₹{revenue.iloc[0]['revenue']:,.0f}"
    )

    c2.metric(
        "Completed Orders",
        int(orders.iloc[0]["total_orders"])
    )

    c3.metric(
        "Total Customers",
        int(customers.iloc[0]["total_customers"])
    )

    c4.metric(
        "Total Products",
        int(products.iloc[0]["total_products"])
    )

    # PROFITABILITY ANALYSIS
    st.subheader("Profitability Analysis")

    p1, p2, p3 = st.columns(3)

    p1.metric(
        "Gross Profit",
        f"₹{profit.iloc[0]['gross_profit']:,.0f}"
    )

    p2.metric(
        "Total Product Cost",
        f"₹{profit.iloc[0]['total_cost']:,.0f}"
    )

    p3.metric(
        "Profit Margin",
        f"{profit.iloc[0]['profit_margin']:.2f}%"
    )

    st.divider()

    # MONTHLY REVENUE
    st.subheader("Monthly Revenue Analysis")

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

    # PRODUCT PERFORMANCE
    st.subheader("Product Performance")

    fig2 = px.bar(
        top_products,
        x="product_name",
        y="quantity_sold",
        title="Best-Selling Products",
        text_auto=True
    )

    st.plotly_chart(fig2, use_container_width=True)

    st.divider()

    # CUSTOMER ANALYTICS
    st.subheader("Customer Analytics")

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
        customer_segments[
            [
                "customer_name",
                "city",
                "total_orders",
                "total_spending",
                "customer_segment"
            ]
        ],
        use_container_width=True
    )

    st.divider()

    # INVENTORY ANALYSIS
    st.subheader("Low Stock Inventory Alerts")

    if inventory.empty:
        st.success("All products have sufficient inventory.")
    else:
        st.warning("Some products need restocking.")
        st.dataframe(inventory, use_container_width=True)

    # DETAILED SALES RECORDS
    with st.expander("View detailed sales records"):
        st.dataframe(monthly, use_container_width=True)

except Exception as error:
    st.error(f"Dashboard error: {error}")
