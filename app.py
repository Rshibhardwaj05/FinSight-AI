from sklearn.linear_model import LinearRegression
from db import create_table, insert_expense, get_expenses
import numpy as np
import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Personal Finance Dashboard",
    page_icon="💰",
    layout="wide"
)

# ---------------- DATABASE ----------------

create_table()

records = get_expenses()

if len(records) == 0:
    df = pd.read_csv("data/expenses.csv")
else:
    df = pd.DataFrame(
        records,
        columns=[
            "ID",
            "Date",
            "Category",
            "Description",
            "Payment Method",
            "Amount"
        ]
    )

    df = df.drop(columns=["ID"])

df["Date"] = pd.to_datetime(df["Date"])

# ---------------- FILE UPLOAD ----------------

uploaded_file = st.sidebar.file_uploader(
    "Import CSV",
    type=["csv"]
)

if uploaded_file is not None:

    upload_df = pd.read_csv(uploaded_file)

    for _, row in upload_df.iterrows():

        insert_expense(
            row["Date"],
            row["Category"],
            row["Description"],
            row["Payment Method"],
            row["Amount"]
        )

    st.sidebar.success("CSV Imported Successfully!")

    




# ---------------- SIDEBAR ----------------
st.sidebar.title("💰 Finance Dashboard")
st.caption("📂 Upload your own expense CSV or use the sample dataset.")

st.sidebar.markdown("---")

# ---------------- DATE FILTER ----------------

start_date = st.sidebar.date_input(
    "Start Date",
    value=df["Date"].min()
)

end_date = st.sidebar.date_input(
    "End Date",
    value=df["Date"].max()
)

category = st.sidebar.multiselect(
    "Select Category",
    options=df["Category"].unique(),
    default=df["Category"].unique()
)

payment = st.sidebar.multiselect(
    "Payment Method",
    options=df["Payment Method"].unique(),
    default=df["Payment Method"].unique()
)

filtered_df = df[
    (df["Category"].isin(category)) &
    (df["Payment Method"].isin(payment)) &
    (df["Date"] >= pd.to_datetime(start_date)) &
    (df["Date"] <= pd.to_datetime(end_date))
]

if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

st.sidebar.markdown("---")
st.sidebar.header("➕ Add Expense")

expense_date = st.sidebar.date_input("Date")

expense_category = st.sidebar.selectbox(
    "Category",
    [
        "Food",
        "Transport",
        "Shopping",
        "Bills",
        "Entertainment",
        "Health"
    ]
)

expense_description = st.sidebar.text_input(
    "Description"
)

payment_method = st.sidebar.selectbox(
    "Payment Method",
    [
        "UPI",
        "Cash",
        "Debit Card",
        "Credit Card",
        "Bank Transfer"
    ]
)

amount = st.sidebar.number_input(
    "Amount",
    min_value=0.0,
    step=10.0
)

if st.sidebar.button("Save Expense"):
    insert_expense(
        str(expense_date),
        expense_category,
        expense_description,
        payment_method,
        amount
    )

    st.sidebar.success("Expense Saved!")


# ---------------- TITLE ----------------
st.title("💰 Personal Finance & Spending Dashboard")
st.markdown("Analyze your spending habits and financial trends.")

st.divider()

# ---------------- KPI ----------------
total = filtered_df["Amount"].sum()
avg = filtered_df["Amount"].mean()

highest = (
    filtered_df.groupby("Category")["Amount"]
    .sum()
    .idxmax()
)

transactions = len(filtered_df)

c1, c2, c3, c4 = st.columns(4)

c1.metric("💸 Total Expense", f"₹{total:,.0f}")
c2.metric("📊 Avg Expense", f"₹{avg:,.0f}")
c3.metric("🧾 Transactions", transactions)
c4.metric("🏆 Highest Category", highest)

st.divider()
st.divider()
st.header("🏥 Financial Health Score")

# ---------- Health Score Calculation ----------

score = 100

# 1. Overspending in one category
category_percent = (
    filtered_df.groupby("Category")["Amount"].sum() / filtered_df["Amount"].sum()
)

if category_percent.max() > 0.40:
    score -= 20

# 2. High average transaction
if filtered_df["Amount"].mean() > 2000:
    score -= 15

# 3. Too many shopping expenses
shopping_total = filtered_df[filtered_df["Category"] == "Shopping"]["Amount"].sum()

if shopping_total > filtered_df["Amount"].sum() * 0.30:
    score -= 15

score = max(score, 0)

# ---------- Score Display ----------

if score >= 85:
    status = "🟢 Excellent"
elif score >= 70:
    status = "🟡 Good"
elif score >= 50:
    status = "🟠 Average"
else:
    status = "🔴 Needs Improvement"

left, right = st.columns([1, 3])

with left:
    st.metric("Health Score", f"{score}/100")

with right:
    st.progress(score / 100)
    st.write(status)

# ---------------- CATEGORY CHARTS ----------------

category_df = (
    filtered_df.groupby("Category")["Amount"]
    .sum()
    .reset_index()
)

pie = px.pie(
    category_df,
    names="Category",
    values="Amount",
    hole=0.45,
    title="Category-wise Spending"
)

bar = px.bar(
    category_df,
    x="Category",
    y="Amount",
    color="Category",
    text_auto=True,
    title="Expense by Category"
)

left, right = st.columns(2)

left.plotly_chart(pie, use_container_width=True)
right.plotly_chart(bar, use_container_width=True)

# ---------------- MONTHLY TREND ----------------

monthly = (
    filtered_df.groupby(filtered_df["Date"].dt.to_period("M"))["Amount"]
    .sum()
    .reset_index()
)

monthly["Date"] = monthly["Date"].astype(str)

line = px.line(
    monthly,
    x="Date",
    y="Amount",
    markers=True,
    title="Monthly Spending Trend"
)

st.plotly_chart(line, use_container_width=True)

# ---------------- PAYMENT ANALYSIS ----------------

payment_df = (
    filtered_df.groupby("Payment Method")["Amount"]
    .sum()
    .reset_index()
)

payment_chart = px.bar(
    payment_df,
    x="Payment Method",
    y="Amount",
    color="Payment Method",
    text_auto=True,
    title="Payment Method Analysis"
)

st.plotly_chart(payment_chart, use_container_width=True)

st.divider()

st.header("📈 Expense Prediction")

monthly_prediction = (
    filtered_df
    .groupby(filtered_df["Date"].dt.to_period("M"))["Amount"]
    .sum()
    .reset_index()
)

monthly_prediction["Month"] = np.arange(len(monthly_prediction))

X = monthly_prediction[["Month"]]
y = monthly_prediction["Amount"]

model = LinearRegression()
model.fit(X, y)

next_month = np.array([[len(monthly_prediction)]])
prediction = model.predict(next_month)[0]

col1, col2 = st.columns([1, 2])

with col1:
    st.metric(
        "Predicted Next Month",
        f"₹{prediction:,.0f}"
    )

with col2:

    fig = px.line(
        monthly_prediction,
        x=monthly_prediction["Date"].astype(str),
        y="Amount",
        markers=True,
        title="Monthly Expense Trend & Prediction"
    )

    fig.add_scatter(
        x=["Next"],
        y=[prediction],
        mode="markers+text",
        text=["Prediction"],
        textposition="top center"
    )

    st.plotly_chart(fig, use_container_width=True)


st.divider()

st.header("🤖 AI Financial Insights")

category_total = (
    filtered_df.groupby("Category")["Amount"]
    .sum()
    .sort_values(ascending=False)
)

top_category = category_total.index[0]
top_amount = category_total.iloc[0]

percentage = (top_amount / total) * 100

saving = top_amount * 0.10

payment_used = (
    filtered_df.groupby("Payment Method")["Amount"]
    .sum()
    .idxmax()
)

left, right = st.columns(2)

with left:

    st.info(
        f"""
### 📊 Spending Analysis

• Highest Spending Category: **{top_category}**

• Share of Total Expense: **{percentage:.1f}%**

• Most Used Payment Method: **{payment_used}**
"""
    )

with right:

    st.warning(
        f"""
### 💡 Budget Recommendation

Your highest spending is on **{top_category}**.

Reducing this category by just **10%**

could save approximately

## ₹{saving:,.0f}

every month.
"""
    )

st.divider()

st.header("📋 Recent Transactions")

recent = (
    filtered_df.sort_values("Date", ascending=False)
    .head(10)
    .copy()
)

recent["Date"] = pd.to_datetime(recent["Date"]).dt.strftime("%d %b %Y")

st.dataframe(
    recent.style.format({
        "Amount": "₹{:,.2f}"
    }),
    use_container_width=True,
    hide_index=True
)

st.success("Dashboard Updated Successfully 🚀")



csv = df.to_csv(index=False)

st.download_button(
    label="📥 Export Expenses",
    data=csv,
    file_name="expenses.csv",
    mime="text/csv"
)