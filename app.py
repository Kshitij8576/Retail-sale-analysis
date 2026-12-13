import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------------------------------------
# 1. PAGE CONFIG & CUSTOM STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="Retail Sales Executive Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for clean KPI cards and spacing
st.markdown("""
    <style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }
    div[data-testid="metric-container"] {
        background-color: #1E2129;
        border: 1px solid #2E3440;
        padding: 15px 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    </style>
""", unsafe_allow_html=True)

# Set global Matplotlib styling to blend with dark/light themes cleanly
plt.rcParams["figure.facecolor"] = "none"
plt.rcParams["axes.facecolor"] = "none"
plt.rcParams["axes.edgecolor"] = "#555555"
plt.rcParams["axes.labelcolor"] = "#AAAAAA"
plt.rcParams["xtick.color"] = "#AAAAAA"
plt.rcParams["ytick.color"] = "#AAAAAA"
plt.rcParams["text.color"] = "#EAEAEA"

# Color palette (Modern corporate blues, teals, and accents)
PALETTE = ["#4F8BF9", "#00C49F", "#FFBB28", "#FF8042", "#A28DFF", "#FF6B8B"]

# ---------------------------------------------------------
# 2. DATA LOADING & FEATURE ENGINEERING
# ---------------------------------------------------------
@st.cache_data
def load_data(file_path):
    df = pd.read_csv(file_path)
    df["Date"] = pd.to_datetime(df["Date"])
    df["Sales"] = df["Quantity"] * df["Unit_Price"]
    df["Month"] = df["Date"].dt.to_period("M").astype(str)
    df["Day_of_Week"] = df["Date"].dt.day_name()
    return df

try:
    df = load_data("sales.csv")
except FileNotFoundError:
    st.error("`sales.csv` not found. Please place it in the same directory as `app.py`.")
    st.stop()

# ---------------------------------------------------------
# 3. SIDEBAR FILTERS
# ---------------------------------------------------------
st.sidebar.header("🔍 Dashboard Filters")

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

selected_cities = st.sidebar.multiselect(
    "Select Cities",
    options=sorted(df["City"].unique()),
    default=sorted(df["City"].unique())
)

selected_categories = st.sidebar.multiselect(
    "Select Categories",
    options=sorted(df["Category"].unique()),
    default=sorted(df["Category"].unique())
)

# Apply filters safely
if len(date_range) == 2:
    start_date, end_date = date_range
    filtered_df = df[
        (df["Date"].dt.date >= start_date) &
        (df["Date"].dt.date <= end_date) &
        (df["City"].isin(selected_cities)) &
        (df["Category"].isin(selected_categories))
    ]
else:
    filtered_df = df[
        (df["City"].isin(selected_cities)) &
        (df["Category"].isin(selected_categories))
    ]

if filtered_df.empty:
    st.warning("No data matches your current filter selection. Adjust the filters in the sidebar.")
    st.stop()

# ---------------------------------------------------------
# 4. HEADER & EXECUTIVE KPIs
# ---------------------------------------------------------
st.title("📊 Retail Sales Executive Dashboard")
st.caption("Interactive performance overview across categories, cities, and product lines.")

total_sales = filtered_df["Sales"].sum()
total_orders = filtered_df["Order_ID"].nunique()
total_quantity = filtered_df["Quantity"].sum()
avg_order_value = filtered_df.groupby("Order_ID")["Sales"].sum().mean()
avg_basket_size = filtered_df.groupby("Order_ID")["Quantity"].sum().mean()
top_city = filtered_df.groupby("City")["Sales"].sum().idxmax()

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Revenue", f"₹{total_sales:,.0f}")
col2.metric("Total Orders", f"{total_orders:,}")
col3.metric("Units Sold", f"{total_quantity:,}")
col4.metric("Avg Order Value", f"₹{avg_order_value:,.0f}")
col5.metric("Avg Basket Size", f"{avg_basket_size:.1f} units", delta=f"Top: {top_city}")

st.divider()

# ---------------------------------------------------------
# 5. TABBED ANALYTICS VIEW
# ---------------------------------------------------------
tab_overview, tab_products, tab_data = st.tabs([
    "📈 Sales & Trends Overview",
    "🏆 Product & City Deep-Dive",
    "📋 Filtered Data & Export"
])

# === TAB 1: SALES & TRENDS OVERVIEW ===
with tab_overview:
    row1_col1, row1_col2 = st.columns([2, 1])

    # Chart 1: Monthly Sales Trend (Line + Area Fill)
    with row1_col1:
        st.subheader("Monthly Revenue Trend")
        monthly_sales = filtered_df.groupby("Month")["Sales"].sum().sort_index()

        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(monthly_sales.index, monthly_sales.values, marker="o", linewidth=2.5, color="#4F8BF9")
        ax.fill_between(monthly_sales.index, monthly_sales.values, color="#4F8BF9", alpha=0.15)

        for i, val in enumerate(monthly_sales.values):
            ax.annotate(f"₹{val:,.0f}", (monthly_sales.index[i], val),
                        textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5)

        ax.set_ylabel("Revenue (₹)")
        ax.grid(axis="y", linestyle="--", alpha=0.25)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.xticks(rotation=30)
        st.pyplot(fig, use_container_width=True)

    # Chart 2: Sales Share by Category (Donut Chart)
    with row1_col2:
        st.subheader("Revenue Share by Category")
        category_sales = filtered_df.groupby("Category")["Sales"].sum().sort_values(ascending=False)

        fig, ax = plt.subplots(figsize=(5, 4))
        wedges, texts, autotexts = ax.pie(
            category_sales.values,
            labels=category_sales.index,
            autopct="%1.1f%%",
            startangle=140,
            colors=PALETTE[:len(category_sales)],
            pctdistance=0.78,
            wedgeprops={"width": 0.42, "edgecolor": "#1E2129", "linewidth": 2}
        )
        for autotext in autotexts:
            autotext.set_color("white")
            autotext.set_fontsize(8.5)
            autotext.set_weight("bold")

        ax.axis("equal")
        st.pyplot(fig, use_container_width=True)

    st.divider()

    row2_col1, row2_col2 = st.columns(2)

    # Chart 3: Sales by City (Vertical Bar Chart with Labels)
    with row2_col1:
        st.subheader("Revenue by City")
        city_sales = filtered_df.groupby("City")["Sales"].sum().sort_values(ascending=False)

        fig, ax = plt.subplots(figsize=(6, 3.8))
        bars = ax.bar(city_sales.index, city_sales.values, color="#00C49F", width=0.55)

        for bar in bars:
            yval = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, yval, f"₹{yval:,.0f}",
                    ha="center", va="bottom", fontsize=9)

        ax.set_ylabel("Revenue (₹)")
        ax.grid(axis="y", linestyle="--", alpha=0.25)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        st.pyplot(fig, use_container_width=True)

    # Chart 4: Sales by Day of Week (Behavioral Insight)
    with row2_col2:
        st.subheader("Sales Performance by Day of Week")
        days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        dow_sales = (
            filtered_df.groupby("Day_of_Week")["Sales"]
            .sum()
            .reindex(days_order)
            .fillna(0)
        )

        fig, ax = plt.subplots(figsize=(6, 3.8))
        ax.bar(dow_sales.index, dow_sales.values, color="#FFBB28", width=0.6)
        ax.set_ylabel("Revenue (₹)")
        ax.grid(axis="y", linestyle="--", alpha=0.25)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.xticks(rotation=30)
        st.pyplot(fig, use_container_width=True)

# === TAB 2: PRODUCT & CITY DEEP-DIVE ===
with tab_products:
    prod_col1, prod_col2 = st.columns(2)

    # Chart 5: Top 10 Products by Revenue (Horizontal Bar Chart)
    with prod_col1:
        st.subheader("Top 10 Products by Revenue")
        top_rev_products = (
            filtered_df.groupby("Product")["Sales"]
            .sum()
            .sort_values(ascending=True)
            .tail(10)
        )

        fig, ax = plt.subplots(figsize=(6, 4.5))
        bars = ax.barh(top_rev_products.index, top_rev_products.values, color="#4F8BF9", height=0.6)

        for bar in bars:
            xval = bar.get_width()
            ax.text(xval, bar.get_y() + bar.get_height()/2, f" ₹{xval:,.0f}",
                    va="center", ha="left", fontsize=8.5)

        ax.set_xlabel("Revenue (₹)")
        ax.set_xlim(0, top_rev_products.max() * 1.18)
        ax.grid(axis="x", linestyle="--", alpha=0.25)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        st.pyplot(fig, use_container_width=True)

    # Chart 6: Top 10 Products by Units Sold (Horizontal Bar Chart)
    with prod_col2:
        st.subheader("Top 10 Products by Units Sold")
        top_qty_products = (
            filtered_df.groupby("Product")["Quantity"]
            .sum()
            .sort_values(ascending=True)
            .tail(10)
        )

        fig, ax = plt.subplots(figsize=(6, 4.5))
        bars = ax.barh(top_qty_products.index, top_qty_products.values, color="#A28DFF", height=0.6)

        for bar in bars:
            xval = bar.get_width()
            ax.text(xval, bar.get_y() + bar.get_height()/2, f" {int(xval)} units",
                    va="center", ha="left", fontsize=8.5)

        ax.set_xlabel("Units Sold")
        ax.set_xlim(0, top_qty_products.max() * 1.18)
        ax.grid(axis="x", linestyle="--", alpha=0.25)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        st.pyplot(fig, use_container_width=True)

    st.divider()

    # Cross-tabulation Matrix: City vs. Category Revenue Breakdown
    st.subheader("City × Category Revenue Matrix")
    pivot_table = pd.pivot_table(
        filtered_df,
        values="Sales",
        index="City",
        columns="Category",
        aggfunc="sum",
        fill_value=0
    )
    st.dataframe(
        pivot_table.style.format("₹{:,.0f}").background_gradient(cmap="Blues"),
        use_container_width=True
    )

# === TAB 3: FILTERED DATA & EXPORT ===
with tab_data:
    st.subheader("Transaction Records")
    st.dataframe(
        filtered_df.sort_values(by="Date", ascending=False),
        use_container_width=True,
        hide_index=True
    )

    csv_export = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Filtered Data as CSV",
        data=csv_export,
        file_name="filtered_retail_sales.csv",
        mime="text/csv"
    )
