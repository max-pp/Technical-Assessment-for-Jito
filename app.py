import streamlit as st
import datetime

from db.db import init_db, get_connection
from services import posting, reports

# ====================== INIT ======================
init_db()

# --- ACCOUNTS SETUP ---
def ensure_accounts():
    conn = get_connection()
    cur = conn.cursor()

    accounts = [
        (1000, "Cash"),
        (1100, "Accounts Receivable"),
        (2000, "Accounts Payable"),
        (4000, "Revenue"),
        (5000, "Expense"),
    ]

    for code, name in accounts:
        cur.execute("SELECT id FROM accounts WHERE code = ?", (code,))
        if not cur.fetchone():
            cur.execute("INSERT INTO accounts (code, name) VALUES (?, ?)", (code, name))

    conn.commit()
    conn.close()


def get_account_id(code):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM accounts WHERE code = ?", (code,))
    result = cur.fetchone()
    conn.close()
    return result[0]


ensure_accounts()

cash = get_account_id(1000)
ar = get_account_id(1100)
ap = get_account_id(2000)
revenue = get_account_id(4000)
expense = get_account_id(5000)

# ====================== STREAMLIT CONFIG ======================
st.set_page_config(page_title="Minimal Accounting", layout="wide")

# ====================== SIDEBAR ======================
st.sidebar.title("Accounting App")

# Випадаючий список БЕЗ можливості писати (максимально чистий варіант)
menu_options = [
    "Record Sale",
    "Receive Payment",
    "Record Expense",
    "Pay Vendor",
    "View Entries",
    "P&L",
    "Partner Ledger"
]

menu = st.sidebar.selectbox(
    label="Menu",
    options=menu_options,
    index=0,                    # починається з першого пункту
    placeholder="Choose an action...",   # це буде видно, поки не виберуть
    key="main_menu"
)

# --- Partners ---
st.sidebar.subheader("Partners")

with st.sidebar.form(key="add_partner_form", clear_on_submit=True):
    new_partner_name = st.text_input(
        "Add new partner",
        placeholder="Enter name",
        key="new_partner_input"
    )
    if st.form_submit_button("Add Partner", type="primary"):
        if new_partner_name and new_partner_name.strip():
            try:
                posting.create_partner(new_partner_name.strip())
                st.sidebar.success(f"✅ {new_partner_name.strip()} added")
                st.rerun()
            except Exception as e:
                st.sidebar.error(f"Error: {e}")

partners = posting.get_all_partners()
unique_partners = sorted(set(partners)) if partners else []

if not unique_partners:
    st.sidebar.warning("No partners yet.")

# ====================== MAIN AREA ======================
st.title("Minimal Accounting App")

# ====================== ACTIONS ======================

if menu == "Record Sale":
    st.subheader("Record Sale")
    partner = st.selectbox("Customer", unique_partners, key="sale_partner")
    amount = st.number_input("Amount", min_value=0.01, step=0.01, format="%.2f")
    date = st.date_input("Date", datetime.date.today())

    if st.button("Post Sale", type="primary"):
        posting.record_sale(ar, revenue, partner, amount, str(date))
        st.success("Sale recorded successfully!")
        st.rerun()

elif menu == "Receive Payment":
    st.subheader("Receive Payment")
    partner = st.selectbox("Customer", unique_partners, key="receive_partner")
    amount = st.number_input("Amount", min_value=0.01, step=0.01, format="%.2f")
    date = st.date_input("Date", datetime.date.today())

    if st.button("Receive Payment", type="primary"):
        try:
            posting.receive_payment(cash, ar, partner, amount, str(date))
            st.success("Payment received successfully!")
            st.rerun()
        except Exception as e:
            st.error(str(e))

elif menu == "Record Expense":
    st.subheader("Record Expense")
    partner = st.selectbox("Vendor", unique_partners, key="expense_partner")
    amount = st.number_input("Amount", min_value=0.01, step=0.01, format="%.2f")
    date = st.date_input("Date", datetime.date.today())

    if st.button("Record Expense", type="primary"):
        posting.record_expense(expense, ap, partner, amount, str(date))
        st.success("Expense recorded successfully!")
        st.rerun()

elif menu == "Pay Vendor":
    st.subheader("Pay Vendor")
    partner = st.selectbox("Vendor", unique_partners, key="pay_partner")
    amount = st.number_input("Amount", min_value=0.01, step=0.01, format="%.2f")
    date = st.date_input("Date", datetime.date.today())

    if st.button("Pay Vendor", type="primary"):
        posting.pay_vendor(ap, cash, partner, amount, str(date))
        st.success("Payment to vendor recorded successfully!")
        st.rerun()

elif menu == "View Entries":
    st.subheader("All Journal Entries")
    entries_df = reports.list_entries()

    if not entries_df.empty:
        st.dataframe(
            entries_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Debit": st.column_config.NumberColumn("Debit", format="%.2f"),
                "Credit": st.column_config.NumberColumn("Credit", format="%.2f"),
            }
        )
    else:
        st.info("No journal entries yet.")

elif menu == "P&L":
    st.subheader("Profit & Loss")
    pnl = reports.profit_and_loss(revenue, expense)
    st.metric("Net Profit", f"{pnl:.2f} ₴")

elif menu == "Partner Ledger":
    st.subheader("Partner Ledger")
    if unique_partners:
        selected_partner = st.selectbox("Select Partner", unique_partners, key="ledger_partner")

        if st.button("Show Ledger", type="primary"):
            ledger_df = reports.partner_ledger(selected_partner)

            if not ledger_df.empty:
                st.dataframe(
                    ledger_df,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info(f"No entries for partner: {selected_partner}")
    else:
        st.info("No partners yet.")