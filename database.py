import sqlite3
from pathlib import Path
from datetime import datetime

DB_NAME = Path(__file__).with_name("library.db")

class Database:
    def __init__(self, db_name=DB_NAME):
        self.db_name = str(db_name)
        self.connection = sqlite3.connect(self.db_name)
        self.connection.row_factory = sqlite3.Row
        self.create_tables()

    def create_tables(self):
        with self.connection:
            self.connection.execute("""
                CREATE TABLE IF NOT EXISTS admin (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    first_name TEXT NOT NULL DEFAULT '',
                    last_name TEXT NOT NULL DEFAULT '',
                    username TEXT NOT NULL UNIQUE,
                    password TEXT NOT NULL
                )""")
            self.connection.execute("""
                CREATE TABLE IF NOT EXISTS customers (
                    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    phone_num TEXT NOT NULL,
                    email TEXT DEFAULT '',
                    guest_count INTEGER NOT NULL DEFAULT 1,
                    notes TEXT DEFAULT ''
                )""")
            self.connection.execute("""
                CREATE TABLE IF NOT EXISTS tables_chairs (
                    table_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    table_number TEXT NOT NULL UNIQUE,
                    capacity INTEGER NOT NULL,
                    status TEXT NOT NULL DEFAULT 'Available',
                    is_vip INTEGER NOT NULL DEFAULT 0,
                    occupant_name TEXT NOT NULL DEFAULT ''
                )""")
            self.connection.execute("""
                CREATE TABLE IF NOT EXISTS reservations (
                    reservation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id INTEGER NOT NULL,
                    table_id INTEGER NOT NULL,
                    guest_count INTEGER NOT NULL,
                    date TEXT NOT NULL,
                    time TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'Reserved',
                    notes TEXT DEFAULT '',
                    FOREIGN KEY(customer_id) REFERENCES customers(customer_id),
                    FOREIGN KEY(table_id) REFERENCES tables_chairs(table_id)
                )""")
        # Safe schema migration for databases created by earlier project versions.
        table_columns = {row['name'] for row in self.connection.execute("PRAGMA table_info(tables_chairs)")}
        if 'occupant_name' not in table_columns:
            self.connection.execute("ALTER TABLE tables_chairs ADD COLUMN occupant_name TEXT NOT NULL DEFAULT ''")
        self.connection.execute("PRAGMA foreign_keys = ON")
        self.connection.commit()

    def register_admin(self, first_name, last_name, username, password):
        try:
            with self.connection:
                self.connection.execute(
                    "INSERT INTO admin(first_name,last_name,username,password) VALUES(?,?,?,?)",
                    (first_name, last_name, username, password))
            return True, "Admin account created."
        except sqlite3.IntegrityError:
            return False, "An admin account already exists or the username is taken."

    def has_admin(self):
        return self.connection.execute("SELECT COUNT(*) FROM admin").fetchone()[0] > 0

    def delete_admin(self, admin_id):
        with self.connection:
            cursor = self.connection.execute(
                "DELETE FROM admin WHERE id=?", (admin_id,))
        return cursor.rowcount > 0

    def authenticate(self, username, password):
        return self.connection.execute(
            "SELECT * FROM admin WHERE username=? AND password=?", (username, password)
        ).fetchone()

    def list_customers(self, search=""):
        term = f"%{search.strip()}%"
        return self.connection.execute("""
            SELECT * FROM customers
            WHERE first_name LIKE ? OR last_name LIKE ? OR phone_num LIKE ? OR email LIKE ?
            ORDER BY customer_id DESC
        """, (term, term, term, term)).fetchall()

    def add_customer(self, first, last, phone, email, guests, notes):
        with self.connection:
            cur = self.connection.execute("""
                INSERT INTO customers(first_name,last_name,phone_num,email,guest_count,notes)
                VALUES(?,?,?,?,?,?)""", (first, last, phone, email, guests, notes))
        return cur.lastrowid

    def update_customer(self, cid, first, last, phone, email, guests, notes):
        with self.connection:
            self.connection.execute("""
                UPDATE customers SET first_name=?,last_name=?,phone_num=?,email=?,
                guest_count=?,notes=? WHERE customer_id=?""",
                (first, last, phone, email, guests, notes, cid))

    def delete_customer(self, cid):
        with self.connection:
            self.connection.execute("DELETE FROM reservations WHERE customer_id=?", (cid,))
            self.connection.execute("DELETE FROM customers WHERE customer_id=?", (cid,))

    def list_tables(self):
        return self.connection.execute(
            "SELECT * FROM tables_chairs ORDER BY table_number").fetchall()

    def add_table(self, number, capacity, is_vip):
        with self.connection:
            self.connection.execute(
                "INSERT INTO tables_chairs(table_number,capacity,status,is_vip) VALUES(?,?,?,?)",
                (number, capacity, "Available", int(is_vip)))

    def update_table(self, table_id, number, capacity, status, is_vip, occupant_name=""):
        occupant_name = occupant_name.strip() if status in ("Reserved", "Occupied") else ""
        with self.connection:
            self.connection.execute("""
                UPDATE tables_chairs SET table_number=?,capacity=?,status=?,is_vip=?,occupant_name=?
                WHERE table_id=?""", (number, capacity, status, int(is_vip), occupant_name, table_id))
            # If this table has an active booking, the booking owns its status.
            active = self.connection.execute(
                "SELECT 1 FROM reservations WHERE table_id=? AND status IN ('Reserved','Seated') LIMIT 1",
                (table_id,)
            ).fetchone()
            if active:
                self._sync_table_status(table_id)

    def delete_table(self, table_id):
        with self.connection:
            self.connection.execute("DELETE FROM reservations WHERE table_id=?", (table_id,))
            self.connection.execute("DELETE FROM tables_chairs WHERE table_id=?", (table_id,))

    def set_table_status(self, table_id, status, occupant_name=""):
        occupant_name = occupant_name.strip() if status in ("Reserved", "Occupied") else ""
        with self.connection:
            self.connection.execute("UPDATE tables_chairs SET status=?,occupant_name=? WHERE table_id=?",
                                    (status, occupant_name, table_id))
            active = self.connection.execute(
                "SELECT 1 FROM reservations WHERE table_id=? AND status IN ('Reserved','Seated') LIMIT 1",
                (table_id,)
            ).fetchone()
            if active:
                self._sync_table_status(table_id)

    def available_tables(self, date, time, exclude_reservation_id=None):
        """Return tables without another active booking at the requested date/time."""
        sql = """
            SELECT t.* FROM tables_chairs t
            WHERE t.capacity >= 1
              AND NOT EXISTS (
                SELECT 1 FROM reservations r
                WHERE r.table_id=t.table_id AND r.date=? AND r.time=?
                  AND r.status IN ('Reserved','Seated')
                  AND (? IS NULL OR r.reservation_id<>?)
              )
            ORDER BY t.table_number
        """
        return self.connection.execute(
            sql, (date, time, exclude_reservation_id, exclude_reservation_id)
        ).fetchall()

    def create_reservation(self, customer_id, table_id, guests, date, time, notes=""):
        # Prevent overlapping active bookings for the same table and date/time.
        conflict = self.connection.execute("""
            SELECT 1 FROM reservations
            WHERE table_id=? AND date=? AND time=? AND status='Reserved'
        """, (table_id, date, time)).fetchone()
        if conflict:
            raise ValueError("That table already has a reservation at this date and time.")
        table = self.connection.execute(
            "SELECT capacity FROM tables_chairs WHERE table_id=?", (table_id,)).fetchone()
        if not table or guests > table["capacity"]:
            raise ValueError("Guest count exceeds the table capacity.")
        with self.connection:
            cur = self.connection.execute("""
                INSERT INTO reservations(customer_id,table_id,guest_count,date,time,status,notes)
                VALUES(?,?,?,?,?,'Reserved',?)""",
                (customer_id, table_id, guests, date, time, notes))
            # Keep Tables & Seating in sync with the reservation that was just saved.
            self._sync_table_status(table_id)
        return cur.lastrowid

    def list_reservations(self, search=""):
        term = f"%{search.strip()}%"
        return self.connection.execute("""
            SELECT r.*, c.first_name || ' ' || c.last_name AS customer_name,
                   c.phone_num, t.table_number
            FROM reservations r
            JOIN customers c ON c.customer_id=r.customer_id
            JOIN tables_chairs t ON t.table_id=r.table_id
            WHERE customer_name LIKE ? OR r.date LIKE ? OR r.status LIKE ?
            ORDER BY
              CASE WHEN (r.date > date('now','localtime') OR
                    (r.date = date('now','localtime') AND r.time >= time('now','localtime'))) THEN 0 ELSE 1 END,
              CASE WHEN (r.date > date('now','localtime') OR
                    (r.date = date('now','localtime') AND r.time >= time('now','localtime')))
                   THEN r.date END ASC,
              CASE WHEN (r.date > date('now','localtime') OR
                    (r.date = date('now','localtime') AND r.time >= time('now','localtime')))
                   THEN r.time END ASC,
              CASE WHEN NOT (r.date > date('now','localtime') OR
                    (r.date = date('now','localtime') AND r.time >= time('now','localtime')))
                   THEN r.date END DESC,
              CASE WHEN NOT (r.date > date('now','localtime') OR
                    (r.date = date('now','localtime') AND r.time >= time('now','localtime')))
                   THEN r.time END DESC
        """, (term, term, term)).fetchall()

    def _sync_table_status(self, table_id):
        active = self.connection.execute("""
            SELECT r.status, c.first_name || ' ' || c.last_name AS customer_name
            FROM reservations r JOIN customers c ON c.customer_id=r.customer_id
            WHERE r.table_id=? AND r.status IN ('Reserved','Seated')
            ORDER BY CASE r.status WHEN 'Seated' THEN 0 ELSE 1 END, r.date, r.time LIMIT 1
        """, (table_id,)).fetchone()
        if active:
            status = "Occupied" if active["status"] == "Seated" else "Reserved"
            self.connection.execute(
                "UPDATE tables_chairs SET status=?,occupant_name=? WHERE table_id=?",
                (status, active["customer_name"], table_id)
            )
        else:
            # Release reservation-managed status, but do not erase a manually
            # marked Occupied table when no reservation is linked to it.
            self.connection.execute("""
                UPDATE tables_chairs SET status='Available', occupant_name=''
                WHERE table_id=? AND status='Reserved'
            """, (table_id,))

    def edit_reservation(self, reservation_id, customer_id, table_id, guests, date, time, notes=""):
        old = self.connection.execute(
            "SELECT table_id,status FROM reservations WHERE reservation_id=?", (reservation_id,)
        ).fetchone()
        if not old:
            raise ValueError("Reservation no longer exists.")
        if old["status"] == "Cancelled":
            raise ValueError("A cancelled reservation cannot be edited. Create a new booking instead.")
        conflict = self.connection.execute("""
            SELECT 1 FROM reservations WHERE table_id=? AND date=? AND time=?
              AND status IN ('Reserved','Seated') AND reservation_id<>?
        """, (table_id, date, time, reservation_id)).fetchone()
        if conflict:
            raise ValueError("That table already has a reservation at this date and time.")
        table = self.connection.execute(
            "SELECT capacity FROM tables_chairs WHERE table_id=?", (table_id,)
        ).fetchone()
        if not table or guests > table["capacity"]:
            raise ValueError("Guest count exceeds the selected table capacity.")
        with self.connection:
            self.connection.execute("""UPDATE reservations SET customer_id=?,table_id=?,guest_count=?,
                date=?,time=?,notes=? WHERE reservation_id=?""",
                (customer_id, table_id, guests, date, time, notes, reservation_id))
            self._sync_table_status(old["table_id"])
            self._sync_table_status(table_id)

    def update_reservation_status(self, reservation_id, status):
        with self.connection:
            row = self.connection.execute(
                "SELECT table_id FROM reservations WHERE reservation_id=?", (reservation_id,)
            ).fetchone()
            if row:
                self.connection.execute(
                    "UPDATE reservations SET status=? WHERE reservation_id=?", (status, reservation_id))
                self._sync_table_status(row["table_id"])

    def dashboard_stats(self):
        total = self.connection.execute("SELECT COUNT(*) FROM tables_chairs").fetchone()[0]
        occupied = self.connection.execute(
            "SELECT COUNT(*) FROM tables_chairs WHERE status='Occupied'").fetchone()[0]
        today = datetime.now().strftime("%Y-%m-%d")
        reservations = self.connection.execute(
            "SELECT COUNT(*) FROM reservations WHERE date=? AND status='Reserved'", (today,)
        ).fetchone()[0]
        return total, occupied, reservations

    def upcoming_reservations(self, limit=8):
        return self.connection.execute("""
            SELECT r.date,r.time,c.first_name || ' ' || c.last_name AS customer_name,
                   c.phone_num,t.table_number
            FROM reservations r JOIN customers c ON c.customer_id=r.customer_id
            JOIN tables_chairs t ON t.table_id=r.table_id
            WHERE r.status='Reserved' AND (r.date > date('now','localtime') OR
                  (r.date = date('now','localtime') AND r.time >= time('now','localtime')))
            ORDER BY r.date,r.time LIMIT ?
        """, (limit,)).fetchall()

    def close(self):
        self.connection.close()
