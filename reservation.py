import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from style import *

class ReservationPanel(tk.Frame):
    def __init__(self,parent,db):
        super().__init__(parent,bg=BG_COLOR)
        self.db=db; self.selected_id=None
        make_label(self,"Reservations",font=TITLE_FONT,bg=BG_COLOR).pack(pady=12)
        form=tk.Frame(self,bg=PANEL_COLOR,padx=15,pady=12); form.pack(fill="x",padx=18,pady=8)
        self.customer=tk.StringVar(); self.table=tk.StringVar(); self.guests=tk.StringVar(value="2")
        self.date=tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.time=tk.StringVar(value="18:00"); self.notes=tk.StringVar()
        fields=[("Customer",self.customer),("Table",self.table),("Guests",self.guests),
                ("Date (YYYY-MM-DD)",self.date),("Time (HH:MM)",self.time),("Notes",self.notes)]
        for idx,(label,var) in enumerate(fields):
            col=idx%3; row=idx//3
            make_label(form,label).grid(row=row*2,column=col,sticky="w",padx=8,pady=(3,0))
            if label=="Customer":
                self.customer_box=ttk.Combobox(form,textvariable=var,width=24,state="readonly")
                widget=self.customer_box
            elif label=="Table":
                self.table_box=ttk.Combobox(form,textvariable=var,width=24,state="readonly")
                widget=self.table_box
            else: widget=tk.Entry(form,textvariable=var,bg=ENTRY_COLOR,width=27)
            widget.grid(row=row*2+1,column=col,sticky="ew",padx=8,pady=(0,7),ipady=3)
        for c in range(3):form.columnconfigure(c,weight=1)
        actions=tk.Frame(form,bg=PANEL_COLOR); actions.grid(row=4,column=0,columnspan=3,pady=5)
        make_button(actions,"Book Reservation",self.book,18).pack(side="left",padx=4)
        make_button(actions,"Cancel Selected",self.cancel,18).pack(side="left",padx=4)
        make_button(actions,"Refresh",self.refresh_all,12).pack(side="left",padx=4)
        self.tree=ttk.Treeview(self,columns=("id","customer","table","guests","date","time","status"),
                               show="headings")
        for c,t,w in [("id","ID",45),("customer","Customer",160),("table","Table",80),
                      ("guests","Guests",65),("date","Date",100),("time","Time",80),("status","Status",100)]:
            self.tree.heading(c,text=t);self.tree.column(c,width=w,anchor="center")
        self.tree.pack(fill="both",expand=True,padx=18,pady=10)
        self.tree.bind("<<TreeviewSelect>>",self.select)
        self.refresh_all()

    def refresh_all(self):
        customers=self.db.list_customers()
        self.customer_box["values"]=[f'{r["customer_id"]} - {r["first_name"]} {r["last_name"]}' for r in customers]
        tables=self.db.list_tables()
        self.table_box["values"]=[f'{r["table_id"]} - {r["table_number"]} (cap. {r["capacity"]})'
                                  for r in tables]
        for i in self.tree.get_children():self.tree.delete(i)
        for r in self.db.list_reservations():
            self.tree.insert("","end",values=(r["reservation_id"],r["customer_name"],r["table_number"],
                r["guest_count"],r["date"],r["time"],r["status"]))

    def book(self):
        try:
            cid=int(self.customer.get().split(" - ")[0]); tid=int(self.table.get().split(" - ")[0])
            guests=int(self.guests.get())
            datetime.strptime(self.date.get(),"%Y-%m-%d")
            datetime.strptime(self.time.get(),"%H:%M")
            if guests<1:raise ValueError("Guest count must be positive.")
            self.db.create_reservation(cid,tid,guests,self.date.get(),self.time.get(),self.notes.get())
            messagebox.showinfo("Reservation","Reservation saved.")
            self.refresh_all()
        except ValueError as e:messagebox.showerror("Invalid reservation",str(e) or "Check the date, time, and guest count.")
        except Exception as e:messagebox.showerror("Could not book",str(e))

    def select(self,_e=None):
        s=self.tree.selection()
        if s:self.selected_id=int(self.tree.item(s[0],"values")[0])

    def cancel(self):
        if not self.selected_id:return messagebox.showwarning("Select reservation","Choose a reservation first.")
        self.db.update_reservation_status(self.selected_id,"Cancelled")
        self.selected_id=None;self.refresh_all()
