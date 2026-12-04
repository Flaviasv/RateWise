import sqlite3

DB_FILE = "ratewise.db"


def create_tables():
    """Create the Quote and Settings tables if they do not exist yet."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Quote (
            quote_id INTEGER PRIMARY KEY AUTOINCREMENT,
            setting_id INTEGER,
            class_type TEXT,
            num_people INTEGER,
            weeks INTEGER,
            classes_per_week INTEGER,
            hours_per_class REAL,
            rent REAL,
            commute REAL,
            hourly_rate REAL,
            discount REAL,
            total_price REAL,
            price_per_person REAL,
            amount_after_costs REAL,
            FOREIGN KEY (setting_id) REFERENCES Settings (setting_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Settings (
            setting_id INTEGER PRIMARY KEY AUTOINCREMENT,
            default_hourly_rate REAL,
            default_rent REAL,
            default_commute REAL
        )
    """)

    conn.commit()
    conn.close()


def save_quote(class_type, num_people, weeks, classes_per_week, hours_per_class, rent, commute, hourly_rate, discount, total_price, price_per_person, amount_after_costs):
    """Save a quote to the Quote table."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT setting_id FROM Settings ORDER BY setting_id LIMIT 1")
    sid = cursor.fetchone()
    setting_id = sid[0] if sid else None

    cursor.execute("""
        INSERT INTO Quote (
            setting_id, class_type, num_people, weeks, classes_per_week, hours_per_class,
            rent, commute, hourly_rate, discount,
            total_price, price_per_person, amount_after_costs
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (setting_id, class_type, num_people, weeks, classes_per_week, hours_per_class,
          rent, commute, hourly_rate, discount,
          total_price, price_per_person, amount_after_costs))

    conn.commit()
    conn.close()


def load_quotes():
    """Return all saved quotes, most recent first."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT class_type, num_people, weeks, classes_per_week, hours_per_class,
               rent, commute, hourly_rate, discount, total_price, price_per_person, amount_after_costs
        FROM Quote
        ORDER BY quote_id DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows


def load_settings():
    """Return the default settings, seeding a row if none exist yet."""
    create_tables()
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT default_hourly_rate, default_rent, default_commute
        FROM Settings
        ORDER BY setting_id
        LIMIT 1
    """)
    row = cursor.fetchone()
    if row is None:
        cursor.execute("""
            INSERT INTO Settings (default_hourly_rate, default_rent, default_commute)
            VALUES (?, ?, ?)
        """, (0, 0, 0))
        conn.commit()
        row = (0, 0, 0)
    conn.close()
    return row


if __name__ == "__main__":
    create_tables()
    print("Tables created.")