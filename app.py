import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt
import datetime

# FastAPI backend URL
API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Finance Tracker", layout="wide")
st.title("Personal Finance Tracker (MVP)")

# -----------------------
# Sidebar: Add Transaction
# -----------------------
with st.sidebar.expander("Add a Transaction", expanded=True):
    st.subheader("Add Transaction")
    amount = st.number_input("Amount", min_value=0.0, format="%.2f")
    tx_type = st.selectbox("Type", ["income", "expense"])
    category = st.text_input("Category (e.g. Food, Rent, Salary)")
    date = st.text_input("Date (Format: YYYY-MM-DD)", placeholder="2025-10-01")
    note = st.text_area("Note (optional)")
    submitted = st.button("Add Transaction")

    if submitted:
        payload = {
            "amount": amount,
            "type": tx_type,
            "category": category,
            "date": date,
            "note": note
        }
        try:
            response = requests.post(f"{API_URL}/transactions/", json=payload)
            if response.status_code == 200:
                st.success("Transaction added successfully!")
            else:
                st.error(f"Failed to add: {response.json()}")
        except Exception as e:
            st.error(f"Error: {e}")

# -----------------------
# Main Screen: View Transactions
# -----------------------
st.header("Transactions")

try:
    response = requests.get(f"{API_URL}/transactions/")
    if response.status_code == 200:
        transactions = response.json()
        if transactions:
            df = pd.DataFrame(transactions)
            df["date"] = pd.to_datetime(df["date"])

            # -----------------------
            # Period Filter
            # -----------------------
            st.subheader("Filter Transactions")
            period = st.selectbox("Select period", ["All", "Last Week", "Last Month", "Last Year"])
            today = datetime.date.today()

            today = datetime.date.today()

            if period == "Last Week":
                start_date = today - datetime.timedelta(days=7)
                end_date = today
            elif period == "Last Month":
                first_day_this_month = today.replace(day=1)
                last_month_end = first_day_this_month - datetime.timedelta(days=1)
                start_date = last_month_end.replace(day=1)
                end_date = last_month_end
            elif period == "Last Year":
                start_date = today.replace(year=today.year-1, month=1, day=1)
                end_date = today.replace(year=today.year-1, month=12, day=31)
            else:
                start_date = None
                end_date = None

            # Filter based on start_date and end_date
            if start_date and end_date:
                filtered_df = df[(df["date"] >= pd.to_datetime(start_date)) & (df["date"] <= pd.to_datetime(end_date))]
            elif start_date:
                filtered_df = df[df["date"] >= pd.to_datetime(start_date)]
            else:
                filtered_df = df.copy()

            st.dataframe(filtered_df)

            # -----------------------
            # Summary Table
            # -----------------------
            st.header("Summary")
            income = filtered_df[filtered_df["type"] == "income"]["amount"].sum()
            expenses = filtered_df[filtered_df["type"] == "expense"]["amount"].sum()
            balance = income - expenses

            summary_data = {
                "Metric": ["Total Income", "Total Expenses", "Balance"],
                "Amount ($)": [income, expenses, balance]
            }
            summary_df = pd.DataFrame(summary_data)
            st.table(summary_df)

            # -----------------------
            # Charts in Blocks
            # -----------------------
            col1, col2 = st.columns(2)

            # Income vs Expenses bar chart
            with col1:
                st.subheader("Income vs Expenses")
                fig, ax = plt.subplots(figsize=(4,3))
                ax.bar(["Income", "Expenses"], [income, expenses], color=["orange", "lightblue"])
                ax.set_ylabel("Amount ($)")
                st.pyplot(fig)

            # Proportion pie chart
            with col2:
                st.subheader("Proportion of Income & Expenses")
                fig2, ax2 = plt.subplots(figsize=(4,3))
                ax2.pie([income, expenses], labels=["Income", "Expenses"], autopct='%1.1f%%', colors=["orange", "lightblue"])
                st.pyplot(fig2)

        else:
            st.info("No transactions yet. Add your first one from the sidebar ⬆️")
    else:
        st.error("Failed to fetch transactions")
except Exception as e:
    st.error(f"Error: {e}")
