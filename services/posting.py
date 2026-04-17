from db.db import get_connection


def validate_input(partner_name: str, amount: float):
    if not partner_name or not partner_name.strip():
        raise ValueError("Partner name cannot be empty")
    if amount <= 0:
        raise ValueError("Amount must be greater than 0")


def create_partner(name: str):
    """Create a new partner (used only if not exists)"""
    name = name.strip()
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("INSERT INTO partners (name) VALUES (?)", (name,))
    conn.commit()

    partner_id = cur.lastrowid
    conn.close()
    return partner_id


def get_or_create_partner(name: str):
    """Return partner_id, create if not exists"""
    name = name.strip()
    if not name:
        raise ValueError("Partner name cannot be empty")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id FROM partners WHERE LOWER(name) = LOWER(?)", (name,))
    row = cur.fetchone()

    if row:
        conn.close()
        return row[0]

    # Create new partner
    partner_id = create_partner(name)
    return partner_id


def create_entry(description: str, date: str):
    """Create journal entry header"""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO entries (description, date) VALUES (?, ?)",
        (description, date)
    )
    conn.commit()

    entry_id = cur.lastrowid
    conn.close()
    return entry_id


def add_line(entry_id: int, account_id: int, debit: float = 0, credit: float = 0, partner_id: int = None):
    """Add one line to the journal entry"""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO entry_lines (entry_id, account_id, debit, credit, partner_id)
        VALUES (?, ?, ?, ?, ?)
    """, (entry_id, account_id, debit, credit, partner_id))

    conn.commit()
    conn.close()


def check_balanced(entry_id: int) -> bool:
    """Check if debit = credit for the entry"""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT SUM(debit), SUM(credit)
        FROM entry_lines
        WHERE entry_id = ?
    """, (entry_id,))

    debit_sum, credit_sum = cur.fetchone() or (0, 0)
    conn.close()

    return round(debit_sum or 0, 2) == round(credit_sum or 0, 2)


# ====================== BUSINESS EVENTS ======================

def record_sale(ar_id: int, revenue_id: int, partner_name: str, amount: float, date: str):
    validate_input(partner_name, amount)

    partner_id = get_or_create_partner(partner_name)
    entry_id = create_entry(f"Sale to {partner_name}", date)

    # Debit Accounts Receivable, Credit Revenue
    add_line(entry_id, ar_id, debit=amount, credit=0, partner_id=partner_id)
    add_line(entry_id, revenue_id, debit=0, credit=amount)

    if not check_balanced(entry_id):
        raise Exception("Unbalanced entry: Sale")


def receive_payment(cash_id: int, ar_id: int, partner_name: str, amount: float, date: str):
    validate_input(partner_name, amount)

    partner_id = get_or_create_partner(partner_name)
    entry_id = create_entry(f"Payment from {partner_name}", date)

    # Debit Cash, Credit Accounts Receivable
    add_line(entry_id, cash_id, debit=amount, credit=0)
    add_line(entry_id, ar_id, debit=0, credit=amount, partner_id=partner_id)

    if not check_balanced(entry_id):
        raise Exception("Unbalanced entry: Payment")


def record_expense(expense_id: int, ap_id: int, partner_name: str, amount: float, date: str):
    validate_input(partner_name, amount)

    partner_id = get_or_create_partner(partner_name)
    entry_id = create_entry(f"Expense to {partner_name}", date)

    # Debit Expense, Credit Accounts Payable
    add_line(entry_id, expense_id, debit=amount, credit=0)
    add_line(entry_id, ap_id, debit=0, credit=amount, partner_id=partner_id)

    if not check_balanced(entry_id):
        raise Exception("Unbalanced entry: Expense")


def pay_vendor(ap_id: int, cash_id: int, partner_name: str, amount: float, date: str):
    validate_input(partner_name, amount)

    partner_id = get_or_create_partner(partner_name)
    entry_id = create_entry(f"Payment to {partner_name}", date)

    # Debit Accounts Payable, Credit Cash
    add_line(entry_id, ap_id, debit=amount, credit=0, partner_id=partner_id)
    add_line(entry_id, cash_id, debit=0, credit=amount)

    if not check_balanced(entry_id):
        raise Exception("Unbalanced entry: Vendor Payment")


def get_all_partners():
    """Return list of all partner names"""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT name FROM partners ORDER BY name")
    rows = cur.fetchall()
    conn.close()

    return [r[0] for r in rows]