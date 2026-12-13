import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from style import *

class ReservationPanel(tk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent, bg=BG_COLOR)
        self.db, self.selected_id = db, None
        section_title(self, "Reservations", "Create, update, reschedule, and cancel table bookings")
        form = panel(self, padx=16, pady=13); form.pack(fill="x", padx=22, pady=(0, 10))
        make_label(form, "Reservation Details", bg=PANEL_COLOR, font=("Georgia", 14)).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 8))
        self.customer = tk.StringVar(); self.table = tk.StringVar(); self.guests = tk.StringVar(value="2")
        self.date = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d")); self.time = tk.StringVar(value="18:00")
        self.notes = tk.StringVar()
        fields = [("Customer", self.customer), ("Table", self.table), ("Guest Count", self.guests),
                  ("Date (YYYY-MM-DD)", self.date), ("Time (HH:MM)", self.time), ("Notes", self.notes)]
        for idx, (label, var) in enumerate(fields):
            row, col = 1 + (idx // 3) * 2, idx % 3
            make_label(form, label, bg=PANEL_COLOR).grid(row=row, column=col, sticky="w", padx=8, pady=(3, 2))
            if label == "Customer":
                self.customer_box = ttk.Combobox(form, textvariable=var, width=25, state="readonly"); widget = self.customer_box
            elif label == "Table":
                self.table_box = ttk.Combobox(form, textvariable=var, width=25, state="readonly"); widget = self.table_box
            else:
                widget = tk.Entry(form, textvariable=var, bg=ENTRY_COLOR, fg="#321014", relief="flat", width=28)
            widget.grid(row=row + 1, column=col, sticky="ew", padx=8, pady=(0, 7), ipady=5)
        for c in range(3): form.columnconfigure(c, weight=1)
        self.date.trace_add("write", lambda *_: self.refresh_table_choices())
        self.time.trace_add("write", lambda *_: self.refresh_table_choices())
        actions = tk.Frame(form, bg=PANEL_COLOR); actions.grid(row=5, column=0, columnspan=3, pady=(5, 0))
        for text, cmd, width in [("Add Reservation", self.book, 17), ("Save Changes", self.update, 15),
                                 ("Cancel Booking", self.cancel, 16), ("Clear Form", self.clear, 11)]:
            make_button(actions, text, cmd, width).pack(side="left", padx=4)
        bar = tk.Frame(self, bg=BG_COLOR); bar.pack(fill="x", padx=24, pady=(2, 6))
        make_label(bar, "Reservation Records", bg=BG_COLOR, font=("Georgia", 14)).pack(side="left")
        self.search = tk.StringVar(); search = tk.Entry(bar, textvariable=self.search, bg=ENTRY_COLOR, relief="flat", width=25)
        search.pack(side="right", ipady=5); search.bind("<KeyRelease>", lambda _e: self.refresh_tree())
        wrap = panel(self, padx=8, pady=8); wrap.pack(fill="both", expand=True, padx=22, pady=(0, 16))
        cols = ("id", "customer", "table", "guests", "date", "time", "status")
        self.tree = ttk.Treeview(wrap, columns=cols, show="headings")
        for c, title, width in [("id", "ID", 45), ("customer", "Customer", 170), ("table", "Table", 75),
            ("guests", "Guests", 65), ("date", "Date", 105), ("time", "Time", 85), ("status", "Status", 95)]:
            self.tree.heading(c, text=title); self.tree.column(c, width=width, anchor="center")
        self.tree.pack(fill="both", expand=True); self.tree.bind("<<TreeviewSelect>>", self.select)
        configure_tree(self.tree); self.refresh_all()

    def refresh_all(self):
        customers = self.db.list_customers()
        self.customer_box["values"] = [f'{r["customer_id"]} - {r["first_name"]} {r["last_name"]}' for r in customers]
        self.refresh_table_choices()
        self.refresh_tree()

    def refresh_table_choices(self):
        # Only show tables that are free for the selected date and time.
        try:
            tables = self.db.available_tables(
                self.date.get(), self.time.get(), self.selected_id
            )
        except Exception:
            tables = self.db.list_tables()
        values = [
            f'{r["table_id"]} - {r["table_number"]} (cap. {r["capacity"]})'
            for r in tables
        ]
        current = self.table.get()
        self.table_box["values"] = values
        if current and current not in values:
            self.table.set("")
    def refresh_tree(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        for i, r in enumerate(self.db.list_reservations(self.search.get())):
            tag = "cancelled" if r["status"] == "Cancelled" else ("even" if i % 2 else "odd")
            self.tree.insert("", "end", values=(r["reservation_id"], r["customer_name"], r["table_number"],
                r["guest_count"], r["date"], r["time"], r["status"]), tags=(tag,))
    def _values(self):
        try:
            if not self.customer.get() or not self.table.get(): raise ValueError("Select a customer and a table.")
            cid = int(self.customer.get().split(" - ")[0]); tid = int(self.table.get().split(" - ")[0])
            guests = int(self.guests.get())
            if guests < 1: raise ValueError("Guest count must be positive.")
            datetime.strptime(self.date.get(), "%Y-%m-%d"); datetime.strptime(self.time.get(), "%H:%M")
            return cid, tid, guests, self.date.get(), self.time.get(), self.notes.get()
        except ValueError as e: messagebox.showerror("Invalid Reservation", str(e) or "Check the date, time, and guest count.", parent=self)
    def book(self):
        v = self._values()
        if not v: return
        try:
            self.db.create_reservation(*v); messagebox.showinfo("Reservation", "Reservation saved.", parent=self)
            self.clear(); self.refresh_all()
        except Exception as e: messagebox.showerror("Could Not Book", str(e), parent=self)
    def update(self):
        if not self.selected_id: return messagebox.showwarning("Select Reservation", "Choose a reservation record first.", parent=self)
        v = self._values()
        if not v: return
        try:
            self.db.edit_reservation(self.selected_id, *v); messagebox.showinfo("Reservation", "Reservation updated.", parent=self)
            self.clear(); self.refresh_all()
        except Exception as e: messagebox.showerror("Could Not Update", str(e), parent=self)
    def select(self, _e=None):
        s = self.tree.selection()
        if not s: return
        vals = self.tree.item(s[0], "values"); self.selected_id = int(vals[0])
        row = self.db.connection.execute("SELECT * FROM reservations WHERE reservation_id=?", (self.selected_id,)).fetchone()
        if row:
            self.customer.set(next((x for x in self.customer_box["values"] if x.startswith(f'{row["customer_id"]} - ')), ""))
            self.date.set(row["date"]); self.time.set(row["time"])
            self.refresh_table_choices()
            # Include the current table while editing this reservation.
            current_table = self.db.connection.execute(
                "SELECT table_id, table_number, capacity FROM tables_chairs WHERE table_id=?",
                (row["table_id"],)
            ).fetchone()
            if current_table:
                current_value = f'{current_table["table_id"]} - {current_table["table_number"]} (cap. {current_table["capacity"]})'
                values = list(self.table_box["values"])
                if current_value not in values: values.append(current_value)
                self.table_box["values"] = values
                self.table.set(current_value)
            self.guests.set(str(row["guest_count"])); self.notes.set(row["notes"] or "")
    def cancel(self):
        if not self.selected_id: return messagebox.showwarning("Select Reservation", "Choose a reservation first.", parent=self)
        if messagebox.askyesno("Cancel Reservation", "Cancel the selected reservation?", parent=self):
            self.db.update_reservation_status(self.selected_id, "Cancelled"); self.clear(); self.refresh_all()
            messagebox.showinfo("Reservation", "Reservation cancelled. The table is now available if it has no other active booking.", parent=self)
    def clear(self):
        self.selected_id = None; self.customer.set(""); self.table.set(""); self.guests.set("2")
        self.date.set(datetime.now().strftime("%Y-%m-%d")); self.time.set("18:00"); self.notes.set("")
        for item in self.tree.selection(): self.tree.selection_remove(item)
        self.refresh_table_choices()
