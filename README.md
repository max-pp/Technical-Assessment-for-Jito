# Minimal Accounting App (Python + Streamlit + SQLite)

A minimal double-entry accounting system built with Python, Streamlit, and SQLite.

The goal of this project is to demonstrate clear accounting logic (not to build a full ERP system).

---

## 🚀 Features

- Record basic accounting events:
  - Sales (Accounts Receivable → Revenue)
  - Customer payments (Cash → Accounts Receivable)
  - Expenses (Expense → Accounts Payable)
  - Vendor payments (Accounts Payable → Cash)

- Double-entry validation (debits = credits)
- Partner ledger (customers & vendors)
- Profit & Loss report
- Persistent storage using SQLite (no ORM)
- Simple Streamlit UI

---

## 🧠 Accounting Model

### Chart of Accounts

| Code | Account |
|------|--------|
| 1000 | Cash |
| 1100 | Accounts Receivable |
| 2000 | Accounts Payable |
| 4000 | Revenue |
| 5000 | Expense |

---

## ⚖️ Core Logic

Each transaction is recorded as a **balanced journal entry**:

> Total Debits must equal Total Credits

Example (Sale):

- Debit: Accounts Receivable
- Credit: Revenue

Example (Customer Payment):

- Debit: Cash
- Credit: Accounts Receivable

---

## 🏗 Architecture

- domain/ → core business entities (Account, Entry, Partner)
- services/ → posting logic (business events)
- db/ → SQLite connection & schema
- app.py → Streamlit UI

---

## ▶️ Run Locally

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run application

```bash
streamlit run app.py
```

---

## 🐳 Run with Docker

### Build image

```bash
docker build -t accounting-app .
```

### Run container

```bash
docker run -p 8501:8501 \
  -v $(pwd)/data:/app/data \
  accounting-app
```

or (recommended):

```bash
docker compose up --build
```

---

## 📊 Reports

### Profit & Loss

Profit = Revenue − Expenses

### Partner Ledger

Shows all transactions per customer or vendor, including debits and credits.

---

## 🔁 Design Choice

This project uses a simplified double-entry accounting model to clearly demonstrate financial logic without external accounting libraries or heavy frameworks.

The focus is on clarity, not enterprise complexity.

---

## 🧩 Tech Stack

- Python 3.12
- Streamlit
- SQLite (file-based, no server required)
- Docker

---

## 📌 Notes

- No ORM is used (pure SQL for clarity)
- No external accounting libraries
- Designed as a minimal but consistent accounting slice
