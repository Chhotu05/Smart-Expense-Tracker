
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import date
from database import create_table, add_transaction, get_transactions, delete_transaction, update_transaction, set_budget, get_budget
from prediction import predict_expense

# Page configuration
st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# Professional styling
st.markdown("""
<style>
.stApp {
    background: #f5f7fb;
}

[data-testid="stSidebar"] {
    background: #101d35;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

[data-testid="stMetric"] {
    background: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

h1 {
    color: #172554;
    font-weight: 800;
}

.stButton > button {
    background: #2563eb;
    color: white;
    border-radius: 8px;
}

</style>
""", unsafe_allow_html=True)

# Create database
create_table()

# Sidebar navigation
st.sidebar.title("💰 Finance Manager")
st.sidebar.caption("PERSONAL FINANCE")

page = st.sidebar.radio(
    "NAVIGATION",
   ["Dashboard", "Transactions", "Analytics", "Monthly Report", "Budget Management", "AI Prediction", "Spending Insights"]
)

st.sidebar.divider()
st.sidebar.caption("Smart Expense Tracker")
st.sidebar.write("Manage your money smarter.")

# Load transactions
df = get_transactions()

# Calculate financial summary
income = df[df["type"] == "Income"]["amount"].sum() if not df.empty else 0
expenses = df[df["type"] == "Expense"]["amount"].sum() if not df.empty else 0
balance = income - expenses


# Monthly financial summary
current_month = date.today().strftime("%Y-%m")

if not df.empty:
    df["date"] = pd.to_datetime(df["date"])
    monthly_data = df[
        df["date"].dt.strftime("%Y-%m") == current_month
    ]

    monthly_income = monthly_data[
        monthly_data["type"] == "Income"
    ]["amount"].sum()

    monthly_expenses = monthly_data[
        monthly_data["type"] == "Expense"
    ]["amount"].sum()
else:
    monthly_income = 0
    monthly_expenses = 0

monthly_savings = monthly_income - monthly_expenses

if monthly_income > 0:
    savings_rate = (monthly_savings / monthly_income) * 100
else:
    savings_rate = 0

# ================= DASHBOARD =================

if page == "Dashboard":

    st.title("Welcome to Your Dashboard 👋")
    st.write("Here's an overview of your financial activity.")

    col1, col2, col3 = st.columns(3)

    col1.metric("💵 Total Income", f"₹{income:,.2f}")
    col2.metric("💸 Total Expenses", f"₹{expenses:,.2f}")
    col3.metric("💰 Available Balance", f"₹{balance:,.2f}")


    st.divider()
    st.subheader("📅 Monthly Financial Summary")

    m1, m2, m3, m4 = st.columns(4)

    m1.metric("Monthly Income", f"₹{monthly_income:,.2f}")
    m2.metric("Monthly Expenses", f"₹{monthly_expenses:,.2f}")
    m3.metric("Monthly Savings", f"₹{monthly_savings:,.2f}")
    m4.metric("Savings Rate", f"{savings_rate:.1f}%")

    st.divider()

    st.subheader("➕ Add New Transaction")

    with st.form("transaction_form"):

        transaction_type = st.selectbox(
            "Transaction Type",
            ["Expense", "Income"]
        )

        category = st.selectbox(
            "Category",
            [
                "Food", "Travel", "Shopping", "Bills",
                "Education", "Health", "Salary",
                "Business", "Other"
            ]
        )

        amount = st.number_input(
            "Amount (₹)",
            min_value=1.0,
            step=100.0
        )

        transaction_date = st.date_input(
            "Date",
            value=date.today()
        )

        description = st.text_input("Description")

        submitted = st.form_submit_button("Save Transaction")

        if submitted:

            add_transaction(
                transaction_date.isoformat(),
                transaction_type,
                category,
                amount,
                description
            )

            st.success("Transaction saved successfully!")
            st.rerun()

# ================= TRANSACTIONS =================


# ================= TRANSACTIONS =================

elif page == "Transactions":

    st.title("📋 Transaction History")
    st.write("View and filter your income and expenses.")

    if not df.empty:

        df["date"] = pd.to_datetime(df["date"])

        selected_month = st.selectbox(
            "Select Month",
            ["All Months"] + sorted(
                df["date"].dt.strftime("%Y-%m").unique().tolist(),
                reverse=True
            )
        )

        filtered_df = df.copy()

        if selected_month != "All Months":
            filtered_df = filtered_df[
                filtered_df["date"].dt.strftime("%Y-%m") == selected_month
            ]

            st.subheader("Search & Advanced Filters")

        search_text = st.text_input(
            "Search by description or category"
        )

        transaction_type = st.selectbox(
            "Filter by Type",
            ["All", "Income", "Expense"]
        )

        if transaction_type != "All":
            filtered_df = filtered_df[
                filtered_df["type"] == transaction_type
            ]

        if search_text:
            filtered_df = filtered_df[
                filtered_df["description"].fillna("").str.contains(
                    search_text, case=False
                ) |
                filtered_df["category"].str.contains(
                    search_text, case=False
                )
            ]
        
        st.dataframe(

    
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

        st.write(f"Total transactions: {len(filtered_df)}")

        export_df = filtered_df.copy()
        export_df["date"] = pd.to_datetime(export_df["date"]).dt.strftime("%d-%m-%Y")
        csv_data = export_df.to_csv(index=False)

        st.download_button(
            label="📥 Download Transactions as CSV",
            data=csv_data,
            file_name="my_transactions.csv",
            mime="text/csv"
        )

       
        st.subheader("🗑️ Delete a Transaction")

        transaction_options = filtered_df.to_dict("records")

        selected_transaction = st.selectbox(
            "Select the transaction you want to delete",
            transaction_options,
            format_func=lambda t: (
                f"ID {t['id']} | {t['date']} | "
                f"{t['type']} | {t['category']} | "
                f"₹{t['amount']:.2f} | {t['description']}"
            )
        )

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this transaction"
        )

        if st.button("Delete Selected Transaction"):
            if confirm_delete:
                delete_transaction(int(selected_transaction["id"]))
                st.success("Selected transaction deleted!")
                st.rerun()
            else:
                st.warning("Please confirm before deleting.")

            st.subheader("✏️ Edit a Transaction")

        edit_options = filtered_df.to_dict("records")

        if edit_options:
            selected_edit = st.selectbox(
                "Select transaction to edit",
                edit_options,
                format_func=lambda t: (
                    f"ID {t['id']} | {t['date']} | "
                    f"{t['type']} | {t['category']} | ₹{t['amount']}"
                ),
                key="edit_transaction"
            )

            with st.form("edit_transaction_form"):
                new_date = st.date_input(
                    "Date",
                    value=pd.to_datetime(selected_edit["date"]).date()
                )

                new_type = st.selectbox(
                    "Type",
                    ["Expense", "Income"],
                    index=["Expense", "Income"].index(selected_edit["type"])
                )

                new_category = st.text_input(
                    "Category",
                    value=selected_edit["category"]
                )

                new_amount = st.number_input(
                    "Amount",
                    min_value=0.01,
                    value=float(selected_edit["amount"])
                )

                new_description = st.text_input(
                    "Description",
                    value=selected_edit["description"] or ""
                )

                save_changes = st.form_submit_button("Save Changes")

                if save_changes:
                    update_transaction(
                        int(selected_edit["id"]),
                        new_date.strftime("%Y-%m-%d"),
                        new_type,
                        new_category,
                        new_amount,
                        new_description
                    )

                    st.success("Transaction updated successfully!")
                    st.rerun()

        transaction_id = st.selectbox(
            "Select Transaction ID",
            filtered_df["id"].tolist()
        )

        if st.button("🗑️ Delete Selected Transaction"):
            delete_transaction(transaction_id)
            st.success("Transaction deleted successfully!")
            st.rerun()


    else:
        st.info("No transactions available yet.")


# ================= ANALYTICS =================

elif page == "Analytics":

    st.title("📊 Financial Analytics")
    st.write("Understand where your money goes.")

    if not df.empty:

        expense_data = df[df["type"] == "Expense"]

        if not expense_data.empty:

            category_data = expense_data.groupby(
                "category"
            )["amount"].sum()

            col1, col2 = st.columns(2)

            with col1:

                st.subheader("Expense Distribution")

                fig, ax = plt.subplots()

                category_data.plot(
                    kind="pie",
                    autopct="%1.1f%%",
                    ax=ax,
                    ylabel=""
                )

                ax.set_title("Spending by Category")

                st.pyplot(fig)

                plt.close(fig)

            with col2:

                st.subheader("Category Comparison")

                fig, ax = plt.subplots()

                category_data.plot(
                    kind="bar",
                    ax=ax
                )

                ax.set_ylabel("Amount (₹)")
                ax.set_xlabel("Category")
                ax.set_title("Expenses by Category")

                plt.xticks(rotation=30)

                st.pyplot(fig)

                plt.close(fig)

        else:
            st.info("No expense records available for analytics.")

    else:
        st.info("Add transactions to view financial analytics.")

# ================= AI PREDICTION =================

elif page == "Monthly Report":
    st.title("📊 Monthly Expense Report")

    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])

        selected_month = st.selectbox(
            "Select Month",
            sorted(df["date"].dt.strftime("%Y-%m").unique(), reverse=True)
        )

        monthly_df = df[
            df["date"].dt.strftime("%Y-%m") == selected_month
        ]

        income = monthly_df[
            monthly_df["type"] == "Income"
        ]["amount"].sum()

        expenses = monthly_df[
            monthly_df["type"] == "Expense"
        ]["amount"].sum()

        savings = income - expenses

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Income", f"₹{income:,.2f}")
        col2.metric("Total Expenses", f"₹{expenses:,.2f}")
        col3.metric("Total Savings", f"₹{savings:,.2f}")

        st.subheader("Category-wise Expenses")

        category_expenses = monthly_df[
            monthly_df["type"] == "Expense"
        ].groupby("category")["amount"].sum()

        if not category_expenses.empty:
            st.bar_chart(category_expenses)
        else:
            st.info("No expenses found for this month.")

    else:
        st.info("No transactions available.")

    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    import io

    st.subheader("Download Monthly Report")

    if st.button("Generate PDF Report"):
        pdf_buffer = io.BytesIO()

        pdf = canvas.Canvas(pdf_buffer, pagesize=letter)

        pdf.drawString(50, 750, "Smart Expense Tracker - Monthly Report")
        pdf.drawString(50, 710, f"Month: {selected_month}")
        pdf.drawString(50, 680, f"Total Income: Rs. {monthly_income:,.2f}")
        pdf.drawString(50, 650, f"Total Expenses: Rs. {monthly_expenses:,.2f}")
        pdf.drawString(50, 620, f"Total Savings: Rs. {monthly_savings:,.2f}")

        pdf.drawString(50, 570, "Category-wise Expenses:")

        y_position = 540

        for category, amount in category_expenses.items():
            pdf.drawString(
                70,
                y_position,
                f"{category}: Rs. {amount:,.2f}"
            )
            y_position -= 25

        pdf.save()

        pdf_buffer.seek(0)

        st.download_button(
            label="Download PDF",
            data=pdf_buffer,
            file_name="monthly_financial_report.pdf",
            mime="application/pdf"
        )

elif page == "Budget Management":
    st.title("💰 Budget Management")

    current_month = date.today().strftime("%Y-%m")

    st.subheader("Set Your Monthly Budget")

    existing_budget = get_budget(current_month)

    default_budget = float(existing_budget) if existing_budget else 10000.0

    with st.form("budget_form"):
        monthly_budget = st.number_input(
            "Enter Monthly Budget (₹)",
            min_value=1.0,
            value=default_budget
        )

        save_budget = st.form_submit_button("Save Budget")

        if save_budget:
            set_budget(current_month, monthly_budget)
            st.success("Monthly budget saved successfully!")
            st.rerun()

    st.divider()

    st.subheader("Your Budget Summary")

    budget = get_budget(current_month)

    if budget is not None:
        monthly_expenses = df[
            (df["type"] == "Expense") &
            (df["date"].astype(str).str.startswith(current_month))
        ]["amount"].sum()

        remaining_budget = budget - monthly_expenses

        col1, col2, col3 = st.columns(3)

        col1.metric("Monthly Budget", f"₹{budget:,.2f}")
        col2.metric("Total Expenses", f"₹{monthly_expenses:,.2f}")
        col3.metric("Remaining Budget", f"₹{remaining_budget:,.2f}")

        budget_used = monthly_expenses / budget

        st.progress(min(budget_used, 1.0))

        if budget_used >= 1:
            st.error("Budget exceeded! You have spent more than your monthly budget.")
        elif budget_used >= 0.8:
            st.warning("Warning! You have used 80% or more of your monthly budget.")
        elif budget_used >= 0.5:
            st.info("You have used 50% or more of your monthly budget.")
        else:
            st.success("Your spending is within a healthy range.")

    else:
        st.info("Please set your monthly budget first.")

elif page == "AI Prediction":

    st.title("🤖 AI Expense Prediction")

    st.write(
        "Estimate your next day's expense using Machine Learning."
    )

    prediction = predict_expense(df)

    if prediction is not None:

        st.metric(
            "Estimated Next-Day Expense",
            f"₹{prediction:,.2f}"
        )

        st.caption(
            "This is an educational estimate based on your recorded "
            "expenses, not a guaranteed prediction."
        )

    else:

        st.info(
            "Add at least two expense transactions on different dates "
            "to generate a prediction."
        )

elif page == "Spending Insights":
    st.title("💡 Smart Spending Insights")

    expense_df = df[df["type"] == "Expense"]

    if expense_df.empty:
        st.info("No expense records available. Add some expenses first.")

    else:
        category_spending = (
            expense_df.groupby("category")["amount"]
            .sum()
            .sort_values(ascending=False)
        )

        st.subheader("Your Spending by Category")

        st.bar_chart(category_spending)

        highest_category = category_spending.idxmax()
        highest_amount = category_spending.max()

        st.subheader("Spending Analysis")

        st.metric(
            "Highest Spending Category",
            highest_category
        )

        st.metric(
            "Amount Spent",
            f"₹{highest_amount:,.2f}"
        )

        st.info(
            f"You spend the most money on {highest_category}. "
            "Review this category to find opportunities to save money."
        )

        st.subheader("💡 Expense Saving Recommendations")

        if highest_amount > 5000:
            st.warning(
                f"Your spending on {highest_category} is quite high. "
                "Try reducing this expense next month."
            )
        elif highest_amount > 2000:
            st.info(
                f"Review your {highest_category} expenses "
                "and look for small savings."
            )
        else:
            st.success(
                "Your spending is under control. Keep maintaining good habits!"
            )
