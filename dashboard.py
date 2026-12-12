import tkinter as tk
from tkinter import ttk
from style import *

class DashboardPanel(tk.Frame):
    def __init__(self,parent,db,admin):
        super().__init__(parent,bg=BG_COLOR)
        self.db,self.admin=db,admin
        make_label(self,"Dashboard",font=TITLE_FONT,bg=BG_COLOR).pack(pady=18)
        self.stats=tk.Frame(self,bg=BG_COLOR);self.stats.pack(fill="x",padx=25)
        self.cards=[]
        for title in ("Total Tables","Occupied Tables","Today's Reservations"):
            card=tk.Frame(self.stats,bg=PANEL_COLOR,padx=22,pady=18)
            card.pack(side="left",fill="x",expand=True,padx=8)
            make_label(card,title,bg=PANEL_COLOR).pack()
            val=make_label(card,"0",font=("Times New Roman",25),bg=PANEL_COLOR)
            val.pack(pady=5);self.cards.append(val)
        make_label(self,"Upcoming Reservations",font=("Georgia",14),bg=BG_COLOR).pack(anchor="w",padx=34,pady=(28,8))
        self.tree=ttk.Treeview(self,columns=("date","time","customer","phone","table"),show="headings")
        for c,t,w in [("date","Date",120),("time","Time",90),("customer","Customer",180),
                      ("phone","Contact",140),("table","Table",90)]:
            self.tree.heading(c,text=t);self.tree.column(c,width=w)
        self.tree.pack(fill="both",expand=True,padx=32,pady=5)
        self.refresh()

    def refresh(self):
        for label,value in zip(self.cards,self.db.dashboard_stats()):label.config(text=str(value))
        for i in self.tree.get_children():self.tree.delete(i)
        for r in self.db.upcoming_reservations():
            self.tree.insert("","end",values=(r["date"],r["time"],r["customer_name"],r["phone_num"],r["table_number"]))
