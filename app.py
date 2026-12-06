import re
import sqlite3
from contextlib import closing
from decimal import Decimal

import streamlit as st

from hotel_quotes import DATABASE, calculate_quote, money

st.set_page_config(page_title="Hotel Quote Manager")
st.title("Hotel Quote Manager")
st.caption("Stays of 7 nights or more receive 10% off the room subtotal.")

with st.form("new_quote"):
    rate_text = st.text_input("Nightly rate ($)", value="89.95")
    nights = st.number_input("Number of nights", min_value=1, max_value=365)
    submitted = st.form_submit_button("Calculate and save quote")

with closing(sqlite3.connect(DATABASE)) as db:
    with db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS quotes (
                id INTEGER PRIMARY KEY,
                rate_cents INTEGER NOT NULL,
                nights INTEGER NOT NULL,
                discount_cents INTEGER NOT NULL,
                total_cents INTEGER NOT NULL
            )
            """
        )

    if submitted:
        rate_text = rate_text.strip()

        if not re.fullmatch(r"[0-9]{1,6}(\.[0-9]{1,2})?", rate_text):
            st.error("Enter a nightly rate like 89.95 or 120.")
        else:
            rate_cents = int(Decimal(rate_text) * 100)
            subtotal, discount, total = calculate_quote(rate_cents, nights)

            with db:
                cursor = db.execute(
                    """
                    INSERT INTO quotes
                        (rate_cents, nights, discount_cents, total_cents)
                    VALUES (?, ?, ?, ?)
                    """,
                    (rate_cents, nights, discount, total),
                )

            st.success(f"Saved quote #{cursor.lastrowid}")
            left, middle, right = st.columns(3)
            left.metric("Subtotal", money(subtotal))
            middle.metric("Discount", money(discount))
            right.metric("Total", money(total))

    quotes = db.execute(
        """
        SELECT id, rate_cents, nights, discount_cents, total_cents
        FROM quotes
        ORDER BY id DESC
        LIMIT 10
        """
    ).fetchall()

st.subheader("Recent quotes")

if quotes:
    st.table([
        {
            "Quote": quote_id,
            "Nightly rate": money(rate),
            "Nights": nights,
            "Discount": money(discount),
            "Total": money(total),
        }
        for quote_id, rate, nights, discount, total in quotes
    ])
else:
    st.info("Your saved quotes will appear here.")