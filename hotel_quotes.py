import re
import sqlite3
from contextlib import closing
from pathlib import Path

DATABASE = Path(__file__).with_name("hotel_quotes.db")


def calculate_quote(rate_cents, nights):
    subtotal = rate_cents * nights
    # Adding 5 before dividing by 10 rounds a half-cent up.
    discount = (subtotal + 5) // 10 if nights >= 7 else 0
    return subtotal, discount, subtotal - discount


def read_rate_cents():
    while True:
        rate = input("Nightly rate in dollars: ").strip()

        if re.fullmatch(r"[0-9]{1,6}(\.[0-9]{1,2})?", rate):
            dollars, _, cents = rate.partition(".")
            return int(dollars) * 100 + int(cents.ljust(2, "0"))

        print("Enter a rate like 89.95 or 120.")


def read_nights():
    while True:
        try:
            nights = int(input("Number of nights: "))
        except ValueError:
            nights = 0

        if 1 <= nights <= 365:
            return nights

        print("Enter a whole number from 1 to 365.")


def money(cents):
    dollars, remainder = divmod(cents, 100)
    return f"${dollars:,}.{remainder:02d}"


def create_quote(db):
    rate = read_rate_cents()
    nights = read_nights()
    subtotal, discount, total = calculate_quote(rate, nights)

    with db:
        cursor = db.execute(
            """
            INSERT INTO quotes
                (rate_cents, nights, discount_cents, total_cents)
            VALUES (?, ?, ?, ?)
            """,
            (rate, nights, discount, total),
        )

    print(f"\nSaved quote #{cursor.lastrowid}")
    print(f"Subtotal: {money(subtotal)}")
    print(f"Discount: {money(discount)}")
    print(f"Total:    {money(total)}")


def list_quotes(db):
    quotes = db.execute(
        """
        SELECT id, rate_cents, nights, total_cents
        FROM quotes
        ORDER BY id DESC
        LIMIT 10
        """
    ).fetchall()

    if not quotes:
        print("No saved quotes yet.")
        return

    for quote_id, rate, nights, total in quotes:
        print(f"#{quote_id} | {nights} night(s) at {money(rate)} | {money(total)}")


def main():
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

        while True:
            print("\n1. Create quote  2. Show recent quotes  3. Exit")
            choice = input("Choose an option: ").strip()

            if choice == "1":
                create_quote(db)
            elif choice == "2":
                list_quotes(db)
            elif choice == "3":
                break
            else:
                print("Choose 1, 2, or 3.")


if __name__ == "__main__":
    main()