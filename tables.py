import tkinter as tk
from tkinter import ttk, messagebox
from style import *

class TablesPanel(tk.Frame):
    def __init__(self, parent, db):
        super().__init__(parent, bg=BG_COLOR)
        self.db, self.selected_id = db, None
        make_label(self, "Tables & Seating", font=TITLE_FONT, bg=BG_COLOR).pack(pady=12)
        controls = tk.Frame(self, bg=PANEL_COLOR, padx=12, pady=12)
        controls.pack(fill="x", padx=20, pady=8)
        self.number = tk.StringVar(); self.capacity = tk.StringVar(value="4")
        self.status = tk.StringVar(value="Available"); self.vip = tk.BooleanVar()
        for label,var,width in [("Table number",self.number,14),("Capacity",self.capacity,8)]:
            make_label(controls,label).pack(side="left",padx=(4,3))
            tk.Entry(controls,textvariable=var,bg=ENTRY_COLOR,width=width).pack(side="left",ipady=4,padx=3)
        make_label(controls,"Status").pack(side="left",padx=(8,3))
        ttk.Combobox(controls,textvariable=self.status,values=["Available","Occupied","Reserved"],
                     state="readonly",width=12).pack(side="left")
        tk.Checkbutton(controls,text="VIP area",variable=self.vip,bg=PANEL_COLOR,fg=TEXT_COLOR,
                       selectcolor=BG_COLOR,activebackground=PANEL_COLOR).pack(side="left",padx=8)
        make_button(controls,"Add",self.add).pack(side="left",padx=3)
        make_button(controls,"Update",self.update).pack(side="left",padx=3)
        make_button(controls,"Delete",self.delete).pack(side="left",padx=3)
        self.tree = ttk.Treeview(self,columns=("id","number","capacity","status","vip"),show="headings")
        for c,t,w in [("id","ID",55),("number","Table",150),("capacity","Chairs",120),
                      ("status","Status",160),("vip","VIP",100)]:
            self.tree.heading(c,text=t); self.tree.column(c,width=w,anchor="center")
        self.tree.pack(fill="both",expand=True,padx=20,pady=10)
        self.tree.bind("<<TreeviewSelect>>",self.select)
        self.refresh()

    def add(self):
        try:
            n=self.number.get().strip(); cap=int(self.capacity.get())
            if not n or cap<1: raise ValueError
            self.db.add_table(n,cap,self.vip.get()); self.refresh(); self.clear()
        except ValueError as e: messagebox.showerror("Invalid table","Enter a table number and positive capacity.")
        except Exception as e: messagebox.showerror("Could not add table",str(e))

    def update(self):
        if not self.selected_id: return messagebox.showwarning("Select table","Choose a table first.")
        try:
            cap=int(self.capacity.get())
            self.db.update_table(self.selected_id,self.number.get().strip(),cap,self.status.get(),self.vip.get())
            self.refresh()
        except Exception as e: messagebox.showerror("Could not update",str(e))

    def delete(self):
        if self.selected_id and messagebox.askyesno("Confirm","Delete this table and its reservations?"):
            self.db.delete_table(self.selected_id); self.clear(); self.refresh()

    def select(self,_e=None):
        s=self.tree.selection()
        if not s:return
        v=self.tree.item(s[0],"values"); self.selected_id=int(v[0])
        self.number.set(v[1]); self.capacity.set(v[2]); self.status.set(v[3]); self.vip.set(v[4]=="Yes")

    def clear(self):
        self.selected_id=None; self.number.set(""); self.capacity.set("4")
        self.status.set("Available"); self.vip.set(False)

    def refresh(self):
        for i in self.tree.get_children():self.tree.delete(i)
        for r in self.db.list_tables():
            self.tree.insert("","end",values=(r["table_id"],r["table_number"],r["capacity"],
                                              r["status"],"Yes" if r["is_vip"] else "No"))
