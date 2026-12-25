import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text

# this comes from queries.py
from queries import Q, BUSINESS_QUESTIONS

# 1. CONFIGURATION

st.set_page_config(page_title="Cart2Insights", page_icon="🛒", layout="wide")

# Database settings - edit these here, not in the sidebar
DB_USER = "postgres"
DB_PASSWORD = "Sadiya123"  # change your password Sadiya
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "Cart2Insights"


ENGINE = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    
)


def query_df(query):
    with ENGINE.connect() as conn:
        return pd.read_sql_query(text(query), conn)


def heading(title, subtitle=""):
    st.title(title)
    if subtitle:
        st.caption(subtitle)


def show_table(df):
    if df.empty:
        st.info("No data available.")
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)


def show_chart(df, chart_type, x, y):
    if df.empty:
        st.info("No chart data available.")
        return

    data = df.set_index(x)[y]

    if chart_type == "line":
        st.line_chart(data, use_container_width=True)
    elif chart_type == "area":
        st.area_chart(data, use_container_width=True)
    else:
        st.bar_chart(data, use_container_width=True)


def load_chart(query, chart_type, x, y):
    df = query_df(query)
    show_chart(df, chart_type, x, y)
    return df


def money(value):
    return f"${float(value or 0):,.2f}"


# TOP NAVIGATION BAR

st.subheader("🛒 Cart2Insights")
st.caption("E-commerce Analytics | Business Intelligence")

tabs = st.tabs(
    [
        "📊 Business Overview",
        "💰 Sales Analysis",
        "👥 Customer Analysis",
        "🏪 Seller & Product",
        "🚚 Delivery Analysis",
        "⭐ Customer Experience",
        "💡 Business Questions",
    ]
)

with tabs[0]:
    page = "Business Overview"

with tabs[1]:
    page = "Sales Analysis"

with tabs[2]:
    page = "Customer Analysis"

with tabs[3]:
    page = "Seller & Product"

with tabs[4]:
    page = "Delivery Analysis"

with tabs[5]:
    page = "Customer Experience"

with tabs[6]:
    page = "Business Questions"


# BUSINESS OVERVIEW

with tabs[0]:

    heading("Business Overview", "Overall business performance.")

    df = query_df(Q["overview"])

    if not df.empty:
        v = df.iloc[0]

        cols = st.columns(3)

        metrics = [
            ("Total Revenue", money(v["revenue"])),
            ("Total Orders", f'{int(v["orders"]):,}'),
            ("Total Customers", f'{int(v["customers"]):,}'),
            ("Total Sellers", f'{int(v["sellers"]):,}'),
            ("Average Order Value", money(v["aov"])),
            (
                "Average Review Score",
                f'{v["rating"]:.2f}/5' if pd.notna(v["rating"]) else "N/A",
            ),
        ]

        for i, (label, value) in enumerate(metrics):
            with cols[i % 3]:
                st.metric(label, value)

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Monthly Revenue")
        load_chart(Q["monthly"], "line", "month", "revenue")

    with right:
        st.subheader("Revenue by Category")
        data = query_df(Q["category"])
        show_chart(data, "bar", "category", "revenue")


# SALES ANALYSIS

with tabs[1]:

    heading("Sales Analysis", "Explore revenue, products and locations.")

    st.subheader("Monthly Revenue Trend")
    load_chart(Q["monthly"], "line", "month", "revenue")

    left, right = st.columns(2)

    with left:
        st.subheader("Revenue by Category")
        data = query_df(Q["category"])
        show_chart(data, "bar", "category", "revenue")

    with right:
        st.subheader("Top Selling Products")
        data = query_df(Q["products"])
        show_chart(data, "bar", "product_id", "units_sold")

    st.subheader("Sales by State")
    data = query_df(Q["location"])
    show_chart(data, "bar", "state", "revenue")
    show_table(data)


# CUSTOMER ANALYSIS

with tabs[2]:

    heading("Customer Analysis", "Understand customer behaviour and spending.")

    left, right = st.columns(2)

    with left:
        st.subheader("Customer Distribution")
        data = query_df(Q["customers"])
        show_chart(data, "bar", "state", "customers")

    with right:
        st.subheader("Repeat vs One-Time Customers")
        data = query_df(Q["repeat"])
        show_chart(data, "bar", "customer_type", "customers")

    st.divider()

    st.subheader("Top Customers by Spending")
    data = query_df(Q["spending"])
    show_table(data)


# SELLER & PRODUCT ANALYSIS

with tabs[3]:

    heading("Seller & Product Analysis", "Explore seller performance.")

    st.subheader("Top Sellers by Revenue")
    data = query_df(Q["sellers"])
    show_chart(data, "bar", "city", "revenue")
    show_table(data)

    st.info(
        "The dataset does not contain seller names. "
        "Seller performance is represented using seller location and revenue."
    )


# DELIVERY ANALYSIS

with tabs[4]:

    heading("Delivery Analysis", "Measure delivery speed and delays.")

    data = query_df(Q["delivery"])

    st.subheader("Delivery Status")
    show_chart(data, "bar", "delivery_status", "orders")
    show_table(data)

    st.divider()

    st.subheader("Average Delivery Days by State")
    location = query_df(Q["delivery_location"])
    show_chart(location, "bar", "state", "average_days")
    show_table(location)

    st.divider()

    st.subheader("Delivery Status vs Customer Rating")
    delay = query_df(Q["delay_review"])
    show_chart(delay, "bar", "delivery_status", "average_rating")
    show_table(delay)


# CUSTOMER EXPERIENCE

with tabs[5]:

    heading("Customer Experience", "Understand customer satisfaction.")

    left, right = st.columns(2)

    with left:
        st.subheader("Review Score Distribution")
        data = query_df(Q["reviews"])
        show_chart(data, "bar", "review_score", "reviews")

    with right:
        st.subheader("Average Rating by Category")
        data = query_df(Q["review_category"])
        show_chart(data, "bar", "category", "rating")

    st.divider()

    st.subheader("Category Review Details")
    show_table(query_df(Q["review_category"]))


# BUSINESS QUESTIONS

with tabs[6]:

    heading(
        "Business Questions",
        "Select a business question, execute its SQL and explore the result.",
    )

    selected = st.selectbox(
        "Choose a business question", list(BUSINESS_QUESTIONS.keys())
    )

    question = BUSINESS_QUESTIONS[selected]

    st.subheader(selected)
    st.write(question["explanation"])

    st.caption("SQL concepts: " + question["concept"])

    with st.expander("View SQL Query"):
        st.code(question["sql"], language="sql")

    if st.button("Run SQL Query", type="primary"):
        try:
            result = query_df(question["sql"])

            st.success(f"{len(result):,} records retrieved.")

            if result.empty:
                st.info("No records found.")
            else:
                show_table(result)

        except Exception as error:
            st.error("Unable to execute this query.")
            st.code(str(error))


# FOOTER

st.divider()
st.caption(
    "Cart2Insights | PostgreSQL | Python | Pandas | Streamlit | Developed by Sadiya Halima"
)
