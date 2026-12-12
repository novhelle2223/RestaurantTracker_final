import tkinter as tk
from tkinter import ttk, messagebox
from style import *

class CustomerPanel(tk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent, bg=BG_COLOR)
        self.db, self.selected_id = db, None
        make_label(self, "Manage Customers", font=TITLE_FONT, bg=BG_COLOR).pack(pady=12)
        body = tk.Frame(self, bg=BG_COLOR)
        body.pack(fill="both", expand=True, padx=18, pady=8)
        form = tk.Frame(body, bg=PANEL_COLOR, padx=14, pady=12)
        form.pack(side="left", fill="y", padx=(0,12))
        self.vars = {k:tk.StringVar() for k in ("first","last","phone","email","guests")}
        for key, label in [("first","First name"),("last","Last name"),("phone","Phone"),
                           ("email","Email"),("guests","Guest count")]:
            make_label(form, label).pack(anchor="w", pady=(5,0))
            tk.Entry(form, textvariable=self.vars[key], bg=ENTRY_COLOR, width=27).pack(pady=3)
        make_label(form, "Notes").pack(anchor="w", pady=(5,0))
        self.notes = tk.Text(form, width=26, height=5, bg=ENTRY_COLOR)
        self.notes.pack(pady=3)
        make_button(form, "Add", self.add).pack(pady=(8,3), fill="x")
        make_button(form, "Update", self.update).pack(pady=3, fill="x")
        make_button(form, "Delete", self.delete).pack(pady=3, fill="x")
        right = tk.Frame(body, bg=BG_COLOR)
        right.pack(side="left", fill="both", expand=True)
        self.search = tk.StringVar()
        searchrow = tk.Frame(right, bg=BG_COLOR); searchrow.pack(fill="x", pady=(0,8))
        tk.Entry(searchrow, textvariable=self.search, bg=ENTRY_COLOR).pack(side="left", fill="x", expand=True, ipady=5)
        make_button(searchrow, "Search", self.refresh).pack(side="left", padx=5)
        cols = ("id","first","last","phone","email","guests")
        self.tree = ttk.Treeview(right, columns=cols, show="headings")
        for col, title, width in zip(cols, ["ID","First name","Last name","Phone","Email","Guests"],
                                     [45,100,100,100,140,55]):
            self.tree.heading(col, text=title); self.tree.column(col, width=width)
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.select)
        self.refresh()

    def values(self):
        try:
            guests = int(self.vars["guests"].get() or 1)
            if guests < 1: raise ValueError
        except ValueError:
            messagebox.showerror("Invalid input", "Guest count must be a positive number."); return
        vals = [self.vars[k].get().strip() for k in ("first","last","phone","email")]
        if not all(vals[:3]):
            messagebox.showerror("Missing information", "First name, last name, and phone are required."); return
        return (*vals, guests, self.notes.get("1.0","end").strip())

    def add(self):
        v = self.values()
        if v:
            self.db.add_customer(*v); self.clear(); self.refresh()

    def update(self):
        if not self.selected_id: return messagebox.showwarning("Select customer","Choose a customer first.")
        v = self.values()
        if v:
            self.db.update_customer(self.selected_id,*v); self.refresh()

    def delete(self):
        if self.selected_id and messagebox.askyesno("Confirm","Delete this customer and their reservations?"):
            self.db.delete_customer(self.selected_id); self.clear(); self.refresh()

    def select(self, _event=None):
        sel = self.tree.selection()
        if not sel: return
        row = self.db.connection.execute("SELECT * FROM customers WHERE customer_id=?",
                                         (self.tree.item(sel[0],"values")[0],)).fetchone()
        if row:
            self.selected_id = row["customer_id"]
            for k,col in zip(("first","last","phone","email","guests"),
                             ("first_name","last_name","phone_num","email","guest_count")):
                self.vars[k].set(row[col])
            self.notes.delete("1.0","end"); self.notes.insert("1.0",row["notes"] or "")

    def clear(self):
        self.selected_id = None
        for v in self.vars.values(): v.set("")
        self.notes.delete("1.0","end")

    def refresh(self):
        for item in self.tree.get_children(): self.tree.delete(item)
        for r in self.db.list_customers(self.search.get()):
            self.tree.insert("","end",values=(r["customer_id"],r["first_name"],r["last_name"],
                r["phone_num"],r["email"],r["guest_count"]))
