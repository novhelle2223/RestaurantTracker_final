import tkinter as tk
from tkinter import ttk
from datetime import datetime
from style import *

class DashboardPanel(tk.Frame):
    def __init__(self, parent, db, admin):
        super().__init__(parent, bg=BG_COLOR)
        self.db, self.admin = db, admin
        first = (admin or {}).get("first_name", "Administrator")
        section_title(self, "Dashboard", "A clear overview of today's restaurant activity")
        make_label(self, f"Welcome, {first}", bg=BG_COLOR, fg=GOLD,
                   font=("Georgia", 11, "italic")).pack(anchor="e", padx=30, pady=(0, 8))
        self.stats = tk.Frame(self, bg=BG_COLOR)
        self.stats.pack(fill="x", padx=22, pady=5)
        self.cards = []
        for title in ("Available Tables", "Occupied Tables", "Today's Reservations"):
            card = panel(self.stats, padx=18, pady=15)
            card.pack(side="left", fill="both", expand=True, padx=7)
            make_label(card, title, bg=PANEL_COLOR, fg=MUTED_COLOR,
                       font=("Georgia", 10)).pack(anchor="w")
            value = make_label(card, "0", bg=PANEL_COLOR, fg="#FFF1E8",
                               font=("Times New Roman", 30, "bold"))
            value.pack(anchor="w", pady=(5, 0))
            self.cards.append(value)
        heading = tk.Frame(self, bg=BG_COLOR)
        heading.pack(fill="x", padx=30, pady=(22, 8))
        make_label(heading, "Coming Up", bg=BG_COLOR, font=("Georgia", 16)).pack(side="left")
        make_label(heading, "Upcoming confirmed reservations", bg=BG_COLOR,
                   fg=MUTED_COLOR, font=("Georgia", 9, "italic")).pack(side="right")
        table_wrap = panel(self, padx=10, pady=10)
        table_wrap.pack(fill="both", expand=True, padx=28, pady=(0, 20))
        cols = ("date", "time", "customer", "phone", "table")
        self.tree = ttk.Treeview(table_wrap, columns=cols, show="headings", height=11)
        for c, title, width in [("date", "Date", 125), ("time", "Time", 100),
                                ("customer", "Customer", 210), ("phone", "Contact", 145),
                                ("table", "Table", 100)]:
            self.tree.heading(c, text=title); self.tree.column(c, width=width, anchor="center")
        self.tree.pack(fill="both", expand=True)
        configure_tree(self.tree)
        self.refresh()

    def refresh(self):
        total, occupied, today = self.db.dashboard_stats()
        available = self.db.connection.execute(
            "SELECT COUNT(*) FROM tables_chairs WHERE status='Available'").fetchone()[0]
        for label, value in zip(self.cards, (available, occupied, today)):
            label.config(text=str(value))
        for item in self.tree.get_children(): self.tree.delete(item)
        for i, r in enumerate(self.db.upcoming_reservations()):
            self.tree.insert("", "end", values=(r["date"], r["time"], r["customer_name"],
                r["phone_num"], r["table_number"]), tags=("even" if i % 2 else "odd",))
