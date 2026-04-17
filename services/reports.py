from db.db import get_connection
import pandas as pd


def get_account_balance(account_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT SUM(debit - credit)
        FROM entry_lines
        WHERE account_id = ?
    """, (account_id,))

    result = cur.fetchone()[0]
    conn.close()
    return result or 0


def profit_and_loss(revenue_id, expense_id):
    revenue = -get_account_balance(revenue_id)   # Revenue має негативний баланс
    expense = get_account_balance(expense_id)
    return revenue - expense


def partner_ledger(partner_name):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT 
            e.date as Date,
            e.description as Description,
            l.debit as Debit,
            l.credit as Credit,
            CASE 
                WHEN l.debit > 0 THEN l.debit 
                ELSE l.credit 
            END as Amount,
            CASE 
                WHEN l.debit > 0 THEN 'Debit' 
                ELSE 'Credit' 
            END as Type
        FROM entry_lines l
        JOIN entries e ON l.entry_id = e.id
        JOIN partners p ON l.partner_id = p.id
        WHERE p.name = ?
        ORDER BY e.date, e.id
    """, (partner_name,))

    rows = cur.fetchall()
    conn.close()


    if rows:
        df = pd.DataFrame(rows, columns=["Date", "Description", "Debit", "Credit", "Amount", "Type"])
        return df
    return pd.DataFrame(columns=["Date", "Description", "Debit", "Credit", "Amount", "Type"])


def list_entries():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT 
            e.id as ID,
            e.date as Date,
            e.description as Description,
            COALESCE(p.name, '') as Partner,           -- замість None показуємо порожньо
            a.name as Account,
            l.debit as Debit,
            l.credit as Credit
        FROM entries e
        JOIN entry_lines l ON e.id = l.entry_id
        LEFT JOIN partners p ON l.partner_id = p.id
        LEFT JOIN accounts a ON l.account_id = a.id
        ORDER BY e.date DESC, e.id DESC, l.debit DESC   -- дебет зверху в кожній проводці
    """)

    rows = cur.fetchall()
    conn.close()

    if rows:
        df = pd.DataFrame(rows, columns=["ID", "Date", "Description", "Partner", "Account", "Debit", "Credit"])

        # Додаткове покращення: прибираємо "None" повністю і робимо порожні клітинки
        df = df.fillna('')
        df['Partner'] = df['Partner'].replace('None', '')
        df['Debit'] = df['Debit'].apply(lambda x: f"{x:,.2f}" if x != '' and x is not None else '')
        df['Credit'] = df['Credit'].apply(lambda x: f"{x:,.2f}" if x != '' and x is not None else '')

        return df
    else:
        return pd.DataFrame(columns=["ID", "Date", "Description", "Partner", "Account", "Debit", "Credit"])