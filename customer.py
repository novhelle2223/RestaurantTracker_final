import tkinter as tk
from tkinter import ttk, messagebox
from style import *


class CustomerPanel(tk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent, bg=BG_COLOR)
        self.db, self.selected_id = db, None
        section_title(self, "Manage Customers", "Maintain customer profiles and reservation contact details")
        body = tk.Frame(self, bg=BG_COLOR)
        body.pack(fill="both", expand=True, padx=20, pady=(0, 18))

        # Scrollable customer form: controls remain reachable on shorter screens.
        left = tk.Frame(body, bg=BG_COLOR, width=330)
        left.pack(side="left", fill="y", padx=(0, 14))
        left.pack_propagate(False)
        form_canvas = tk.Canvas(left, bg=BG_COLOR, highlightthickness=0, width=310)
        form_scroll = ttk.Scrollbar(left, orient="vertical", command=form_canvas.yview)
        form_canvas.configure(yscrollcommand=form_scroll.set)
        form_scroll.pack(side="right", fill="y")
        form_canvas.pack(side="left", fill="both", expand=True)
        form = panel(form_canvas, padx=14, pady=12)
        form_window = form_canvas.create_window((0, 0), window=form, anchor="nw")
        form.bind("<Configure>", lambda _e: form_canvas.configure(scrollregion=form_canvas.bbox("all")))
        form_canvas.bind("<Configure>", lambda e: form_canvas.itemconfigure(form_window, width=e.width))
        form_canvas.bind("<MouseWheel>", lambda e: form_canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

        make_label(form, "Customer Information", bg=PANEL_COLOR,
                   font=("Georgia", 14)).pack(anchor="w", pady=(0, 8))
        self.vars = {k: tk.StringVar() for k in ("first", "last", "phone", "email", "guests")}
        for key, label in [("first", "First Name"), ("last", "Last Name"),
                           ("phone", "Phone Number"), ("email", "Email Address"),
                           ("guests", "Usual Guest Count")]:
            make_label(form, label).pack(anchor="w", pady=(4, 2))
            tk.Entry(form, textvariable=self.vars[key], bg=ENTRY_COLOR, fg="#321014",
                     relief="flat", width=27, font=("Arial", 10)).pack(fill="x", ipady=5)
        make_label(form, "Special Requests / Notes").pack(anchor="w", pady=(7, 2))
        self.notes = tk.Text(form, width=25, height=4, bg=ENTRY_COLOR, fg="#321014",
                             relief="flat", font=("Arial", 10), wrap="word")
        self.notes.pack(fill="x")
        for text, command in [("Add Customer", self.add), ("Update Selected", self.update),
                              ("Delete Selected", self.delete), ("Clear Form", self.clear)]:
            make_button(form, text, command, 22).pack(fill="x", pady=(7, 0))
        make_label(form, "Tip: Select a customer from the list to edit or delete their record.\nUse Clear Form to prepare a new entry.",
                   bg=PANEL_COLOR, fg=MUTED_COLOR, font=("Georgia", 8, "italic"),
                   justify="left", wraplength=260).pack(anchor="w", pady=(9, 2))

        right = tk.Frame(body, bg=BG_COLOR)
        right.pack(side="left", fill="both", expand=True)
        searchrow = panel(right, padx=10, pady=9)
        searchrow.pack(fill="x", pady=(0, 9))
        make_label(searchrow, "Search customers", bg=PANEL_COLOR).pack(side="left", padx=(0, 8))
        self.search = tk.StringVar()
        entry = tk.Entry(searchrow, textvariable=self.search, bg=ENTRY_COLOR, relief="flat")
        entry.pack(side="left", fill="x", expand=True, ipady=7)
        entry.bind("<KeyRelease>", lambda _e: self.refresh())
        cols = ("id", "first", "last", "phone", "email", "guests")
        wrap = panel(right, padx=8, pady=8)
        wrap.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(wrap, columns=cols, show="headings")
        for c, title, width in [("id", "ID", 48), ("first", "First Name", 105),
            ("last", "Last Name", 105), ("phone", "Phone", 115),
            ("email", "Email", 155), ("guests", "Guests", 60)]:
            self.tree.heading(c, text=title)
            self.tree.column(c, width=width, anchor="center")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.select)
        configure_tree(self.tree)
        self.refresh()

    def values(self):
        vals = [self.vars[k].get().strip() for k in ("first", "last", "phone", "email")]
        try:
            guests = int(self.vars["guests"].get() or 1)
        except ValueError:
            guests = 0
        if not all(vals[:3]):
            messagebox.showerror("Missing Information", "First name, last name, and phone are required.", parent=self)
            return
        if guests < 1:
            messagebox.showerror("Invalid Guest Count", "Guest count must be a positive whole number.", parent=self)
            return
        return (*vals, guests, self.notes.get("1.0", "end").strip())

    def add(self):
        v = self.values()
        if v:
            try:
                self.db.add_customer(*v); self.clear(); self.refresh()
            except Exception as e:
                messagebox.showerror("Could Not Add Customer", str(e), parent=self)

    def update(self):
        if not self.selected_id:
            return messagebox.showwarning("Select Customer", "Choose a customer first.", parent=self)
        v = self.values()
        if v:
            try:
                self.db.update_customer(self.selected_id, *v); self.refresh()
            except Exception as e:
                messagebox.showerror("Could Not Update", str(e), parent=self)

    def delete(self):
        if not self.selected_id:
            return messagebox.showwarning("Select Customer", "Choose a customer first.", parent=self)
        if messagebox.askyesno("Confirm Delete", "Delete this customer and their reservations?", parent=self):
            self.db.delete_customer(self.selected_id); self.clear(); self.refresh()

    def select(self, _event=None):
        sel = self.tree.selection()
        if not sel:
            return
        cid = int(self.tree.item(sel[0], "values")[0])
        row = self.db.connection.execute("SELECT * FROM customers WHERE customer_id=?", (cid,)).fetchone()
        if row:
            self.selected_id = cid
            for key, col in [("first", "first_name"), ("last", "last_name"),
                             ("phone", "phone_num"), ("email", "email"),
                             ("guests", "guest_count")]:
                self.vars[key].set(row[col])
            self.notes.delete("1.0", "end")
            self.notes.insert("1.0", row["notes"] or "")

    def clear(self):
        self.selected_id = None
        for v in self.vars.values():
            v.set("")
        self.notes.delete("1.0", "end")
        for item in self.tree.selection():
            self.tree.selection_remove(item)

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for i, r in enumerate(self.db.list_customers(self.search.get())):
            self.tree.insert("", "end", values=(r["customer_id"], r["first_name"], r["last_name"],
                r["phone_num"], r["email"], r["guest_count"]), tags=("even" if i % 2 else "odd",))
